from datetime import datetime, timezone
from typing import Any
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.factory import AIProviderFactory
from app.ai.providers.voice_providers import dual_path_voice_engine
from app.models.progress import LearningMistake, SkillAssessment
from app.models.user import UserProfile
from app.models.vocabulary import UserVocabulary, Vocabulary
from app.models.voice import AIConversation, ConversationMessage
from app.schemas.voice import (
    ConversationMessageSchema,
    CueCardPrompt,
    PostSessionDiagnosticReportSchema,
    ProcessVoiceTurnRequest,
    ProcessVoiceTurnResponse,
    SaveVoiceVocabToFSRSRequest,
    SaveVoiceVocabToFSRSResponse,
    SampleUtteranceOption,
    StartVoiceSessionRequest,
    SuggestedVocabCard,
    VoiceScenarioPreset,
    VoiceSessionDetailResponse,
)

VOICE_SCENARIO_PRESETS: list[VoiceScenarioPreset] = [
    # ==========================================================================
    # CHINESE MANDARIN SCENARIOS (HSK 3.0 / 2.0 & HSKK)
    # ==========================================================================
    VoiceScenarioPreset(
        scenario_id="zh-hskk-elementary-exam",
        language_code="zh",
        mode="hskk_speaking",
        mode_label="6. Chinese Speaking & HSKK Simulator",
        title="HSKK Sơ cấp & HSK 3.0 Band 1–2: Lịch trình Học tập & Đời sống",
        subtitle_vi="Luyện phản xạ trả lời câu hỏi ngắn & trình bày chủ đề theo chuẩn thi HSKK Sơ-Trung cấp, chấm sát 4 thanh điệu và biến điệu.",
        target_level="HSK 3.0 Band 1–2 (HSKK Sơ cấp)",
        ai_persona="Giám khảo & Giáo viên HSKK Bắc Kinh (Chuẩn âm Phổ thông)",
        opening_line_target="你好！欢迎来到HSKK口语模拟室。请先用汉语介绍一下：你今天在哪儿学习汉语？",
        opening_line_phonetic="Nǐ hǎo! Huānyíng lái dào HSKK kǒuyǔ mónǐshì. Qǐng xiān yòng Hànyǔ jièshào yíxià: Nǐ jīntiān zài nǎr xuéxí Hànyǔ?",
        opening_line_vi="Xin chào! Chào mừng bạn đến phòng mô phỏng HSKK. Trước tiên hãy giới thiệu bằng tiếng Trung: Hôm nay bạn học tiếng Trung ở đâu?",
        cue_card=CueCardPrompt(
            topic_title="HSKK Part 3 Prompt: 介绍一下你每天学习汉语的习惯 (Giới thiệu thói quen học tiếng Trung mỗi ngày)",
            prep_time_seconds=60,
            speak_time_seconds=90,
            bullet_points=[
                "你每天几点开始学习汉语？(Mỗi ngày bạn bắt đầu học lúc mấy giờ?)",
                "你在哪儿学习？跟谁一起练习口语？(Bạn học ở đâu? Luyện khẩu ngữ cùng ai?)",
                "你觉得声调和汉字笔画难不难？(Bạn thấy thanh điệu và nét chữ Hán có khó không?)",
            ],
            exam_note_vi="Lưu ý: Điểm đánh giá HSKK từ AI giúp bạn rèn phản xạ, thanh điệu (Tone 1–4) và biến điệu (Tone Sandhi) sát cấu trúc đề thi.",
        ),
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Nói chuẩn ngữ pháp SVO & Biến điệu (Đạt điểm cao)",
                spoken_text="老师好！我今天在学校学习汉语，我还买了两本汉语书。",
                phonetic_hint="Lǎoshī hǎo! Wǒ jīntiān zài xuéxiào xuéxí Hànyǔ, wǒ hái mǎi le liǎng běn Hànyǔ shū.",
                simulated_audio_note="Trạng ngữ thời gian/địa điểm đặt đúng trước động từ + dùng đúng lượng từ 本 (běn).",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Nói sai trật tự câu SVO (Kích hoạt Implicit Recasting & Lưu Sổ lỗi)",
                spoken_text="我学习汉语在学校今天。",
                phonetic_hint="Wǒ xuéxí Hànyǔ zài xuéxiào jīntiān.",
                simulated_audio_note="Lỗi đặt địa điểm '在学校' và thời gian '今天' ở cuối câu.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Nói sai lượng từ sách (Dùng 个 thay vì 本)",
                spoken_text="我有两个汉语书，我正在准备考试。",
                phonetic_hint="Wǒ yǒu liǎng gè Hànyǔ shū, wǒ zhèngzài zhǔnbèi kǎoshì.",
                simulated_audio_note="Lỗi dùng lượng từ '个 (gè)' cho sách '书 (shū)'.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Nói sai vị ngữ tính từ '我是很高兴' (Lỗi dịch từ tiếng Việt)",
                spoken_text="今天我学习汉语，我是很高兴。",
                phonetic_hint="Jīntiān wǒ xuéxí Hànyǔ, wǒ shì hěn gāoxìng.",
                simulated_audio_note="Lỗi dùng thừa '是' trước tính từ '很高兴' — xem AI sửa ngay!",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-hskk-intermediate-pic-story",
        language_code="zh",
        mode="hskk_speaking",
        mode_label="6. HSKK Trung cấp (Hanban/CTI Official)",
        title="HSKK Trung cấp (HSK 4): Mô tả Tranh & Trả lời Tình huống Thực tế",
        subtitle_vi="Bám sát đề chuẩn CTI HSKK Trung cấp & HSK Standard Course 4: Nghe nhắc lại, Mô tả tranh theo khung 4W (Ai – Ở đâu – Làm gì – Cảm xúc) và Trả lời câu hỏi.",
        target_level="HSK 4 / HSK 3.0 Band 3–4 (HSKK Trung cấp)",
        ai_persona="Giám khảo HSKK Trung cấp CTI (Phản xạ & Sửa ngữ pháp HSK 4)",
        opening_line_target="欢迎参加HSKK中级模拟考试！请看这个场景：周末下午，几位年轻人在咖啡馆里一边喝咖啡，一边用电脑讨论工作计划。请你用2分钟描述一下并谈谈你对“咖啡馆办公”的看法。",
        opening_line_phonetic="Huānyíng cānjiā HSKK zhōngjí mónǐ kǎoshì! Qǐng kàn zhège chǎngjǐng: Zhōumò xiàwǔ, jǐ wèi niánqīngrén zài kāfēiguǎn lǐ yìbiān hē kāfēi, yìbiān yòng diànnǎo tǎolùn gōngzuò jìhuà.",
        opening_line_vi="Chào mừng đến kỳ thi mô phỏng HSKK Trung cấp! Tình huống: Chiều cuối tuần, vài bạn trẻ ở quán cà phê vừa uống cà phê vừa dùng laptop bàn kế hoạch công việc. Hãy mô tả và nêu quan điểm của bạn về việc làm việc ở quán cà phê.",
        cue_card=CueCardPrompt(
            topic_title="HSKK Trung cấp Phần 2–3 (Chuẩn CTI): 描述场景 + 回答问题 (Làm việc tại quán cà phê)",
            prep_time_seconds=60,
            speak_time_seconds=120,
            bullet_points=[
                "Khung 4W (HSK Standard Course 4): 时间 (Thời gian) → 地点 (Địa điểm) → 人物动作 (Ai đang làm gì: 一边…一边…) → 感受 (Cảm xúc).",
                "Dùng liên từ ăn điểm HSK 4: 不仅……而且…… (Không chỉ… mà còn…), 尽管……但是…… (Mặc dù… nhưng…).",
                "Lưu ý tránh lỗi: Không nói '比办公室很安静', hãy nói '比办公室安静得多' hoặc '气氛更轻松'!",
            ],
            exam_note_vi="Nguồn chuẩn: Đề mẫu HSKK Trung cấp (Hanban/CTI) & Giáo trình chuẩn HSK 4 (Jiang Liping).",
        ),
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Mô tả chuẩn HSK 4 (一边…一边… & 不仅…而且…)",
                spoken_text="周末下午，几个年轻人在咖啡馆里一边喝咖啡，一边讨论工作。我觉得在咖啡馆工作不仅环境很轻松，而且效率也不错。",
                phonetic_hint="Zhōumò xiàwǔ, jǐ gè niánqīngrén zài kāfēiguǎn lǐ yìbiān hē kāfēi, yìbiān tǎolùn gōngzuò.",
                simulated_audio_note="Đạt chuẩn HSKK Trung cấp: cấu trúc song song + liên từ tăng tiến.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Lỗi câu so sánh chữ 比 ('比办公室很安静') & 的/得",
                spoken_text="我觉得咖啡馆比办公室很安静，他们讨论的很好。",
                phonetic_hint="Wǒ juéde kāfēiguǎn bǐ bàngōngshì hěn ānjìng, tāmen tǎolùn de hěn hǎo.",
                simulated_audio_note="Kiểm tra AI bắt lỗi thừa '很' sau '比' và nhầm '的' thay vì '得'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-hskk-advanced-debate",
        language_code="zh",
        mode="hskk_speaking",
        mode_label="6. HSKK Cao cấp & HSK 3.0 Band 7–9",
        title="HSKK Cao cấp: Biện luận Chủ đề Xã hội & Công nghệ AI (HSK 5–6 / Band 7–9)",
        subtitle_vi="Luyện trình bày quan điểm học thuật 2,5 phút theo chuẩn Hanban HSKK Cao cấp với cấu trúc 首先…其次…总而言之… và thành ngữ (成语).",
        target_level="HSK 5–6 / HSK 3.0 Band 7–9 (HSKK Cao cấp)",
        ai_persona="Giáo sư Ngôn ngữ học Bắc Kinh (Chấm lập luận & Thành ngữ)",
        opening_line_target="你好！今天我们的HSKK高级辩论题目是：人工智能（AI）工具越来越普及，你认为AI会取代传统外语老师，还是会成为学习者的好帮手？请说说你的观点。",
        opening_line_phonetic="Nǐ hǎo! Jīntiān wǒmen de HSKK gāojí biànlùn tímù shì: Réngōng zhìnéng (AI) gōngjù yuèláiyuè pǔjí, nǐ rènwéi AI huì qǔdài chuántǒng wàiyǔ lǎoshī, háishi huì chéngwéi xuéxízhě de hǎo bāngshǒu?",
        opening_line_vi="Xin chào! Chủ đề biện luận HSKK Cao cấp hôm nay: Công cụ AI ngày càng phổ biến, bạn cho rằng AI sẽ thay thế giáo viên ngoại ngữ truyền thống hay trở thành trợ thủ đắc lực của người học?",
        cue_card=CueCardPrompt(
            topic_title="HSKK Cao cấp Phần 3: 人工智能与语言学习 (AI và Việc học Ngoại ngữ)",
            prep_time_seconds=60,
            speak_time_seconds=150,
            bullet_points=[
                "Mở bài nêu lập trường: 我认为…… / 在我看来…… (Theo quan điểm của tôi…)",
                "Luận điểm 1 & 2: 首先，AI可以随时提供口语练习…… 其次，人类老师拥有情感交流……",
                "Kết luận chốt ý: 总而言之，两者相辅相成 (Tóm lại, cả hai bổ trợ lẫn nhau).",
            ],
            exam_note_vi="Nguồn chuẩn: Khung đề thi HSKK Cao cấp (CTI) & Giáo trình chuẩn HSK 5–6.",
        ),
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Lập luận chặt chẽ chuẩn HSKK Cao cấp (首先…其次…总而言之…)",
                spoken_text="在我看来，人工智能不会完全取代老师。首先，AI可以随时帮我们纠正声调和语法；其次，老师能够给予情感支持。总而言之，两者相辅相成。",
                phonetic_hint="Zài wǒ kànlái, réngōng zhìnéng bú huì wánquán qǔdài lǎoshī. Shǒuxiān… Qícì… Zǒng'éryánzhī, liǎngzhě xiāngfǔxiāngchéng.",
                simulated_audio_note="Sử dụng thành ngữ 四字成语 '相辅相成' (bổ trợ lẫn nhau) và biến điệu '不会 (bú huì)'.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Lỗi 没 + 了 và 二/两 trong lập luận",
                spoken_text="以前我没用过了AI老师，现在我每天学习二个小时。",
                phonetic_hint="Yǐqián wǒ méi yòng guò le AI lǎoshī, xiànzài wǒ měitiān xuéxí èr gè xiǎoshí.",
                simulated_audio_note="Kích hoạt AI sửa lỗi '没…了' và '二个 → 两个'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-shadowing-tone-sandhi",
        language_code="zh",
        mode="daily_scenario",
        mode_label="2. Shadowing Thanh điệu & Biến điệu",
        title="Shadowing Chuẩn Bắc Kinh: Biến điệu 3+3, 一/不 & Âm Quặt Lưỡi (zh/ch/sh)",
        subtitle_vi="Tổng hợp các câu luyện khẩu hình & biến điệu kinh điển từ AllSet Learning Chinese Grammar Wiki & Yoyo Chinese. Hãy nhấn nút 'Đọc nhại (Shadowing)' bên cạnh câu AI!",
        target_level="HSK 1–3 (Phát âm & Thanh điệu)",
        ai_persona="Huấn luyện viên Ngữ âm Phổ thông (Chấm sát Tone Sandhi)",
        opening_line_target="今天我们来做影子跟读练习！请先跟我读这句话，注意第三声变调：你好！我想买一点儿新鲜水果，这里可以刷卡吗？",
        opening_line_phonetic="Jīntiān wǒmen lái zuò yǐngzi gēndú liànxí! Ní hǎo! Wǒ xiáng mǎi yìdiǎnr xīnxiān shuíguǒ, zhèlǐ kéyǐ shuākǎ ma?",
        opening_line_vi="Hôm nay ta luyện Shadowing (đọc nhại)! Hãy đọc theo câu này và chú ý biến điệu Thanh 3: Xin chào! Tôi muốn mua một ít hoa quả tươi, ở đây có thể quẹt thẻ không?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Chuỗi biến điệu 3+3 (你好 / 想买 / 水果 / 可以)",
                spoken_text="你好！我想买一点儿新鲜水果，这里可以刷卡吗？",
                phonetic_hint="Ní hǎo! Wǒ xiáng mǎi yìdiǎnr xīnxiān shuíguǒ, zhèlǐ kéyǐ shuākǎ ma?",
                simulated_audio_note="4 cụm biến điệu thanh 3 liên tiếp — cực hiệu quả để luyện phản xạ thanh điệu.",
            ),
            SampleUtteranceOption(
                label_vi="🎯 Luyện biến điệu 一 (yī) và 不 (bù) chuẩn HSK",
                spoken_text="这本书不错，我一定会认真看一遍，不会半途而废。",
                phonetic_hint="Zhè běn shū bú cuò, wǒ yí dìng huì rènzhēn kàn yí biàn, bú huì bàntú'érfèi.",
                simulated_audio_note="Luyện 不错 (bú cuò), 一定 (yí dìng), 一遍 (yí biàn), 不会 (bú huì).",
            ),
            SampleUtteranceOption(
                label_vi="🎯 Luyện âm quặt lưỡi zh/ch/sh vs z/c/s",
                spoken_text="老师准备明天早上在市中心参加中文交流活动。",
                phonetic_hint="Lǎoshī zhǔnbèi míngtiān zǎoshang zài shìzhōngxīn cānjiā Zhōngwén jiāoliú huódòng.",
                simulated_audio_note="Kết hợp âm quặt lưỡi (shī, zhǔn, shì, zhōng) và âm đầu lưỡi (zǎo, zài, cān).",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-roleplay-beijing-teahouse",
        language_code="zh",
        mode="roleplay",
        mode_label="3. Roleplay (Nhập vai Nhân vật)",
        title="Nhập vai: Gọi món & Trò chuyện với Chủ quán Trà Bắc Kinh (ChinesePod Style)",
        subtitle_vi="Luyện giao tiếp tự nhiên, phân biệt âm quặt lưỡi zh/ch/sh và biến điệu 一 (yī) / 不 (bù).",
        target_level="HSK 3.0 Band 1–2",
        ai_persona="Chủ quán trà lâu năm tại Bắc Kinh (Thân thiện, phát âm chuẩn)",
        opening_line_target="欢迎光临老北京茶馆！请问您今天想喝一杯什么茶？",
        opening_line_phonetic="Huānyíng guānglín Lǎo Běijīng cháguǎn! Qǐngwèn nín jīntiān xiǎng hē yì bēi shénme chá?",
        opening_line_vi="Chào mừng quý khách đến quán trà Bắc Kinh xưa! Xin hỏi hôm nay bạn muốn uống một tách trà gì?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Gọi trà chuẩn biến điệu (yì bēi / hén hǎo)",
                spoken_text="你好！我想喝一杯乌龙茶，这里的茶很好喝。",
                phonetic_hint="Ní hǎo! Wǒ xiǎng hē yì bēi wūlóngchá, zhèlǐ de chá hén hǎo hē.",
                simulated_audio_note="Áp dụng chuẩn biến điệu 3+3 và yī + thanh 1 -> yì bēi.",
            ),
            SampleUtteranceOption(
                label_vi="🎯 Hỏi giá & gọi thêm điểm tâm lịch sự",
                spoken_text="请问这壶龙井茶多少钱？麻烦再给我们来两份点心。",
                phonetic_hint="Qǐngwèn zhè hú Lóngjǐngchá duōshao qián? Máfan zài gěi wǒmen lái liǎng fèn diǎnxīn.",
                simulated_audio_note="Dùng 麻烦 (máfan - làm phiền) cực kỳ tự nhiên như người bản xứ.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-roleplay-business-china",
        language_code="zh",
        mode="roleplay",
        mode_label="3. Tiếng Trung Thương mại (BCT)",
        title="Tiếng Trung Thương mại (BCT): Họp Dự án & Đàm phán Đối tác Trung Quốc",
        subtitle_vi="Dựa theo giáo trình nổi tiếng New Silk Road Business Chinese (新丝路商务汉语): dùng kính ngữ 您, cấu trúc đề xuất & phản biện lịch sự.",
        target_level="HSK 4–5 / BCT (B)",
        ai_persona="Giám đốc Dự án Đối tác Thượng Hải (Lịch thiệp, chuyên nghiệp)",
        opening_line_target="您好！非常感谢贵公司今天抽出时间开会。关于下一季度的跨境合作方案，您这边有什么具体建议吗？",
        opening_line_phonetic="Nín hǎo! Fēicháng gǎnxiè guì gōngsī jīntiān chōuchū shíjiān kāihuì. Guānyú xià yí jìdù de kuàjìng hézuò fāng'àn, nín zhèbiān yǒu shénme jùtǐ jiànyì ma?",
        opening_line_vi="Xin chào quý vị! Rất cảm ơn quý công ty hôm nay đã dành thời gian họp. Về phương án hợp tác xuyên biên giới quý tới, phía bạn có đề xuất cụ thể nào không?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Đề xuất kế hoạch chuẩn ngôn ngữ thương mại BCT",
                spoken_text="您好！我们建议先把重点放在线上推广，同时在月底前把市场调研报告发给贵公司确认。",
                phonetic_hint="Nín hǎo! Wǒmen jiànyì xiān bǎ zhòngdiǎn fàng zài xiànshàng tuīguǎng, tóngshí zài yuèdǐ qián bǎ shìchǎng diàoyán bàogào fā gěi guì gōngsī quèrèn.",
                simulated_audio_note="Vận dụng câu chữ 把 (bǎ) và từ vựng BCT: 线上推广, 市场调研报告, 贵公司.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-free-talk-friend",
        language_code="zh",
        mode="free_talk",
        mode_label="1. Free Conversation (Trò chuyện tự do)",
        title="Free Talk: Trò chuyện tự do cuối tuần cùng Người bạn Trung Quốc",
        subtitle_vi="Không giới hạn kịch bản; AI chủ động gợi mở và kiểm tra lại các lỗi trong Sổ cái lỗi sai.",
        target_level="HSK 3.0 Band 1–3",
        ai_persona="Lin Wei – Bạn đồng hành bản xứ tại Thượng Hải",
        opening_line_target="嗨！周末过得怎么样？你昨天去哪儿玩了？",
        opening_line_phonetic="Hāi! Zhōumò guò de zěnmeyàng? Nǐ zuótiān qù nǎr wán le?",
        opening_line_vi="Chào bạn! Cuối tuần thế nào? Hôm qua bạn đã đi đâu chơi?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Chia sẻ hoạt động cuối tuần chuẩn ngữ pháp",
                spoken_text="我昨天在家里看了一本中国历史书，还练习了汉字。",
                phonetic_hint="Wǒ zuótiān zài jiālǐ kàn le yì běn Zhōngguó lìshǐ shū, hái liànxí le Hànzì.",
                simulated_audio_note="Chuẩn cấu trúc hoàn thành với trợ từ 了 (le).",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-roleplay-airport-customs",
        language_code="zh",
        mode="roleplay",
        mode_label="3. Du lịch & Sân bay (HSK 2–3)",
        title="Nhập vai: Check-in Sân bay, Ký gửi Hành lý & Hải quan Trung Quốc",
        subtitle_vi="Luyện đối đáp thực tế tại sân bay Bắc Kinh/Thượng Hải: chọn ghế cạnh cửa sổ, ký gửi hành lý và khai báo mục đích nhập cảnh.",
        target_level="HSK 2–3 / HSK 3.0 Band 2",
        ai_persona="Nhân viên Quầy Check-in & Hải quan Sân bay Quốc tế Bắc Kinh",
        opening_line_target="您好，欢迎来到北京首都国际机场！请出示您的护照。请问您这次来中国是旅游还是出差？需要靠窗的座位吗？",
        opening_line_phonetic="Nínhǎo, huānyíng lái dào Běijīng Shǒudū Guójì Jīchǎng! Qǐng chūshì nín de hùzhào. Qǐngwèn nín zhè cì lái Zhōngguó shì lǚyóu háishi chūchāi?",
        opening_line_vi="Xin chào, chào mừng đến Sân bay Quốc tế Thủ đô Bắc Kinh! Vui lòng xuất trình hộ chiếu. Chuyến này bạn đến Trung Quốc du lịch hay công tác? Bạn có cần ghế cạnh cửa sổ không?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Trả lời mạch lạc mục đích du lịch & chọn ghế",
                spoken_text="您好，我这次来北京旅游一周，请给我一个靠窗的座位，我还有一个箱子要托运。",
                phonetic_hint="Nínhǎo, wǒ zhè cì lái Běijīng lǚyóu yì zhōu, qǐng gěi wǒ yí gè kàochuāng de zuòwèi.",
                simulated_audio_note="Chuẩn biến điệu 一周 (yì zhōu), 一个 (yí gè) và từ vựng sân bay.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-roleplay-hospital-doctor",
        language_code="zh",
        mode="daily_scenario",
        mode_label="2. Đời sống & Sức khỏe (HSK 3)",
        title="Tình huống Khám bệnh: Mô tả Triệu chứng Cảm sốt & Hỏi cách Uống thuốc",
        subtitle_vi="Luyện giao tiếp tại phòng khám Trung Quốc: mô tả 发烧, 咳嗽, 头疼, thời gian bệnh kéo dài và hỏi liều lượng thuốc.",
        target_level="HSK 3 / HSK 3.0 Band 2",
        ai_persona="Bác sĩ Nội khoa Bệnh viện Bắc Kinh (Nhiệt tình, dễ hiểu)",
        opening_line_target="你好，请坐。请问你哪儿不舒服？发烧或者咳嗽几天了？",
        opening_line_phonetic="Nǐ hǎo, qǐng zuò. Qǐngwèn nǐ nǎr bù shūfu? Fāshāo huòzhě késou jǐ tiān le?",
        opening_line_vi="Chào bạn, mời ngồi. Bạn thấy khó chịu ở đâu? Bị sốt hoặc ho mấy ngày rồi?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Mô tả triệu chứng & hỏi cách uống thuốc",
                spoken_text="医生您好，我从昨天晚上开始发烧、有点儿头疼。请问这种药一天吃几次？",
                phonetic_hint="Yīshēng nínhǎo, wǒ cóng zuótiān wǎnshang kāishǐ fāshāo, yǒudiǎnr tóuténg. Qǐngwèn zhè zhǒng yào yì tiān chī jǐ cì?",
                simulated_audio_note="Luyện 从…开始 và hỏi liều thuốc 一天吃几次.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-roleplay-job-interview-cn",
        language_code="zh",
        mode="roleplay",
        mode_label="3. Phỏng vấn Xin việc (HSK 4–5)",
        title="Phỏng vấn Xin việc Tiếng Trung: Giới thiệu Năng lực Song ngữ & Kinh nghiệm",
        subtitle_vi="Thực chiến phỏng vấn tại doanh nghiệp Trung Quốc / FDI: giới thiệu bằng cấp HSK, điểm mạnh và xử lý câu hỏi về mức lương & thời điểm nhận việc.",
        target_level="HSK 4–5 / HSK 3.0 Band 4–5",
        ai_persona="Trưởng phòng Nhân sự (HR Manager) Công ty Công nghệ Thâm Quyến",
        opening_line_target="你好，很高兴今天面试你！请先用一分钟介绍一下你的教育背景、工作经验，以及你为什么想加入我们团队？",
        opening_line_phonetic="Nǐ hǎo, hěn gāoxìng jīntiān miànshì nǐ! Qǐng xiān yòng yì fēnzhōng jièshào yíxià nǐ de jiàoyù bèijǐng hé gōngzuò jīngyàn.",
        opening_line_vi="Chào bạn, rất vui phỏng vấn bạn hôm nay! Hãy dùng 1 phút giới thiệu học vấn, kinh nghiệm làm việc và lý do muốn gia nhập đội ngũ của chúng tôi.",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Trả lời phỏng vấn chuẩn cấu trúc HSK 4–5",
                spoken_text="您好！我不仅通过了HSK五级考试，而且在跨境电商领域有两年对接中国客户的经验，希望能为贵公司创造价值。",
                phonetic_hint="Nínhǎo! Wǒ bùjǐn tōngguò le HSK wǔjí kǎoshì, érqiě zài kuàjìng diànshāng lǐngyù yǒu liǎng nián duìjiē Zhōngguó kèhù de jīngyàn.",
                simulated_audio_note="Dùng chuẩn 不仅…而且…, 两 trước lượng từ 年 và kính ngữ 贵公司.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-daily-rent-apartment",
        language_code="zh",
        mode="daily_scenario",
        mode_label="2. Thuê nhà & Thương lượng (HSK 3–4)",
        title="Thuê căn hộ tại Thượng Hải: Xem phòng, Hỏi '押一付三' & Thương lượng Giá",
        subtitle_vi="Luyện kỹ năng thương lượng giá thuê nhà, hỏi tiện ích xung quanh và dùng câu so sánh chữ 比 chuẩn ngữ pháp.",
        target_level="HSK 3–4 / HSK 3.0 Band 3",
        ai_persona="Chuyên viên Môi giới Bất động sản Thượng Hải",
        opening_line_target="您好！这套一室一厅离地铁站很近，采光也特别好，房租一个月四千二。您觉得怎么样？",
        opening_line_phonetic="Nínhǎo! Zhè tào yíshì yìtīng lí dìtiězhàn hěn jìn, cǎiguāng yě tèbié hǎo, fángzū yí gè yuè sìqiān èr.",
        opening_line_vi="Xin chào! Căn hộ 1 ngủ 1 khách này rất gần ga tàu điện ngầm, ánh sáng tốt, giá thuê 4.200 tệ/tháng. Bạn thấy thế nào?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Thương lượng giá thuê chuẩn bản xứ",
                spoken_text="房间很干净，不过比我的预算稍微高了一点儿。如果我签一年合同，房租能便宜一点儿吗？",
                phonetic_hint="Fángjiān hěn gānjìng, búguò bǐ wǒ de yùsuàn shāowēi gāo le yìdiǎnr.",
                simulated_audio_note="Dùng chuẩn câu so sánh '比…高了一点儿' không chèn 很.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="zh-daily-subway-directions",
        language_code="zh",
        mode="daily_scenario",
        mode_label="2. Giao thông & Hỏi đường (HSK 1–2)",
        title="Hỏi đường & Đổi tuyến Tàu điện ngầm đi Cố Cung Bắc Kinh",
        subtitle_vi="Phản xạ nhanh các cấu trúc chỉ đường thiết yếu HSK 1–2: 离这儿远不远, 往前走, 往左拐, 换乘一号线.",
        target_level="HSK 1–2 / HSK 3.0 Band 1",
        ai_persona="Người dân địa phương Bắc Kinh thân thiện",
        opening_line_target="你好呀！看你一直在看地图，请问你想去哪儿？我可以给你指路。",
        opening_line_phonetic="Nǐ hǎo ya! Kàn nǐ yìzhí zài kàn dìtú, qǐngwèn nǐ xiǎng qù nǎr? Wǒ kěyǐ gěi nǐ zhǐlù.",
        opening_line_vi="Chào bạn! Thấy bạn cứ nhìn bản đồ mãi, xin hỏi bạn muốn đi đâu? Mình có thể chỉ đường cho bạn.",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Hỏi đường & cách đổi tuyến tàu điện ngầm",
                spoken_text="你好！请问故宫离这里远不远？我应该坐几号线地铁去？",
                phonetic_hint="Ní hǎo! Qǐngwèn Gùgōng lí zhèlǐ yuǎn bù yuǎn? Wǒ yīnggāi zuò jǐhàoxiàn dìtiě qù?",
                simulated_audio_note="Luyện câu hỏi khoảng cách 离…远不远 và 坐几号线.",
            ),
        ],
    ),
    # ==========================================================================
    # ENGLISH SCENARIOS (CEFR, IELTS SPEAKING, TOEIC SPEAKING, ROLEPLAY)
    # ==========================================================================
    VoiceScenarioPreset(
        scenario_id="en-ielts-speaking-simulator",
        language_code="en",
        mode="ielts_speaking",
        mode_label="4. IELTS Speaking Simulator (Part 1, 2 & 3)",
        title="IELTS Speaking Full Simulator: Work, Daily Routine & Cue Card",
        subtitle_vi="Luyện chuẩn Part 1, Part 2 (1 phút chuẩn bị + Cue Card) & Part 3. Chấm điểm tham khảo theo 4 tiêu chí IELTS.",
        target_level="CEFR B1–C1 (IELTS Band 6.5–7.5 Target)",
        ai_persona="Certified IELTS Speaking Examiner Persona (British/American Neutral)",
        opening_line_target="Good morning! Welcome to the LinguaAI IELTS Speaking Simulator. Let's begin with Part 1: Could you tell me about your typical daily routine and how you commute to work?",
        opening_line_phonetic="/ɡʊd ˈmɔːr.nɪŋ | ˈwel.kəm tuː ðə ˈlɪŋ.ɡwə eɪ.aɪ ˈaɪ.elts ˈspiː.kɪŋ ˈsɪm.jə.leɪ.t̬ər | kʊd juː tel miː əˈbaʊt jʊr ˈtɪp.ɪ.kəl ˈdeɪ.li ruːˈtiːn/",
        opening_line_vi="Chào buổi sáng! Chào mừng bạn đến với Phòng mô phỏng IELTS Speaking. Hãy bắt đầu với Part 1: Bạn có thể chia sẻ về lịch trình hàng ngày và cách bạn đi làm không?",
        cue_card=CueCardPrompt(
            topic_title="IELTS Part 2 Cue Card: Describe a skill or foreign language you recently started learning",
            prep_time_seconds=60,
            speak_time_seconds=120,
            bullet_points=[
                "What the skill or language is and why you chose it",
                "How you practice it in your daily routine",
                "What difficulties you encountered in the past",
                "And explain how mastering this skill will benefit your future career",
            ],
            exam_note_vi="Lưu ý: Điểm Band Score được chấm tham khảo bởi AI theo 4 tiêu chí chuẩn (Fluency & Coherence, Lexical Resource, Grammatical Range & Accuracy, Pronunciation).",
        ),
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Phản hồi chuẩn C1 Collocations & Nối âm (Đạt Band 7.5+)",
                spoken_text="I usually stick to a structured morning routine and commute to work by metro. Yesterday, I had a productive strategy meeting with our international team.",
                phonetic_hint="/aɪ ˈjuː.ʒu.ə.li stɪk tuː ə ˈstrʌk.tʃərd ˈmɔːr.nɪŋ ruːˈtiːn ænd kəˈmjuːt tuː wɜːrk baɪ ˈmet.roʊ/",
                simulated_audio_note="Sử dụng đúng collocation 'stick to a routine', 'commute to work' và chia quá khứ đơn 'had' chính xác.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Mắc lỗi Quá khứ đơn 'Yesterday I go...' (Kích hoạt Implicit Recasting)",
                spoken_text="Yesterday I go to the office early and meet my manager to discuss the project.",
                phonetic_hint="/ˈjes.tər.deɪ aɪ ɡoʊ tuː ðə ˈɑː.fɪs ˈɜːr.li ænd miːt maɪ ˈmæn.ɪ.dʒər/",
                simulated_audio_note="Lỗi quên chia động từ bất quy tắc ở quá khứ đơn ('go' -> 'went', 'meet' -> 'met').",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Mắc lỗi Hòa hợp Chủ ngữ - Động từ 'Everyone speak...'",
                spoken_text="Everyone in my department speak English every day during our stand-up.",
                phonetic_hint="/ˈev.ri.wʌn ɪn maɪ dɪˈpɑːrt.mənt spiːk ˈɪŋ.ɡlɪʃ ˈev.ri deɪ/",
                simulated_audio_note="Lỗi thiếu âm đuôi /-s/ sau động từ đi với chủ ngữ 'Everyone'.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Lỗi dịch tiếng Việt 'Although ... but' & 'discuss about'",
                spoken_text="Although the schedule is tight, but we need to discuss about the marketing plan.",
                phonetic_hint="/ɔːlˈðoʊ ðə ˈskedʒ.uːl ɪz taɪt wiː niːd tuː dɪˈskʌs ðə ˈmɑːr.kə.t̬ɪŋ plæn/",
                simulated_audio_note="Thử nghiệm AI bắt lỗi trùng liên từ 'Although...but' và giới từ thừa 'discuss about'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="en-ielts-part2-part3-cambridge",
        language_code="en",
        mode="ielts_speaking",
        mode_label="4. Cambridge IELTS 18–19 Part 2 & 3",
        title="Cambridge IELTS 18–19 Speaking: Technology, Cities & Abstract Discussion",
        subtitle_vi="Mô phỏng đề thi chuẩn Cambridge IELTS 18–19 kết hợp công thức trả lời P.P.F (Past–Present–Future) và A.R.E.A từ IELTS Simon / IELTS Liz.",
        target_level="IELTS Band 7.0–8.5 (CEFR C1)",
        ai_persona="Cambridge IELTS Senior Examiner (Strict Lexical & Coherence Coach)",
        opening_line_target="Now let's move to IELTS Speaking Part 2 and Part 3 based on Cambridge IELTS 19. Describe a piece of technology or an app that has made your daily life significantly more efficient, and explain whether society relies too heavily on digital tools.",
        opening_line_phonetic="/dɪˈskraɪb ə piːs əv tekˈnɑː.lə.dʒi ðæt hæz meɪd jʊr ˈdeɪ.li laɪf sɪɡˈnɪf.ə.kənt.li mɔːr ɪˈfɪʃ.ənt/",
        opening_line_vi="Chuyển sang IELTS Speaking Part 2 & 3 theo phong cách Cambridge IELTS 19: Hãy mô tả một công nghệ hoặc ứng dụng giúp cuộc sống hàng ngày của bạn hiệu quả hơn rõ rệt, và phân tích liệu xã hội có đang phụ thuộc quá mức vào công cụ số không.",
        cue_card=CueCardPrompt(
            topic_title="Cambridge IELTS 19 Style Cue Card: Describe a useful technology or app you rely on",
            prep_time_seconds=60,
            speak_time_seconds=120,
            bullet_points=[
                "What the app/technology is and when you started using it (Past)",
                "How it integrates into your study or work routine (Present)",
                "What drawbacks or privacy concerns it may pose (Critical thinking)",
                "How you expect it to evolve over the next five years (Future — P.P.F)",
            ],
            exam_note_vi="Nguồn chuẩn: Cambridge IELTS 18–19 Academic & chiến thuật A.R.E.A (Answer–Reason–Example–Alternative) của IELTS Simon.",
        ),
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Câu trả lời Band 8.0 chuẩn A.R.E.A & Collocations học thuật",
                spoken_text="To be honest, spaced-repetition software has revolutionized how I retain vocabulary. While digital tools streamline learning, we still need face-to-face interaction to cultivate genuine empathy.",
                phonetic_hint="/speɪst ˌrep.əˈtɪʃ.ən ˈsɑːft.wer hæz ˌrev.əˈluː.ʃə.naɪzd haʊ aɪ rɪˈteɪn voʊˈkæb.jə.ler.i/",
                simulated_audio_note="Collocation Band 8.0: 'revolutionized', 'streamline learning', 'cultivate genuine empathy'.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Lỗi 'enjoy to' & danh từ không đếm được 'many advices'",
                spoken_text="I really enjoy to use AI apps because they give me many advices every day.",
                phonetic_hint="/aɪ ˈrɪə.li ɪnˈdʒɔɪ ˈjuː.zɪŋ eɪ.aɪ æps bɪˈkɔːz ðeɪ ɡɪv miː ə lɑːt əv ədˈvaɪs/",
                simulated_audio_note="Kiểm tra AI sửa 'enjoy to use → enjoy using' và 'many advices → a lot of advice'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="en-toeic-speaking-simulator",
        language_code="en",
        mode="toeic_speaking",
        mode_label="5. ETS TOEIC Speaking (Q8–11)",
        title="ETS TOEIC Speaking: Workplace Problem Solving & Expressing an Opinion",
        subtitle_vi="Luyện phản xạ trả lời câu hỏi công sở và đề xuất giải pháp theo chuẩn cấu trúc ETS TOEIC Speaking chính thức.",
        target_level="TOEIC Speaking 160–200",
        ai_persona="Corporate Communications Coach (ETS Rubric)",
        opening_line_target="Hello! In this TOEIC Speaking task, imagine a client has requested an urgent itinerary change for tomorrow's conference. How would you respond and resolve this issue?",
        opening_line_phonetic="/həˈloʊ | ɪn ðɪs ˈtoʊ.ɪk ˈspiː.kɪŋ tæsk | haʊ wʊd juː rɪˈspɑːnd ænd rɪˈzɑːlv ðɪs ˈɪʃ.uː/",
        opening_line_vi="Xin chào! Trong bài TOEIC Speaking này, giả sử khách hàng yêu cầu thay đổi gấp lịch trình hội nghị ngày mai. Bạn sẽ phản hồi và giải quyết thế nào?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Đề xuất giải pháp chuyên nghiệp chuẩn ETS TOEIC",
                spoken_text="First, I would immediately review the updated itinerary and schedule a quick call with the venue coordinator.",
                phonetic_hint="/fɜːrst aɪ wʊd ɪˈmiː.di.ət.li rɪˈvjuː ði ʌpˈdeɪ.t̬ɪd aɪˈtɪn.ə.rer.i/",
                simulated_audio_note="Sử dụng cấu trúc đề xuất lịch sự 'I would immediately...' và từ vựng TOEIC 'itinerary'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="en-toeic-read-aloud-describe",
        language_code="en",
        mode="toeic_speaking",
        mode_label="5. ETS TOEIC Speaking (Q1–4 Read & Describe)",
        title="ETS TOEIC Speaking Parts 1–2: Read a Text Aloud & Describe a Scene",
        subtitle_vi="Luyện đọc thông báo thương mại chuẩn ngữ điệu (Intonation & Pausing) và mô tả bức ảnh công sở chuẩn thang điểm ETS.",
        target_level="TOEIC Speaking 140–190",
        ai_persona="ETS Pronunciation & Intonation Trainer",
        opening_line_target="Welcome to ETS TOEIC Speaking Part 1! Try shadowing this official-style announcement with clear pauses and rising-falling intonation: 'Attention all passengers traveling to Seattle. Due to heavy fog, Flight 408 has been moved to Gate 14. Please have your boarding passes ready.'",
        opening_line_phonetic="/əˈten.ʃən ɔːl ˈpæs.ən.dʒərz ˈtræv.əl.ɪŋ tuː siˈæt̬.əl | duː tuː ˈhev.i fɑːɡ flaɪt fɔːr oʊ eɪt hæz biːn muːvd tuː ɡeɪt fɔːrˈtiːn/",
        opening_line_vi="Chào mừng đến ETS TOEIC Speaking Part 1! Hãy thử đọc nhại thông báo sân bay này với ngắt nghỉ rõ và ngữ điệu lên xuống chuẩn: 'Lưu ý toàn bộ hành khách đi Seattle. Do sương mù dày, chuyến bay 408 đã chuyển sang cửa 14. Vui lòng chuẩn bị sẵn thẻ lên máy bay.'",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Đọc thông báo sân bay chuẩn ngắt cụm (Chunking)",
                spoken_text="Attention all passengers traveling to Seattle. Due to heavy fog, Flight 408 has been moved to Gate 14. Please have your boarding passes ready.",
                phonetic_hint="/əˈten.ʃən ɔːl ˈpæs.ən.dʒərz | duː tuː ˈhev.i fɑːɡ | flaɪt fɔːr oʊ eɪt hæz biːn muːvd tuː ɡeɪt fɔːrˈtiːn/",
                simulated_audio_note="Ngắt nhịp tại dấu phẩy, nhấn trọng âm vào thông tin mới: 'Seattle', 'heavy fog', 'Gate 14'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="en-shadowing-bbc-pronunciation",
        language_code="en",
        mode="free_talk",
        mode_label="1. Shadowing & Connected Speech (BBC Style)",
        title="Shadowing & Phát âm chuẩn: Âm /θ/-/ð/, Đuôi -ed/-s & Nối âm (BBC Learning English)",
        subtitle_vi="Luyện nói nhại theo phong cách BBC Learning English & Rachel's English, khắc phục triệt để lỗi phát âm phổ biến của người Việt.",
        target_level="CEFR A2–C1 (Pronunciation Lab)",
        ai_persona="BBC English Pronunciation Coach",
        opening_line_target="Let's practice connected speech and tricky sounds! Listen carefully and shadow this sentence: 'Although the weather was freezing through the winter, they worked together and finished three thoughtful projects.'",
        opening_line_phonetic="/ɔːlˈðoʊ ðə ˈweð.ər wəz ˈfriː.zɪŋ θruː ðə ˈwɪn.tər | ðeɪ wɜːrkt təˈɡeð.ər ænd ˈfɪn.ɪʃt θriː ˈθɔːt.fəl ˈprɑː.dʒekts/",
        opening_line_vi="Hãy luyện nối âm và các âm dễ sai! Nghe kỹ và đọc nhại câu: 'Mặc dù thời tiết lạnh cóng suốt mùa đông, họ vẫn làm việc cùng nhau và hoàn thành ba dự án chu đáo.'",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Chuỗi luyện âm /θ/ - /ð/ và đuôi /-t/ trong worked, finished",
                spoken_text="Although the weather was freezing through the winter, they worked together and finished three thoughtful projects.",
                phonetic_hint="/ɔːlˈðoʊ ðə ˈweð.ər ... θruː ... wɜːrkt ... ˈfɪn.ɪʃt θriː ˈθɔːt.fəl ˈprɑː.dʒekts/",
                simulated_audio_note="Luyện song song /ð/ (although, weather, they) và /θ/ (through, three, thoughtful) + đuôi -ed đọc /t/.",
            ),
            SampleUtteranceOption(
                label_vi="⚠️ Lỗi 'I am agree' & 'since 3 years'",
                spoken_text="I am agree with that idea because I have studied English since 3 years.",
                phonetic_hint="/aɪ əˈɡriː wɪð ðæt aɪˈdiː.ə bɪˈkɔːz aɪ hæv ˈstʌd.id ˈɪŋ.ɡlɪʃ fɔːr θriː jɪrz/",
                simulated_audio_note="Thử nghiệm AI sửa 'I am agree → I agree' và 'since 3 years → for 3 years'.",
            ),
        ],
    ),
    VoiceScenarioPreset(
        scenario_id="en-daily-job-interview",
        language_code="en",
        mode="daily_scenario",
        mode_label="2. Daily Conversation (Tình huống Thực tế)",
        title="Daily Scenario: Job Interview & Introducing Professional Strengths",
        subtitle_vi="Tình huống phỏng vấn xin việc và giới thiệu bản thân tại công ty đa quốc gia.",
        target_level="CEFR A2–B2",
        ai_persona="Sarah – Senior Tech Recruiter",
        opening_line_target="Hi there! Thanks for joining today's interview. Could you start by introducing yourself and telling me about a recent project you worked on?",
        opening_line_phonetic="/haɪ ðer | θæŋks fɔːr ˈdʒɔɪ.nɪŋ təˈdeɪz ˈɪn.t̬ər.vjuː/",
        opening_line_vi="Xin chào! Cảm ơn bạn đã tham gia buổi phỏng vấn hôm nay. Bạn có thể giới thiệu bản thân và kể về một dự án gần đây bạn đã thực hiện không?",
        sample_utterances=[
            SampleUtteranceOption(
                label_vi="🎯 Giới thiệu dự án mạch lạc",
                spoken_text="Certainly! Last month, I collaborated with our engineering team to launch a real-time analytics dashboard.",
                phonetic_hint="/ˈsɜːr.tən.li | læst mʌnθ aɪ kəˈlæb.ə.reɪ.t̬ɪd wɪð ˈaʊ.ər ˌen.dʒɪˈnɪr.ɪŋ tiːm/",
                simulated_audio_note="Chia đúng thì quá khứ đơn 'collaborated' với phát âm đuôi /-ɪd/ chuẩn.",
            ),
        ],
    ),
]


def list_voice_scenarios(language_code: str | None = None) -> list[VoiceScenarioPreset]:
    if language_code:
        return [s for s in VOICE_SCENARIO_PRESETS if s.language_code == language_code]
    return VOICE_SCENARIO_PRESETS


def _find_preset(language_code: str, mode: str, scenario_id: str | None) -> VoiceScenarioPreset:
    if scenario_id:
        for p in VOICE_SCENARIO_PRESETS:
            if p.scenario_id == scenario_id:
                return p
    for p in VOICE_SCENARIO_PRESETS:
        if p.language_code == language_code and p.mode == mode:
            return p
    for p in VOICE_SCENARIO_PRESETS:
        if p.language_code == language_code:
            return p
    return VOICE_SCENARIO_PRESETS[0]


async def start_voice_session(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: StartVoiceSessionRequest,
) -> VoiceSessionDetailResponse:
    """Create a new AI Voice Tutor session with Active Mistake Memory Injection."""
    preset = _find_preset(payload.language_code, payload.mode, payload.scenario_id)

    # 1. Active Memory Injection: Fetch top high-priority mistakes from learning_mistakes
    mistakes_rows = (
        await db.execute(
            select(LearningMistake)
            .where(
                LearningMistake.user_id == user_id,
                LearningMistake.language_code == payload.language_code,
            )
            .order_by(LearningMistake.frequency.desc(), LearningMistake.last_occurred_at.desc())
            .limit(5)
        )
    ).scalars().all()

    injected_tags = [m.category_tag for m in mistakes_rows]
    mistakes_dicts = [
        {
            "mistake_type": m.mistake_type,
            "category_tag": m.category_tag,
            "incorrect_input": m.incorrect_input,
            "correct_suggestion": m.correct_suggestion,
            "frequency": m.frequency,
        }
        for m in mistakes_rows
    ]

    llm = AIProviderFactory.get_llm_provider()
    active_memory_prompt = await llm.build_active_memory_system_prompt(
        language_code=payload.language_code,
        mode=preset.mode,
        target_level=payload.target_level or preset.target_level,
        high_priority_mistakes=mistakes_dicts,
    )

    conv = AIConversation(
        user_id=user_id,
        language_code=payload.language_code,
        mode=preset.mode,
        scenario_title=payload.custom_topic or preset.title,
        target_level=payload.target_level or preset.target_level,
        speech_speed=payload.speech_speed,
        injected_mistake_ids=injected_tags,
        duration_seconds=0,
        status="active",
        post_session_report_json={
            "active_memory_prompt": active_memory_prompt,
            "scenario_id": preset.scenario_id,
        },
    )
    db.add(conv)
    await db.flush()

    opening_target = preset.opening_line_target
    opening_phonetic = preset.opening_line_phonetic
    opening_vi = preset.opening_line_vi
    if payload.custom_topic and payload.custom_topic.strip():
        custom = payload.custom_topic.strip()
        if payload.language_code == "zh":
            opening_target = f"你好！今天我们来围绕“{custom}”这个话题用汉语自由交流。你可以先用两三句话分享一下你的想法或经历吗？"
            opening_phonetic = "Nǐ hǎo! Jīntiān wǒmen lái wéirào zhège huàtí yòng Hànyǔ zìyóu jiāoliú. Nǐ kěyǐ xiān yòng liǎng sān jù huà fēnxiǎng yíxià nǐ de xiǎngfǎ ma?"
            opening_vi = f"Xin chào! Hôm nay chúng ta hãy cùng trao đổi tự do bằng tiếng Trung về chủ đề “{custom}”. Bạn có thể chia sẻ 2–3 câu về suy nghĩ hoặc trải nghiệm của mình trước không?"
        else:
            opening_target = f"Hello! Let's have a focused speaking session on '{custom}'. To get started, could you share your thoughts or a personal experience related to this topic in two or three sentences?"
            opening_phonetic = "/həˈloʊ | lets hæv ə ˈfoʊ.kəst ˈspiː.kɪŋ ˈseʃ.ən | kʊd juː ʃer jʊr θɔːts ɔːr ə ˈpɜːr.sən.əl ɪkˈspɪr.i.əns/"
            opening_vi = f"Xin chào! Hôm nay ta sẽ luyện nói chuyên sâu về chủ đề '{custom}'. Để bắt đầu, bạn hãy chia sẻ suy nghĩ hoặc trải nghiệm cá nhân trong 2–3 câu nhé?"

    opening_msg = ConversationMessage(
        conversation_id=conv.id,
        role="assistant",
        transcript_text=opening_target,
        phonetic_annotation=opening_phonetic,
        translation_vi=opening_vi,
        audio_duration_ms=3800,
        pronunciation_assessment_json={},
        grammar_feedback_json={},
    )
    db.add(opening_msg)
    await db.commit()
    await db.refresh(conv)
    await db.refresh(opening_msg)

    return VoiceSessionDetailResponse(
        conversation_id=conv.id,
        language_code=payload.language_code,
        mode=preset.mode,
        scenario_title=conv.scenario_title,
        target_level=conv.target_level,
        speech_speed=conv.speech_speed,
        status=conv.status,
        duration_seconds=conv.duration_seconds,
        injected_mistake_ids=injected_tags,
        active_memory_prompt=active_memory_prompt,
        cue_card=preset.cue_card,
        sample_utterances=preset.sample_utterances,
        messages=[
            ConversationMessageSchema(
                id=opening_msg.id,
                role="assistant",
                transcript_text=opening_msg.transcript_text,
                phonetic_annotation=opening_msg.phonetic_annotation,
                translation_vi=opening_msg.translation_vi,
                audio_duration_ms=opening_msg.audio_duration_ms,
                pronunciation_assessment={},
                grammar_feedback={},
                created_at=opening_msg.created_at,
            )
        ],
        post_session_report=conv.post_session_report_json or {},
    )


async def get_voice_session_detail(
    db: AsyncSession,
    user_id: uuid.UUID,
    conversation_id: uuid.UUID,
) -> VoiceSessionDetailResponse:
    conv = (
        await db.execute(
            select(AIConversation)
            .options(selectinload(AIConversation.messages))
            .where(
                AIConversation.id == conversation_id,
                AIConversation.user_id == user_id,
            )
        )
    ).scalar_one_or_none()

    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy phiên hội thoại AI Voice Tutor.",
        )

    rep_meta = conv.post_session_report_json or {}
    preset = _find_preset(conv.language_code, conv.mode, rep_meta.get("scenario_id"))

    return VoiceSessionDetailResponse(
        conversation_id=conv.id,
        language_code=conv.language_code,  # type: ignore[arg-type]
        mode=conv.mode,  # type: ignore[arg-type]
        scenario_title=conv.scenario_title,
        target_level=conv.target_level,
        speech_speed=conv.speech_speed,
        status=conv.status,
        duration_seconds=conv.duration_seconds,
        injected_mistake_ids=conv.injected_mistake_ids or [],
        active_memory_prompt=str(rep_meta.get("active_memory_prompt", "")),
        cue_card=preset.cue_card,
        sample_utterances=preset.sample_utterances,
        messages=[
            ConversationMessageSchema(
                id=m.id,
                role=m.role,  # type: ignore[arg-type]
                transcript_text=m.transcript_text,
                phonetic_annotation=m.phonetic_annotation,
                translation_vi=m.translation_vi,
                audio_duration_ms=m.audio_duration_ms,
                pronunciation_assessment=m.pronunciation_assessment_json or {},
                grammar_feedback=m.grammar_feedback_json or {},
                created_at=m.created_at,
            )
            for m in sorted(conv.messages, key=lambda x: x.created_at)
        ],
        post_session_report=rep_meta,
    )


async def process_voice_turn(
    db: AsyncSession,
    user_id: uuid.UUID,
    conversation_id: uuid.UUID,
    payload: ProcessVoiceTurnRequest,
) -> ProcessVoiceTurnResponse:
    """Execute Dual-Path Processing for a spoken turn: Path A (Sync Reply) + Path B (Acoustic/Grammar Diagnostic & Mistake Ledger)."""
    conv = (
        await db.execute(
            select(AIConversation).where(
                AIConversation.id == conversation_id,
                AIConversation.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy phiên hội thoại.",
        )

    # Count existing user turns & load top injected mistakes for context-aware replies
    existing_user_msgs = (
        await db.execute(
            select(ConversationMessage.id).where(
                ConversationMessage.conversation_id == conv.id,
                ConversationMessage.role == "user",
            )
        )
    ).all()
    turn_index = len(existing_user_msgs)

    # Path B: Acoustic Phoneme/Tone & Grammar Diagnostic
    pron_diag, gram_diag = await dual_path_voice_engine.analyze_turn_dual_path(
        language_code=conv.language_code,
        user_text=payload.spoken_text,
        audio_duration_ms=payload.audio_duration_ms,
    )

    # Path A: Synchronous Tutor Reply with Implicit Recasting
    tutor_reply = await dual_path_voice_engine.generate_synchronous_tutor_reply(
        language_code=conv.language_code,
        mode=conv.mode,
        scenario_title=conv.scenario_title,
        target_level=conv.target_level,
        user_text=payload.spoken_text,
        injected_mistakes=[{"tag": t} for t in (conv.injected_mistake_ids or [])],
        grammar_diag=gram_diag,
        turn_index=turn_index,
    )

    user_msg = ConversationMessage(
        conversation_id=conv.id,
        role="user",
        transcript_text=payload.spoken_text,
        phonetic_annotation=pron_diag.tokens[0].observed_phonetic if pron_diag.tokens else "",
        translation_vi=None,
        audio_duration_ms=payload.audio_duration_ms,
        pronunciation_assessment_json=pron_diag.model_dump(mode="json"),
        grammar_feedback_json=gram_diag.model_dump(mode="json"),
    )
    assistant_msg = ConversationMessage(
        conversation_id=conv.id,
        role="assistant",
        transcript_text=tutor_reply["transcript_text"],
        phonetic_annotation=tutor_reply.get("phonetic_annotation", ""),
        translation_vi=tutor_reply.get("translation_vi"),
        audio_duration_ms=3600,
        pronunciation_assessment_json={},
        grammar_feedback_json={},
    )
    db.add_all([user_msg, assistant_msg])

    conv.duration_seconds += max(4, int(payload.audio_duration_ms / 1000) + 3)

    # Record or update mistake in Structured Mistake Ledger (learning_mistakes)
    recorded_tag: str | None = None
    if gram_diag.has_mistake and gram_diag.category_tag:
        recorded_tag = gram_diag.category_tag
        existing = (
            await db.execute(
                select(LearningMistake).where(
                    LearningMistake.user_id == user_id,
                    LearningMistake.language_code == conv.language_code,
                    LearningMistake.category_tag == gram_diag.category_tag,
                )
            )
        ).scalars().first()

        if existing:
            existing.frequency += 1
            existing.incorrect_input = gram_diag.original_text
            existing.correct_suggestion = gram_diag.recast_or_corrected_text
            existing.explanation_vi = gram_diag.explanation_vi
            existing.context_source = "speaking_studio"
            existing.mastery_score = max(0.1, round(existing.mastery_score - 0.1, 2))
            existing.priority = "high"
            existing.last_occurred_at = datetime.now(timezone.utc)
        else:
            db.add(
                LearningMistake(
                    user_id=user_id,
                    language_code=conv.language_code,
                    mistake_type=gram_diag.mistake_type or "grammar",
                    category_tag=gram_diag.category_tag,
                    incorrect_input=gram_diag.original_text,
                    correct_suggestion=gram_diag.recast_or_corrected_text,
                    explanation_vi=gram_diag.explanation_vi,
                    context_source="speaking_studio",
                    frequency=1,
                    mastery_score=0.25,
                    priority="high",
                    last_occurred_at=datetime.now(timezone.utc),
                )
            )

    # Update user XP & Speaking Skill Radar score
    profile = (
        await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    ).scalar_one_or_none()
    if profile:
        profile.total_xp += 15
        profile.today_studied_minutes = min(240, profile.today_studied_minutes + 2)

    skill_row = (
        await db.execute(
            select(SkillAssessment).where(
                SkillAssessment.user_id == user_id,
                SkillAssessment.language_code == conv.language_code,
            )
        )
    ).scalar_one_or_none()
    if skill_row:
        delta = 1.5 if not gram_diag.has_mistake else 0.5
        skill_row.speaking_score = min(100.0, round(skill_row.speaking_score + delta, 1))

    await db.commit()
    await db.refresh(user_msg)
    await db.refresh(assistant_msg)

    return ProcessVoiceTurnResponse(
        conversation_id=conv.id,
        user_message=ConversationMessageSchema(
            id=user_msg.id,
            role="user",
            transcript_text=user_msg.transcript_text,
            phonetic_annotation=user_msg.phonetic_annotation,
            translation_vi=user_msg.translation_vi,
            audio_duration_ms=user_msg.audio_duration_ms,
            pronunciation_assessment=user_msg.pronunciation_assessment_json or {},
            grammar_feedback=user_msg.grammar_feedback_json or {},
            created_at=user_msg.created_at,
        ),
        assistant_message=ConversationMessageSchema(
            id=assistant_msg.id,
            role="assistant",
            transcript_text=assistant_msg.transcript_text,
            phonetic_annotation=assistant_msg.phonetic_annotation,
            translation_vi=assistant_msg.translation_vi,
            audio_duration_ms=assistant_msg.audio_duration_ms,
            pronunciation_assessment={},
            grammar_feedback={},
            created_at=assistant_msg.created_at,
        ),
        pronunciation_diagnostic=pron_diag,
        grammar_diagnostic=gram_diag,
        recorded_mistake_tag=recorded_tag,
    )


async def complete_session_and_build_report(
    db: AsyncSession,
    user_id: uuid.UUID,
    conversation_id: uuid.UUID,
) -> PostSessionDiagnosticReportSchema:
    """Finalize voice session and synthesize comprehensive Post-Session Diagnostic Report."""
    conv = (
        await db.execute(
            select(AIConversation)
            .options(selectinload(AIConversation.messages))
            .where(
                AIConversation.id == conversation_id,
                AIConversation.user_id == user_id,
            )
        )
    ).scalar_one_or_none()
    if not conv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy phiên hội thoại.",
        )

    user_msgs = [m for m in conv.messages if m.role == "user"]
    total_turns = len(user_msgs)

    pron_scores: list[float] = []
    wpm_values: list[int] = []
    grammar_corrections: list[dict[str, Any]] = []
    pron_breakdowns: list[dict[str, Any]] = []

    for m in user_msgs:
        p_json = m.pronunciation_assessment_json or {}
        g_json = m.grammar_feedback_json or {}
        if p_json.get("overall_score"):
            pron_scores.append(float(p_json["overall_score"]))
        if g_json.get("fluency_wpm"):
            wpm_values.append(int(g_json["fluency_wpm"]))

        if g_json:
            grammar_corrections.append(
                {
                    "original_text": g_json.get("original_text", m.transcript_text),
                    "recast_or_corrected_text": g_json.get(
                        "recast_or_corrected_text", m.transcript_text
                    ),
                    "upgraded_native_expression": g_json.get("upgraded_native_expression", ""),
                    "explanation_vi": g_json.get("explanation_vi", ""),
                    "has_mistake": bool(g_json.get("has_mistake", False)),
                    "category_tag": g_json.get("category_tag"),
                }
            )
        for tok in p_json.get("tokens", []):
            pron_breakdowns.append(tok)

    avg_pron = round(sum(pron_scores) / len(pron_scores), 1) if pron_scores else 87.5
    avg_wpm = int(sum(wpm_values) / len(wpm_values)) if wpm_values else 118
    mistakes_count = sum(1 for c in grammar_corrections if c["has_mistake"])
    grammar_score = max(68.0, round(94.0 - mistakes_count * 9.5, 1))
    lexical_score = 86.0 if total_turns >= 2 else 82.0
    overall_score = round((avg_pron + grammar_score + lexical_score) / 3.0, 1)

    if conv.language_code == "zh":
        exam_rubric = {
            "system": "HSKK Speaking & HSK 3.0 Oral Rubric (Điểm đánh giá tham khảo từ AI)",
            "tone_and_sandhi_accuracy": f"{avg_pron}/100",
            "grammatical_word_order_svo": f"{grammar_score}/100",
            "lexical_appropriateness_hsk3": f"{lexical_score}/100",
            "estimated_hskk_grade": "HSKK Sơ cấp – Trung cấp (Đạt chuẩn > 60/100)",
        }
        suggested_vocab = [
            SuggestedVocabCard(
                term="地道",
                phonetic="dì dao",
                sino_vietnamese="ĐỊA ĐẠO",
                part_of_speech="adjective",
                meaning_vi="chuẩn bản xứ, chính gốc (ngôn ngữ, món ăn)",
                meaning_en="authentic; idiomatic; native-like",
                example_target="你的汉语说得非常地道！",
                example_vi="Tiếng Trung của bạn nói rất chuẩn bản xứ!",
                level_tag="HSK3-L2",
            ),
            SuggestedVocabCard(
                term="流利",
                phonetic="liú lì",
                sino_vietnamese="LƯU LỢI",
                part_of_speech="adjective",
                meaning_vi="lưu loát, trôi chảy",
                meaning_en="fluent (in speaking)",
                example_target="我希望能流利地跟中国人交流。",
                example_vi="Tôi hy vọng có thể giao tiếp lưu loát với người Trung Quốc.",
                level_tag="HSK3-L2",
            ),
        ]
        coach_summary_vi = (
            f"Bạn đã hoàn thành {total_turns} lượt phản xạ tiếng Trung với tốc độ trung bình {avg_wpm} âm tiết/phút. "
            f"Điểm thanh điệu & biến điệu đạt {avg_pron}%. "
            + (
                f"Hệ thống phát hiện {mistakes_count} lỗi cấu trúc câu/lượng từ và đã lưu vào Sổ cái lỗi sai để ôn tập."
                if mistakes_count > 0
                else "Cấu trúc câu SVO và cách dùng lượng từ của bạn rất chính xác!"
            )
        )
    else:
        est_band = round(min(8.5, max(5.5, (overall_score / 100.0) * 8.5)), 1)
        exam_rubric = {
            "system": "IELTS Speaking 4-Criteria Estimation (Lưu ý: Đây là điểm đánh giá tham khảo từ AI)",
            "estimated_overall_band": f"Band {est_band}",
            "Fluency and Coherence": f"Band {round(est_band, 1)}",
            "Lexical Resource": f"Band {round(est_band + 0.5 if est_band < 8.0 else est_band, 1)}",
            "Grammatical Range and Accuracy": f"Band {round(max(5.5, est_band - (0.5 if mistakes_count else 0.0)), 1)}",
            "Pronunciation (IPA & Connected Speech)": f"Band {round(est_band, 1)}",
        }
        suggested_vocab = [
            SuggestedVocabCard(
                term="cross-functional",
                phonetic="/ˌkrɔːs ˈfʌŋk.ʃən.əl/",
                part_of_speech="adjective",
                meaning_vi="liên phòng ban, đa chức năng",
                meaning_en="involving people from different departments working together",
                example_target="I collaborate daily with a cross-functional engineering team.",
                example_vi="Tôi làm việc hàng ngày với một đội ngũ kỹ thuật liên phòng ban.",
                level_tag="B2",
            ),
            SuggestedVocabCard(
                term="productive",
                phonetic="/prəˈdʌk.tɪv/",
                part_of_speech="adjective",
                meaning_vi="năng suất, hiệu quả cao",
                meaning_en="achieving a significant amount or result",
                example_target="We had a highly productive strategy meeting yesterday.",
                example_vi="Hôm qua chúng tôi đã có một cuộc họp chiến lược rất hiệu quả.",
                level_tag="B1",
            ),
        ]
        coach_summary_vi = (
            f"Bạn đã thực hiện {total_turns} lượt hội thoại tiếng Anh với tốc độ {avg_wpm} WPM. "
            f"Độ chính xác ngữ âm IPA & nối âm đạt {avg_pron}%. "
            + (
                f"AI Tutor đã dùng kỹ thuật Implicit Recasting để sửa {mistakes_count} lỗi ngữ pháp và cập nhật vào Sổ cái lỗi sai."
                if mistakes_count > 0
                else "Ngữ pháp và từ vựng của bạn rất tự nhiên, mạch lạc!"
            )
        )

    conv.status = "completed"
    report_obj = PostSessionDiagnosticReportSchema(
        conversation_id=conv.id,
        language_code=conv.language_code,  # type: ignore[arg-type]
        mode=conv.mode,  # type: ignore[arg-type]
        scenario_title=conv.scenario_title,
        target_level=conv.target_level,
        total_turns=total_turns,
        duration_seconds=max(45, conv.duration_seconds),
        overall_score=overall_score,
        pronunciation_or_tone_score=avg_pron,
        grammar_accuracy_score=grammar_score,
        lexical_resource_score=lexical_score,
        fluency_wpm=avg_wpm,
        hesitation_rate_label="Thấp (Phản xạ tự nhiên)" if mistakes_count <= 1 else "Trung bình",
        exam_rubric_breakdown=exam_rubric,
        coach_summary_vi=coach_summary_vi,
        grammar_and_vocab_corrections=grammar_corrections,
        pronunciation_and_tone_breakdown=pron_breakdowns,
        suggested_vocabulary=suggested_vocab,
    )

    existing_meta = dict(conv.post_session_report_json or {})
    existing_meta.update(report_obj.model_dump(mode="json"))
    conv.post_session_report_json = existing_meta
    await db.commit()

    return report_obj


async def save_voice_vocab_to_fsrs(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: SaveVoiceVocabToFSRSRequest,
) -> SaveVoiceVocabToFSRSResponse:
    """Save a suggested vocabulary item from AI Voice Tutor directly into the user's FSRS deck."""
    vocab = (
        await db.execute(
            select(Vocabulary).where(
                Vocabulary.language_code == payload.language_code,
                Vocabulary.term == payload.term,
            )
        )
    ).scalars().first()

    if not vocab:
        vocab = Vocabulary(
            language_code=payload.language_code,
            term=payload.term,
            phonetic=payload.phonetic,
            sino_vietnamese=payload.sino_vietnamese,
            part_of_speech=payload.part_of_speech,
            meaning_vi=payload.meaning_vi,
            meaning_en=payload.meaning_en or payload.meaning_vi,
            example_target=payload.example_target,
            example_phonetic="",
            example_vi=payload.example_vi,
            level_tag=payload.level_tag,
            metadata_json={"source": "ai_voice_session"},
        )
        db.add(vocab)
        await db.flush()

    uv = (
        await db.execute(
            select(UserVocabulary).where(
                UserVocabulary.user_id == user_id,
                UserVocabulary.vocabulary_id == vocab.id,
            )
        )
    ).scalars().first()

    if not uv:
        uv = UserVocabulary(
            user_id=user_id,
            vocabulary_id=vocab.id,
            state=0,
            stability=2.0,
            difficulty=4.5,
            reps=0,
            lapses=0,
            due_at=datetime.now(timezone.utc),
            source_type="ai_voice_session",
        )
        db.add(uv)
        await db.commit()
        await db.refresh(uv)
        msg = f"Đã thêm từ '{vocab.term}' vào hàng đợi ôn tập FSRS thành công!"
    else:
        uv.due_at = datetime.now(timezone.utc)
        await db.commit()
        msg = f"Từ '{vocab.term}' đã có trong kho FSRS và được ưu tiên ôn tập hôm nay!"

    return SaveVoiceVocabToFSRSResponse(
        user_vocabulary_id=uv.id,
        vocabulary_id=vocab.id,
        term=vocab.term,
        status_message_vi=msg,
    )
