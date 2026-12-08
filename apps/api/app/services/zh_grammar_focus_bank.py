"""
Curated Chinese & English Grammar Focus Bank mapped to all 12 Chinese Units (Chặng 1 -> Chặng 12)
and English CEFR levels. Designed specifically for Vietnamese learners:
- Clear Formula (Công thức)
- Vietnamese Learner Trap Comparison (Sai ❌ vs Đúng ✅)
- Natural Example Sentences with Pinyin & Vietnamese translations (with TTS support)
- Interactive 3-Question Quick Grammar Drills right inside 'Bài học hôm nay'.
"""

from typing import Any

from app.core.quiz_utils import shuffle_options
from app.services.zh_grammar_listening_expansion import EN_EXPANSION, ZH_UNIT_EXPANSIONS
from app.services.zh_grammar_structures_extra import (
    ZH_EXTRA_GRAMMAR_POINTS,
    ZH_EXTRA_STRUCTURE_DRILLS,
)


ZH_UNIT_GRAMMAR_BANK: dict[int, dict[str, Any]] = {
    1: {
        "focus_title_vi": "Ngữ pháp Nền tảng Nhập môn: Trật tự câu cơ bản, Câu chữ 是 & Biến điệu khi ghép câu",
        "stage_label": "Chặng 1 • Nền tảng Pinyin & Câu HSK 1",
        "tip_vi": "Dù đang ở chặng Pinyin, nắm trước 3 khung câu vàng này giúp bạn đặt câu tiếng Trung chuẩn ngay từ tuần đầu tiên.",
        "grammar_points": [
            {
                "id": "u1-g1",
                "title": "1. Câu khẳng định & phủ định với 是 (shì — là)",
                "formula": "Chủ ngữ (S) + 是 / 不是 (bú shì) + Danh từ (N)",
                "explanation_vi": "Chỉ dùng 是 để nối Chủ ngữ với DANH TỪ (tên, nghề nghiệp, quốc tịch). Tuyệt đối không dùng 是 trước tính từ. Lưu ý 不 đứng trước 是 (thanh 4) đọc biến điệu thành bú shì.",
                "wrong_example": "我是很好。(Dịch sai từ tiếng Anh 'I am very good')",
                "right_example": "我是越南人，我不是老师。",
                "right_pinyin": "Wǒ shì Yuènánrén, wǒ bú shì lǎoshī.",
                "right_meaning_vi": "Tôi là người Việt Nam, tôi không phải là giáo viên.",
                "examples": [
                    {
                        "hanzi": "她是我的汉语老师。",
                        "pinyin": "Tā shì wǒ de Hànyǔ lǎoshī.",
                        "meaning_vi": "Cô ấy là giáo viên tiếng Trung của tôi.",
                    },
                    {
                        "hanzi": "他不是美国人，他是中国人。",
                        "pinyin": "Tā bú shì Měiguórén, tā shì Zhōngguórén.",
                        "meaning_vi": "Anh ấy không phải người Mỹ, anh ấy là người Trung Quốc.",
                    },
                ],
            },
            {
                "id": "u1-g2",
                "title": "2. Vị ngữ Tính từ (BỎ 是, thêm phó từ đệm 很)",
                "formula": "Chủ ngữ (S) + 很 / 非常 / 不 + Tính từ (Adj)",
                "explanation_vi": "Trong tiếng Trung, tính từ tự làm vị ngữ mà không cần 是. Khi nói bình thường (không so sánh), luôn đặt phó từ 很 đệm trước tính từ (ví dụ: 很好, 很忙).",
                "wrong_example": "今天天气是很热。",
                "right_example": "今天天气很热，但是我很高兴。",
                "right_pinyin": "Jīntiān tiānqì hěn rè, dànshì wǒ hěn gāoxìng.",
                "right_meaning_vi": "Hôm nay trời rất nóng, nhưng tôi rất vui.",
                "examples": [
                    {
                        "hanzi": "我很好，谢谢你！",
                        "pinyin": "Wǒ hěn hǎo, xièxie nǐ!",
                        "meaning_vi": "Tôi rất khỏe, cảm ơn bạn!",
                    },
                    {
                        "hanzi": "汉语不难，很有意思。",
                        "pinyin": "Hànyǔ bù nán, hěn yǒu yìsi.",
                        "meaning_vi": "Tiếng Hán không khó, rất thú vị.",
                    },
                ],
            },
            {
                "id": "u1-g3",
                "title": "3. Câu hỏi Có/Không với trợ từ 吗 (ma) & Quy tắc thanh điệu",
                "formula": "Câu trần thuật + 吗？ (KHÔNG đảo ngữ như tiếng Anh!)",
                "explanation_vi": "Muốn biến bất kỳ câu khẳng định nào thành câu hỏi Có/Không, chỉ cần giữ nguyên trật tự câu và thêm 吗 (thanh nhẹ) ở cuối.",
                "wrong_example": "你叫什么名字吗？ (Thừa 吗 khi đã có 什么!)",
                "right_example": "你忙吗？你是学生吗？",
                "right_pinyin": "Nǐ máng ma? Nǐ shì xuésheng ma?",
                "right_meaning_vi": "Bạn có bận không? Bạn là sinh viên phải không?",
                "examples": [
                    {
                        "hanzi": "你喜欢喝茶吗？",
                        "pinyin": "Nǐ xǐhuan hē chá ma?",
                        "meaning_vi": "Bạn có thích uống trà không?",
                    },
                    {
                        "hanzi": "明天你去学校吗？",
                        "pinyin": "Míngtiān nǐ qù xuéxiào ma?",
                        "meaning_vi": "Ngày mai bạn có đến trường không?",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u1-qd1",
                "pattern_tag": "Vị ngữ tính từ (Bỏ 是)",
                "question": "Chọn câu ĐÚNG ngữ pháp cho nghĩa 'Hôm nay tôi rất khỏe':",
                "options": ["今天我很好。", "今天我是很好。", "今天我好很。", "我是今天很好。"],
                "correct_answer": "今天我很好。",
                "explanation_vi": "Trước tính từ 好 dùng 很 đệm (很好), tuyệt đối không đặt 是 trước tính từ.",
            },
            {
                "drill_id": "u1-qd2",
                "pattern_tag": "Câu hỏi 吗",
                "question": "Câu hỏi nào dưới đây ĐÚNG ngữ pháp tiếng Trung?",
                "options": [
                    "你是越南人吗？",
                    "你叫什么名字吗？",
                    "你是谁吗？",
                    "你家有几口人吗？",
                ],
                "correct_answer": "你是越南人吗？",
                "explanation_vi": "Chỉ thêm 吗 vào câu trần thuật để hỏi Có/Không; khi câu đã có đại từ nghi vấn (什么, 谁, 几) thì CẤM thêm 吗.",
            },
            {
                "drill_id": "u1-qd3",
                "pattern_tag": "Biến điệu 不 với 是",
                "question": "Trong câu phủ định '我不是老师 (Tôi không phải giáo viên)', cụm '不是' phát âm chuẩn là:",
                "options": ["bú shì", "bù shì", "bǔ shì", "bū shì"],
                "correct_answer": "bú shì",
                "explanation_vi": "不 (bù) đứng trước âm tiết thanh 4 (shì) bắt buộc biến điệu sang thanh 2 (bú shì).",
            },
        ],
    },
    2: {
        "focus_title_vi": "Ngữ pháp HSK 1 Cốt lõi: Trật tự câu Thời gian–Địa điểm, Phân biệt 二/两 & Câu hỏi Chính phản",
        "stage_label": "Chặng 2 • Ngữ pháp Xương sống HSK 1",
        "tip_vi": "80% lỗi sai của người Việt ở HSK 1 nằm ở việc đặt nơi chốn/thời gian cuối câu và nhầm 二/两. Nắm chắc 3 công thức này là bạn vượt trội ngay!",
        "grammar_points": [
            {
                "id": "u2-g1",
                "title": "1. Trật tự câu chuẩn: Thời gian + 在 Địa điểm + Động từ",
                "formula": "Chủ ngữ (S) + Thời gian + 在 + Địa điểm + Động từ (V) + Tân ngữ (O)",
                "explanation_vi": "Ngược với tiếng Việt ('Tôi học tiếng Trung ở trường hôm nay'), tiếng Trung bắt buộc đưa THỜI GIAN và ĐỊA ĐIỂM (在 + Nơi chốn) lên TRƯỚC động từ chính.",
                "wrong_example": "我学习汉语在学校今天。",
                "right_example": "我今天在学校学习汉语。",
                "right_pinyin": "Wǒ jīntiān zài xuéxiào xuéxí Hànyǔ.",
                "right_meaning_vi": "Hôm nay tôi học tiếng Trung ở trường.",
                "examples": [
                    {
                        "hanzi": "我姐姐在医院工作。",
                        "pinyin": "Wǒ jiějie zài yīyuàn gōngzuò.",
                        "meaning_vi": "Chị gái tôi làm việc ở bệnh viện.",
                    },
                    {
                        "hanzi": "我们晚上七点在饭馆吃饭。",
                        "pinyin": "Wǒmen wǎnshang qī diǎn zài fànguǎn chīfàn.",
                        "meaning_vi": "7 giờ tối chúng tôi ăn cơm ở nhà hàng.",
                    },
                ],
            },
            {
                "id": "u2-g2",
                "title": "2. Phân biệt chuẩn xác 二 (èr) và 两 (liǎng)",
                "formula": "两 + Lượng từ (两个, 两本, 两点) ≠ 二 (đếm số, số thứ tự 第二, ngày tháng 二月)",
                "explanation_vi": "Cứ đứng ngay trước lượng từ đếm số lượng (2 người, 2 quyển sách, 2 giờ) thì PHẢI dùng 两. Khi đếm số, nói số thứ tự hoặc ngày/tháng thì dùng 二.",
                "wrong_example": "我有二个朋友和二本汉语书。",
                "right_example": "我有两个朋友和两本汉语书。",
                "right_pinyin": "Wǒ yǒu liǎng gè péngyou hé liǎng běn Hànyǔ shū.",
                "right_meaning_vi": "Tôi có hai người bạn và hai quyển sách tiếng Trung.",
                "examples": [
                    {
                        "hanzi": "现在两点半。",
                        "pinyin": "Xiànzài liǎng diǎn bàn.",
                        "meaning_vi": "Bây giờ là 2 giờ rưỡi.",
                    },
                    {
                        "hanzi": "今天是二月十二号。",
                        "pinyin": "Jīntiān shì èryuè shí'èr hào.",
                        "meaning_vi": "Hôm nay là ngày 12 tháng 2.",
                    },
                ],
            },
            {
                "id": "u2-g3",
                "title": "3. Câu hỏi Chính phản (V不V / Adj不Adj) & Sở hữu 的",
                "formula": "S + V 不 V + O？ (KHÔNG thêm 吗!) | Định ngữ + 的 + Danh từ trung tâm",
                "explanation_vi": "Câu hỏi chính phản lặp lại động từ/tính từ với 不 ở giữa (去不去, 忙不忙) và tuyệt đối không thêm 吗. Định ngữ sở hữu luôn đứng TRƯỚC danh từ (我的书).",
                "wrong_example": "你去不去北京吗？",
                "right_example": "你去不去北京？ / 你今天忙不忙？",
                "right_pinyin": "Nǐ qù bu qù Běijīng? / Nǐ jīntiān máng bu máng?",
                "right_meaning_vi": "Bạn có đi Bắc Kinh không? / Hôm nay bạn có bận không?",
                "examples": [
                    {
                        "hanzi": "你想不想喝咖啡？",
                        "pinyin": "Nǐ xiǎng bu xiǎng hē kāfēi?",
                        "meaning_vi": "Bạn có muốn uống cà phê không?",
                    },
                    {
                        "hanzi": "这是我朋友的汉语词典。",
                        "pinyin": "Zhè shì wǒ péngyou de Hànyǔ cídiǎn.",
                        "meaning_vi": "Đây là từ điển tiếng Trung của bạn tôi.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u2-qd1",
                "pattern_tag": "Trật tự câu SVO",
                "question": "Sắp xếp đúng câu 'Chiều mai tôi đọc sách ở thư viện (图书馆)':",
                "options": [
                    "我明天下午在图书馆看书。",
                    "我看书在图书馆明天下午。",
                    "我在图书馆看书明天下午。",
                    "明天下午看书我在图书馆。",
                ],
                "correct_answer": "我明天下午在图书馆看书。",
                "explanation_vi": "Thời gian (明天下午) + 在 Địa điểm (在图书馆) luôn đứng trước Động từ (看书).",
            },
            {
                "drill_id": "u2-qd2",
                "pattern_tag": "二 vs 两",
                "question": "Điền cặp số chuẩn: 'Lúc ___ giờ tôi mua ___ cốc trà sữa vào ngày ___ tháng 5':",
                "options": ["两 / 两 / 二", "二 / 二 / 两", "两 / 二 / 二", "二 / 两 / 两"],
                "correct_answer": "两 / 两 / 二",
                "explanation_vi": "两点 (2 giờ), 两杯 (2 cốc — trước lượng từ) dùng 两; ngày mùng 2 (二号) dùng 二.",
            },
            {
                "drill_id": "u2-qd3",
                "pattern_tag": "Câu hỏi chính phản",
                "question": "Chọn câu hỏi chính phản ĐÚNG 100%:",
                "options": [
                    "你喜不喜欢吃中国菜？",
                    "你喜不喜欢吃中国菜吗？",
                    "你喜欢吃中国菜不吗？",
                    "你是不是喜欢吗？",
                ],
                "correct_answer": "你喜不喜欢吃中国菜？",
                "explanation_vi": "Động từ 2 âm tiết (喜欢) rút gọn thành '喜不喜欢' và không thêm 吗 ở cuối câu.",
            },
        ],
    },
    3: {
        "focus_title_vi": "Ngữ pháp HSK 1–2: Trợ từ Thời thái (正在/了/过), Phủ định 没 & Câu Tồn tại (在 vs 有)",
        "stage_label": "Chặng 3 • Thời thái & Không gian HSK 1–2",
        "tip_vi": "Tiếng Trung không chia động từ theo thì — toàn bộ 'thì' đều nằm ở 3 trợ từ 正在, 了, 过 và phân biệt chuẩn 在 với 有!",
        "grammar_points": [
            {
                "id": "u3-g1",
                "title": "1. Bộ 3 Trợ từ Thời thái & Quy tắc CẤM '没 + 了'",
                "formula": "正在 + V (Đang) | V + 了 (Đã hoàn thành) | V + 过 (Đã từng) | Phủ định: 没 + V (BỎ 了!)",
                "explanation_vi": "Khi phủ định việc chưa xảy ra trong quá khứ dùng 没(有) + V và BẮT BUỘC bỏ 了 đi. Nhưng với trải nghiệm 过 thì giữ nguyên 过 (没去过).",
                "wrong_example": "昨天我没吃了晚饭。",
                "right_example": "昨天我没吃晚饭，我只喝了一杯牛奶。",
                "right_pinyin": "Zuótiān wǒ méi chī wǎnfàn, wǒ zhǐ hē le yì bēi niúnǎi.",
                "right_meaning_vi": "Hôm qua tôi chưa ăn tối, tôi chỉ uống một cốc sữa.",
                "examples": [
                    {
                        "hanzi": "妹妹正在房间里做作业呢。",
                        "pinyin": "Mèimei zhèngzài fángjiān lǐ zuò zuòyè ne.",
                        "meaning_vi": "Em gái đang làm bài tập trong phòng đấy.",
                    },
                    {
                        "hanzi": "我去过上海，但是没去过北京。",
                        "pinyin": "Wǒ qù guo Shànghǎi, dànshì méi qù guo Běijīng.",
                        "meaning_vi": "Tôi đã từng đi Thượng Hải, nhưng chưa từng đi Bắc Kinh.",
                    },
                ],
            },
            {
                "id": "u3-g2",
                "title": "2. Phân biệt vị trí 在 (vật đã biết) vs tồn tại 有 (vật chưa biết)",
                "formula": "Vật cụ thể + 在 + Nơi chốn  ≠  Nơi chốn + 有 + Số lượng + Vật",
                "explanation_vi": "Muốn nói 'Ở đâu có cái gì', đưa ĐỊA ĐIỂM lên đầu câu trước 有. Muốn nói 'Cái gì của ai đang ở đâu', đưa VẬT lên đầu trước 在.",
                "wrong_example": "有一家咖啡馆在银行旁边。",
                "right_example": "银行旁边有一家咖啡馆。",
                "right_pinyin": "Yínháng pángbiān yǒu yì jiā kāfēiguǎn.",
                "right_meaning_vi": "Bên cạnh ngân hàng có một quán cà phê.",
                "examples": [
                    {
                        "hanzi": "我的手机在桌子上。",
                        "pinyin": "Wǒ de shǒujī zài zhuōzi shang.",
                        "meaning_vi": "Điện thoại của tôi ở trên bàn.",
                    },
                    {
                        "hanzi": "桌子上有两本中文书。",
                        "pinyin": "Zhuōzi shang yǒu liǎng běn Zhōngwén shū.",
                        "meaning_vi": "Trên bàn có hai quyển sách tiếng Trung.",
                    },
                ],
            },
            {
                "id": "u3-g3",
                "title": "3. Phân biệt Động từ Năng nguyện 会 / 能 / 可以",
                "formula": "会 (kỹ năng qua học tập / sẽ xảy ra) • 能 (khả năng khách quan) • 可以 (xin phép)",
                "explanation_vi": "Học mới biết làm (bơi, nấu ăn, nói tiếng Trung) dùng 会. Xin phép/cấm đoán dùng 可以/不能 (không bao giờ trả lời từ chối xin phép bằng 不会!).",
                "wrong_example": "对不起，这里不会停车。(Sai khi cấm đỗ xe)",
                "right_example": "对不起，这里不能停车。",
                "right_pinyin": "Duìbuqǐ, zhèlǐ bù néng tíngchē.",
                "right_meaning_vi": "Xin lỗi, ở đây không được đỗ xe.",
                "examples": [
                    {
                        "hanzi": "我会说汉语，也会做中国菜。",
                        "pinyin": "Wǒ huì shuō Hànyǔ, yě huì zuò Zhōngguó cài.",
                        "meaning_vi": "Tôi biết nói tiếng Trung, cũng biết nấu món Trung Quốc.",
                    },
                    {
                        "hanzi": "请问，这里可以拍照吗？",
                        "pinyin": "Qǐngwèn, zhèlǐ kěyǐ pāizhào ma?",
                        "meaning_vi": "Xin hỏi ở đây có được chụp ảnh không?",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u3-qd1",
                "pattern_tag": "Phủ định 没 + V",
                "question": "Chọn câu ĐÚNG cho nghĩa 'Sáng nay tôi vẫn chưa uống cà phê':",
                "options": [
                    "今天早上我还没喝咖啡。",
                    "今天早上我还没喝了咖啡。",
                    "今天早上我不喝咖啡了。",
                    "今天早上我没喝过咖啡了。",
                ],
                "correct_answer": "今天早上我还没喝咖啡。",
                "explanation_vi": "Phủ định hành động chưa diễn ra dùng 还没 + V, tuyệt đối không đi cùng 了.",
            },
            {
                "drill_id": "u3-qd2",
                "pattern_tag": "Câu tồn tại 有",
                "question": "Dịch chuẩn câu 'Trong phòng học có 15 học sinh':",
                "options": [
                    "教室里有十五个学生。",
                    "十五个学生有在教室里。",
                    "教室里在十五个学生。",
                    "里教室有十五个学生。",
                ],
                "correct_answer": "教室里有十五个学生。",
                "explanation_vi": "Nơi chốn + Phương vị từ (教室里) + 有 + Đối tượng tồn tại (十五个学生).",
            },
            {
                "drill_id": "u3-qd3",
                "pattern_tag": "会 vs 不能",
                "question": "Điền động từ đúng: 'Hôm nay tôi bị ốm rồi, ___ đi đá bóng cùng các bạn được': 今天我生病了，___跟你们去踢足球了。",
                "options": ["不能", "不会", "没会", "不是"],
                "correct_answer": "不能",
                "explanation_vi": "Điều kiện khách quan (bị ốm) cản trở việc thực hiện hành động → dùng 不能.",
            },
        ],
    },
    4: {
        "focus_title_vi": "Ngữ pháp Chốt HSK 3.0 Cấp 1: Nhấn mạnh quá khứ 是…的, Khoảng cách 离 & Sắp xảy ra 就要…了",
        "stage_label": "Chặng 4 • Hoàn thiện Ngữ pháp HSK 1–2",
        "tip_vi": "3 cấu trúc này xuất hiện cực dày trong đề Đọc–Nghe HSK 2 và HSK 3.0 Cấp 1. Nắm rõ điều kiện dùng 就要…了 vs 快要…了 để không dính bẫy!",
        "grammar_points": [
            {
                "id": "u4-g1",
                "title": "1. Cấu trúc nhấn mạnh quá khứ 是…的 (Thời gian / Địa điểm / Phương thức)",
                "formula": "S + 是 + [Thời gian / Nơi chốn / Cách thức] + V + 的 | Phủ định: S + 不是 + … + 的",
                "explanation_vi": "Dùng cho sự việc ĐÃ XẢY RA khi muốn nhấn mạnh chi tiết 'khi nào, ở đâu, bằng phương tiện gì, đi cùng ai'. Phủ định luôn là 不是…的 (không nói 没是).",
                "wrong_example": "我没是坐飞机来的。",
                "right_example": "我不是坐飞机来的，我是坐高铁来的。",
                "right_pinyin": "Wǒ bú shì zuò fēijī lái de, wǒ shì zuò gāotiě lái de.",
                "right_meaning_vi": "Tôi không phải đi máy bay tới, tôi đi tàu cao tốc tới.",
                "examples": [
                    {
                        "hanzi": "你们是什么时候认识的？",
                        "pinyin": "Nǐmen shì shénme shíhou rènshi de?",
                        "meaning_vi": "Các bạn quen nhau từ khi nào thế?",
                    },
                    {
                        "hanzi": "这件衣服是在网上买的。",
                        "pinyin": "Zhè jiàn yīfu shì zài wǎngshang mǎi de.",
                        "meaning_vi": "Chiếc áo này là mua trên mạng đấy.",
                    },
                ],
            },
            {
                "id": "u4-g2",
                "title": "2. Nói khoảng cách với giới từ 离 (lí)",
                "formula": "A + 离 + B + 很远 / 很近 / [Khoảng cách]",
                "explanation_vi": "Tuyệt đối không ghép thẳng 'Nhà tôi gần công ty = 我家很近公司'. Bắt buộc đặt giới từ 离 ở giữa hai địa điểm A và B.",
                "wrong_example": "我家很近地铁站。",
                "right_example": "我家离地铁站很近，走路只要五分钟。",
                "right_pinyin": "Wǒ jiā lí dìtiězhàn hěn jìn, zǒulù zhǐ yào wǔ fēnzhōng.",
                "right_meaning_vi": "Nhà tôi rất gần ga tàu điện ngầm, đi bộ chỉ mất 5 phút.",
                "examples": [
                    {
                        "hanzi": "学校离机场远不远？",
                        "pinyin": "Xuéxiào lí jīchǎng yuǎn bu yuǎn?",
                        "meaning_vi": "Trường học cách sân bay có xa không?",
                    },
                ],
            },
            {
                "id": "u4-g3",
                "title": "3. Phân biệt 快要…了 và 就要…了 (Sắp xảy ra)",
                "formula": "Không có mốc thời gian cụ thể: 快(要)…了 | Có mốc thời gian cụ thể phía trước: CHỈ dùng 就要…了",
                "explanation_vi": "Khi đầu câu có thời gian cụ thể như 明天, 下个月, 八点 thì bắt buộc dùng 就要…了, không được dùng 快要…了.",
                "wrong_example": "下个星期快要放假了。",
                "right_example": "下个星期就要放假了！",
                "right_pinyin": "Xià gè xīngqī jiùyào fàngjià le!",
                "right_meaning_vi": "Tuần sau là sắp được nghỉ lễ rồi!",
                "examples": [
                    {
                        "hanzi": "天黑了，快要下雨了。",
                        "pinyin": "Tiān hēi le, kuàiyào xiàyǔ le.",
                        "meaning_vi": "Trời tối rồi, sắp mưa rồi.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u4-qd1",
                "pattern_tag": "Nhấn mạnh 是…的",
                "question": "Hỏi 'Quyển sách này bạn mua ở đâu thế?' bằng cấu trúc nhấn mạnh 是…的:",
                "options": [
                    "这本书你是在哪儿买的？",
                    "这本书你在哪儿是买的？",
                    "这本书你买是在哪儿的？",
                    "这本书你是买在哪儿了？",
                ],
                "correct_answer": "这本书你是在哪儿买的？",
                "explanation_vi": "Chi tiết muốn nhấn mạnh (在哪儿) đứng ngay sau 是, và 的 chốt cuối câu.",
            },
            {
                "drill_id": "u4-qd2",
                "pattern_tag": "Giới từ 离",
                "question": "Hoàn thành câu 'Công ty cách nhà tôi không xa lắm': 公司___我家不太远。",
                "options": ["离", "在", "从", "对"],
                "correct_answer": "离",
                "explanation_vi": "Công thức khoảng cách chuẩn: A 离 B + 远/近.",
            },
            {
                "drill_id": "u4-qd3",
                "pattern_tag": "就要…了 vs 快要…了",
                "question": "Câu nào ĐÚNG chuẩn khi có thời gian cụ thể 'Tháng 9'?",
                "options": [
                    "九月我就要去中国留学了。",
                    "九月我快要去中国留学了。",
                    "快要九月我去中国留学了。",
                    "九月我没要去中国留学了。",
                ],
                "correct_answer": "九月我就要去中国留学了。",
                "explanation_vi": "Có mốc thời gian cụ thể '九月' phía trước nên dùng 就要…了.",
            },
        ],
    },
    5: {
        "focus_title_vi": "Ngữ pháp Xương sống HSK 3: So sánh 比, Bổ ngữ 得, Câu chữ 把 & Bị động 被",
        "stage_label": "Chặng 5 • 4 Trụ cột Ngữ pháp HSK 3",
        "tip_vi": "Đây là 4 điểm ngữ pháp quan trọng nhất quyết định trình độ Trung cấp tiếng Trung. Nắm chắc vị trí phó từ phủ định trong câu 把/被 là ghi điểm tuyệt đối!",
        "grammar_points": [
            {
                "id": "u5-g1",
                "title": "1. Câu so sánh chữ 比 (KHÔNG dùng 很 trước tính từ!)",
                "formula": "A + 比 + B + Adj + 得多 / 多了 / 一点儿 / Số lượng cụ thể",
                "explanation_vi": "Người Việt hay dịch 'hơn rất nhiều = 比…很…' (SAI!). Trong câu 比 tuyệt đối không đặt 很/非常 trước tính từ; muốn nhấn mạnh hơn nhiều thì đặt 得多 hoặc 多了 ở SAU tính từ.",
                "wrong_example": "今天比昨天很冷。",
                "right_example": "今天比昨天冷得多。",
                "right_pinyin": "Jīntiān bǐ zuótiān lěng de duō.",
                "right_meaning_vi": "Hôm nay lạnh hơn hôm qua nhiều.",
                "examples": [
                    {
                        "hanzi": "哥哥比我大三岁。",
                        "pinyin": "Gēge bǐ wǒ dà sān suì.",
                        "meaning_vi": "Anh trai lớn hơn tôi 3 tuổi.",
                    },
                    {
                        "hanzi": "坐高铁比开车快多了。",
                        "pinyin": "Zuò gāotiě bǐ kāichē kuài duō le.",
                        "meaning_vi": "Đi tàu cao tốc nhanh hơn lái xe nhiều.",
                    },
                ],
            },
            {
                "id": "u5-g2",
                "title": "2. Câu chữ 把 (Xử lý tân ngữ — Không để động từ đứng trơ!)",
                "formula": "S + (没/不/别) + 把 + Tân ngữ xác định + Động từ + Thành phần bổ trợ (了/在…/完/给…)",
                "explanation_vi": "Câu chữ 把 nhấn mạnh hành động làm thay đổi vị trí/trạng thái tân ngữ. Động từ phía sau BẮT BUỘC có thành phần đi kèm, và 没/不/想 luôn đặt TRƯỚC 把.",
                "wrong_example": "我把作业没做。 (2 lỗi: 没 đặt sai chỗ + 动 từ đứng trơ)",
                "right_example": "我还没把作业做完。",
                "right_pinyin": "Wǒ hái méi bǎ zuòyè zuò wán.",
                "right_meaning_vi": "Tôi vẫn chưa làm xong bài tập.",
                "examples": [
                    {
                        "hanzi": "请把空调关了再出门。",
                        "pinyin": "Qǐng bǎ kōngtiáo guān le zài chūmén.",
                        "meaning_vi": "Làm ơn tắt điều hòa rồi hãy ra khỏi nhà.",
                    },
                ],
            },
            {
                "id": "u5-g3",
                "title": "3. Phân biệt Phó từ 才 (muộn/chậm) vs 就 (sớm/nhanh)",
                "formula": "就 + V + 了 (sớm, nhanh, dễ dàng) ≠ 才 + V (muộn, lâu, khó — thường KHÔNG có 了 cuối câu)",
                "explanation_vi": "Cùng một khung giờ nhưng thái độ khác nhau dùng từ khác nhau: 7 giờ đã tới (sớm → 就), 9 giờ mới tới (muộn → 才).",
                "wrong_example": "他等了两个小时才来了。(Thừa 了 với 才)",
                "right_example": "我七点就到了，他九点才来。",
                "right_pinyin": "Wǒ qī diǎn jiù dào le, tā jiǔ diǎn cái lái.",
                "right_meaning_vi": "7 giờ tôi đã đến rồi, 9 giờ anh ấy mới tới.",
                "examples": [
                    {
                        "hanzi": "这个汉字我学了三遍才记住。",
                        "pinyin": "Zhège Hànzì wǒ xué le sān biàn cái jìzhù.",
                        "meaning_vi": "Chữ Hán này tôi học 3 lần mới nhớ được.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u5-qd1",
                "pattern_tag": "Câu so sánh 比",
                "question": "Tìm câu so sánh ĐÚNG chuẩn ngữ pháp HSK 3:",
                "options": [
                    "学汉语比我想象的容易得多。",
                    "学汉语比我想象的很容易。",
                    "学汉语比我想象的非常容易。",
                    "学汉语很比我想象的容易。",
                ],
                "correct_answer": "学汉语比我想象的容易得多。",
                "explanation_vi": "Đặt 得多 sau tính từ 容易 để chỉ mức độ 'hơn nhiều', không dùng 很/非常 trước tính từ.",
            },
            {
                "drill_id": "u5-qd2",
                "pattern_tag": "Câu chữ 把",
                "question": "Câu chữ 把 nào đúng cho nghĩa 'Đừng quên đặt chìa khóa lên bàn'?",
                "options": [
                    "别忘了把钥匙放在桌子上。",
                    "别忘了把钥匙放。",
                    "把钥匙别忘了放在桌子上。",
                    "别忘了钥匙把放在桌子上。",
                ],
                "correct_answer": "别忘了把钥匙放在桌子上。",
                "explanation_vi": "别忘了 đứng trước 把, và động từ 放 có bổ ngữ vị trí 在桌子上 đi kèm phía sau.",
            },
            {
                "drill_id": "u5-qd3",
                "pattern_tag": "才 vs 就",
                "question": "Bài tập này dễ quá, tôi chỉ làm 10 phút ĐÃ xong rồi: '这道题很简单，我十分钟___做完了。'",
                "options": ["就", "才", "被", "再"],
                "correct_answer": "就",
                "explanation_vi": "Nhấn mạnh làm nhanh, mất ít thời gian → dùng 就.",
            },
        ],
    },
    6: {
        "focus_title_vi": "Ngữ pháp HSK 3 Nâng cao: Bổ ngữ Kết quả, Xu hướng kép & Bổ ngữ Thời lượng",
        "stage_label": "Chặng 6 • Hệ thống Bổ ngữ Tiếng Trung",
        "tip_vi": "Bổ ngữ (补语) là linh hồn của tiếng Trung giúp câu ngắn gọn mà chuẩn bản xứ: chỉ cần gắn thêm 1 chữ (完, 懂, 见, 出来) sau động từ!",
        "grammar_points": [
            {
                "id": "u6-g1",
                "title": "1. Bổ ngữ Kết quả (Động từ + 完 / 懂 / 见 / 错 / 好 / 到)",
                "formula": "V + Bổ ngữ kết quả (做完, 听懂, 找到, 准备好) | Phủ định: 没 + V + Kết quả (没听懂)",
                "explanation_vi": "Động từ đơn lẻ chỉ nêu hành động (看 = nhìn, 找 = tìm); gắn bổ ngữ kết quả mới thể hiện kết cục (看见 = nhìn thấy, 找到 = tìm thấy).",
                "wrong_example": "我找了半天，但是没找我的钥匙。",
                "right_example": "我找了半天，但是没找到我的钥匙。",
                "right_pinyin": "Wǒ zhǎo le bàntiān, dànshì méi zhǎodào wǒ de yàoshi.",
                "right_meaning_vi": "Tôi tìm mãi mà không tìm thấy chìa khóa.",
                "examples": [
                    {
                        "hanzi": "老师说得太快，我没听懂。",
                        "pinyin": "Lǎoshī shuō de tài kuài, wǒ méi tīngdǒng.",
                        "meaning_vi": "Thầy nói nhanh quá, tôi nghe không hiểu.",
                    },
                ],
            },
            {
                "id": "u6-g2",
                "title": "2. Vị trí Tân ngữ Địa điểm trong Bổ ngữ Xu hướng kép",
                "formula": "V + 上/下/进/出/回 + [Địa điểm] + 来/去  (Kẹp địa điểm vào GIỮA!)",
                "explanation_vi": "Nếu tân ngữ là địa điểm (教室, 家, 办公室), bắt buộc đặt địa điểm TRƯỚC 来/去: 走进教室来 (không nói 走进来教室).",
                "wrong_example": "他跑进去教室了。",
                "right_example": "他跑进教室去了。",
                "right_pinyin": "Tā pǎo jìn jiàoshì qù le.",
                "right_meaning_vi": "Cậu ấy chạy vào trong lớp học rồi.",
                "examples": [
                    {
                        "hanzi": "我没看出来他是你的哥哥。",
                        "pinyin": "Wǒ méi kàn chūlái tā shì nǐ de gēge.",
                        "meaning_vi": "Tôi không nhận ra anh ấy là anh trai của bạn.",
                    },
                ],
            },
            {
                "id": "u6-g3",
                "title": "3. Bổ ngữ Thời lượng & Động từ ly hợp (睡觉 / 游泳)",
                "formula": "S + V + 了 + Thời lượng + (的) + Tân ngữ | Đại từ nhân xưng đứng TRƯỚC thời lượng: 等了他半个小时",
                "explanation_vi": "Với động từ ly hợp như 睡觉, 游泳, 见面, phải tách đôi kẹp thời lượng vào giữa (睡了八个小时觉). Với đại từ 他/你, đặt đại từ trước thời lượng.",
                "wrong_example": "我等了三十分钟他。",
                "right_example": "我等了他三十分钟。",
                "right_pinyin": "Wǒ děng le tā sānshí fēnzhōng.",
                "right_meaning_vi": "Tôi đã đợi anh ấy 30 phút rồi.",
                "examples": [
                    {
                        "hanzi": "我学了两年汉语了。",
                        "pinyin": "Wǒ xué le liǎng nián Hànyǔ le.",
                        "meaning_vi": "Tôi đã học tiếng Trung được hai năm rồi (và vẫn đang học).",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u6-qd1",
                "pattern_tag": "Bổ ngữ kết quả",
                "question": "Điền bổ ngữ kết quả phù hợp: '晚饭已经做___了，大家快来吃吧！(Cơm tối đã nấu xong đâu vào đấy rồi)'",
                "options": ["好", "错", "见", "懂"],
                "correct_answer": "好",
                "explanation_vi": "V + 好 biểu thị hành động đã hoàn thành ổn thỏa, sẵn sàng sử dụng (做好, 准备好).",
            },
            {
                "drill_id": "u6-qd2",
                "pattern_tag": "Bổ ngữ xu hướng + Địa điểm",
                "question": "Chọn trật tự đúng cho 'Anh ấy bước ra khỏi văn phòng rồi':",
                "options": [
                    "他走出办公室去了。",
                    "他走出去办公室了。",
                    "他办公室走出去了。",
                    "他去走出办公室了。",
                ],
                "correct_answer": "他走出办公室去了。",
                "explanation_vi": "Tân ngữ chỉ địa điểm (办公室) bắt buộc kẹp trước 来/去.",
            },
            {
                "drill_id": "u6-qd3",
                "pattern_tag": "Bổ ngữ thời lượng",
                "question": "Cách nói chuẩn nhất cho 'Hôm qua tôi bơi suốt 1 tiếng đồng hồ':",
                "options": [
                    "昨天我游了一个小时泳。",
                    "昨天我游泳了一个小时。",
                    "昨天我一个小时游泳了。",
                    "昨天我泳游了一个小时。",
                ],
                "correct_answer": "昨天我游了一个小时泳。",
                "explanation_vi": "游泳 là động từ ly hợp, tách đôi kẹp thời lượng vào giữa: 游 + 了一个小时 + 泳.",
            },
        ],
    },
    7: {
        "focus_title_vi": "Ngữ pháp HSK 4 Cốt lõi: Liên từ Logic (既然…就 / 尽管…但是) & Bổ ngữ Khả năng (V得/不)",
        "stage_label": "Chặng 7 • Ngữ pháp Lập luận HSK 4",
        "tip_vi": "Từ HSK 4 trở đi, bí quyết đạt điểm cao là nắm chắc bộ liên từ cặp để nối ý chặt chẽ và dùng thành thạo bổ ngữ khả năng (来不及, 买不起, 看得懂).",
        "grammar_points": [
            {
                "id": "u7-g1",
                "title": "1. Liên từ Logic: 既然…就… (Đã… thì…) & 尽管…但是… (Mặc dù… nhưng…)",
                "formula": "既然 + Sự thật đã rõ, 就 + Kết luận/Đề nghị  |  尽管 + Nhượng bộ, 但是/还是 + Kết quả thực tế",
                "explanation_vi": "既然 khác 因为: 既然 luôn dẫn ra một sự thật hai bên đều đã biết trước rồi suy ra lời khuyên/hành động với 就.",
                "wrong_example": "尽管天气很冷，所以我不想出门。(Nhầm nhượng bộ thành nhân quả)",
                "right_example": "既然你已经决定了，我们就全力支持你。",
                "right_pinyin": "Jìrán nǐ yǐjīng juédìng le, wǒmen jiù quánlì zhīchí nǐ.",
                "right_meaning_vi": "Đã là bạn quyết định rồi thì chúng tôi sẽ ủng hộ hết mình.",
                "examples": [
                    {
                        "hanzi": "尽管工作很忙，但是他每天还是坚持锻炼。",
                        "pinyin": "Jǐnguǎn gōngzuò hěn máng, dànshì tā měitiān háishi jiānchí duànliàn.",
                        "meaning_vi": "Mặc dù công việc rất bận, nhưng mỗi ngày anh ấy vẫn kiên trì tập thể dục.",
                    },
                ],
            },
            {
                "id": "u7-g2",
                "title": "2. Bổ ngữ Khả năng (V + 得 / 不 + Bổ ngữ)",
                "formula": "看得懂 / 看不懂 • 买得起 / 买不起 • 来得及 / 来不及 • 受得了 / 受不了",
                "explanation_vi": "Diễn tả điều kiện khách quan có cho phép đạt được kết quả hay không. Tuyệt đối KHÔNG dùng bổ ngữ khả năng trong câu chữ 把!",
                "wrong_example": "我把这篇文章看不懂。",
                "right_example": "这篇文章生词太多，我看不懂。",
                "right_pinyin": "Zhè piān wénzhāng shēngcí tài duō, wǒ kàn bu dǒng.",
                "right_meaning_vi": "Bài văn này nhiều từ mới quá, tôi đọc không hiểu nổi.",
                "examples": [
                    {
                        "hanzi": "快走吧，再不走就来不及了！",
                        "pinyin": "Kuài zǒu ba, zài bù zǒu jiù lái bu jí le!",
                        "meaning_vi": "Mau đi thôi, không đi nữa là không kịp giờ đâu!",
                    },
                ],
            },
            {
                "id": "u7-g3",
                "title": "3. Cấu trúc nhấn mạnh 连…都/也… (Ngay cả… cũng…) & 不是…而是…",
                "formula": "连 + Đối tượng cực đoan + 都/也 + V  |  不是 A，而是 B (Không phải A, mà là B)",
                "explanation_vi": "Dùng 连…都 để nhấn mạnh trường hợp bất ngờ nhất; dùng 不是…而是 để bác bỏ A và khẳng định B sắc bén.",
                "wrong_example": "他不是不喜欢，但是没时间。(Nên dùng 而是)",
                "right_example": "他连最简单的汉字都写错了。",
                "right_pinyin": "Tā lián zuì jiǎndān de Hànzì dōu xiě cuò le.",
                "right_meaning_vi": "Ngay cả chữ Hán đơn giản nhất anh ấy cũng viết sai.",
                "examples": [
                    {
                        "hanzi": "我不是不想去，而是明天要出差。",
                        "pinyin": "Wǒ bú shì bù xiǎng qù, érshì míngtiān yào chūchāi.",
                        "meaning_vi": "Tôi không phải không muốn đi, mà là ngày mai phải đi công tác.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u7-qd1",
                "pattern_tag": "既然…就…",
                "question": "Điền cặp liên từ chuẩn: '___大家都到了，我们___开始开会吧！'",
                "options": ["既然 / 就", "尽管 / 但是", "不是 / 而是", "虽然 / 却"],
                "correct_answer": "既然 / 就",
                "explanation_vi": "Dựa trên thực tế mọi người đều đã tới (既然) để đưa ra đề nghị họp ngay (就).",
            },
            {
                "drill_id": "u7-qd2",
                "pattern_tag": "Bổ ngữ khả năng",
                "question": "Hội trường nhỏ quá không đủ chỗ cho 200 người: '礼堂太小了，___两百个人。'",
                "options": ["坐不下", "坐不了了", "没坐下", "把坐不下"],
                "correct_answer": "坐不下",
                "explanation_vi": "V + 得下/不下 biểu thị không gian có chứa nổi hay không.",
            },
            {
                "drill_id": "u7-qd3",
                "pattern_tag": "不是…而是…",
                "question": "Hoàn thành câu: 'Thành công không dựa vào may mắn, mà dựa vào nỗ lực mỗi ngày': 成功___靠运气，___靠每天的努力。",
                "options": ["不是 / 而是", "不仅 / 而且", "虽然 / 但是", "只要 / 就"],
                "correct_answer": "不是 / 而是",
                "explanation_vi": "Bác bỏ vế trước và khẳng định vế sau dùng 不是…而是…",
            },
        ],
    },
    8: {
        "focus_title_vi": "Ngữ pháp HSK 4 Nâng cao: Câu hỏi Tu từ (难道…吗), Dịch Định ngữ dài & Từ dễ nhầm",
        "stage_label": "Chặng 8 • Hoàn thiện Ngữ pháp Sơ cấp HSK 3.0",
        "tip_vi": "Làm chủ câu hỏi tu từ 难道…吗 và quy tắc dịch ngược cụm 的 giúp bạn giải quyết gọn gàng phần Đọc suy luận và Dịch thuật của HSK 3.0 Cấp 3!",
        "grammar_points": [
            {
                "id": "u8-g1",
                "title": "1. Câu hỏi Tu từ 难道…吗？ (Đảo ngược nghĩa khẳng/phủ định)",
                "formula": "难道 + Khẳng định + 吗？ (= Phủ định mạnh) | 难道 + 不/没 + 吗？ (= Khẳng định mạnh)",
                "explanation_vi": "Dùng để nhấn mạnh thái độ ngạc nhiên hoặc nhắc nhở hiển nhiên. Khi làm đề đọc HSK 4, chỉ cần bỏ 难道…吗 và ĐẢO NGƯỢC nghĩa bên trong là ra ý thật của người nói!",
                "wrong_example": "Hiểu nhầm '难道你没听说过吗？' thành câu hỏi thông tin bình thường",
                "right_example": "这么重要的消息，难道你还没听说过吗？",
                "right_pinyin": "Zhème zhòngyào de xiāoxi, nándào nǐ hái méi tīngshuō guo ma?",
                "right_meaning_vi": "Tin quan trọng thế này, chẳng lẽ bạn vẫn chưa nghe nói sao? (= Đáng lẽ bạn phải biết rồi!)",
                "examples": [
                    {
                        "hanzi": "难道你不想通过HSK考试吗？",
                        "pinyin": "Nándào nǐ bù xiǎng tōngguò HSK kǎoshì ma?",
                        "meaning_vi": "Chẳng lẽ bạn không muốn đỗ kỳ thi HSK sao? (= Chắc chắn bạn muốn đỗ!)",
                    },
                ],
            },
            {
                "id": "u8-g2",
                "title": "2. Quy tắc Dịch ngược Cụm Định ngữ dài + 的",
                "formula": "[Mệnh đề/Cụm bổ nghĩa] + 的 + [Danh từ trung tâm]  →  Dịch Danh từ trung tâm TRƯỚC!",
                "explanation_vi": "Mọi thành phần miêu tả trong tiếng Trung đều đứng TRƯỚC danh từ chính và nối bằng 的. Xác định chữ sau 的 trước tiên sẽ đọc hiểu câu dài cực nhanh.",
                "wrong_example": "Đọc dịch xuôi từng chữ gây rối nghĩa câu dài HSK 4",
                "right_example": "这是我昨天在书店买的那本关于中国历史的书。",
                "right_pinyin": "Zhè shì wǒ zuótiān zài shūdiàn mǎi de nà běn guānyú Zhōngguó lìshǐ de shū.",
                "right_meaning_vi": "Đây là quyển sách về lịch sử Trung Quốc mà hôm qua tôi mua ở hiệu sách.",
                "examples": [
                    {
                        "hanzi": "站在门口跟经理说话的那个人是新来的同事。",
                        "pinyin": "Zhàn zài ménkǒu gēn jīnglǐ shuōhuà de nàge rén shì xīn lái de tóngshì.",
                        "meaning_vi": "Người đang đứng ở cửa nói chuyện với giám đốc là đồng nghiệp mới đến.",
                    },
                ],
            },
            {
                "id": "u8-g3",
                "title": "3. Phân biệt Từ loại của 刚 (Phó từ) vs 刚才 (Danh từ thời gian) & 适合 vs 合适",
                "formula": "刚 + V (vừa mới làm, phủ định đặt trước 刚才 không đặt trước 刚) | 适合 + Tân ngữ (động từ) ≠ 很合适 (tính từ)",
                "explanation_vi": "适合 là động từ mang tân ngữ trực tiếp (适合我); 合适 là tính từ không mang tân ngữ (这双鞋很合适).",
                "wrong_example": "这件衣服很适合。(Thiếu tân ngữ) / 这件衣服很合适我。(Dư tân ngữ)",
                "right_example": "这件衣服很适合我，颜色也很合适。",
                "right_pinyin": "Zhè jiàn yīfu hěn shìhé wǒ, yánsè yě hěn héshì.",
                "right_meaning_vi": "Chiếc áo này rất hợp với tôi, màu sắc cũng rất phù hợp.",
                "examples": [
                    {
                        "hanzi": "我刚下班，刚才经理还在找你。",
                        "pinyin": "Wǒ gāng xiàbān, gāngcái jīnglǐ hái zài zhǎo nǐ.",
                        "meaning_vi": "Tôi vừa mới tan làm, ban nãy giám đốc vẫn đang tìm bạn.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u8-qd1",
                "pattern_tag": "适合 vs 合适",
                "question": "Điền đúng cặp từ: 'Công việc này rất ___ tôi, mức lương cũng rất ___': 这份工作很___我，工资也很___。",
                "options": ["适合 / 合适", "合适 / 适合", "适合 / 适合", "合适 / 合适"],
                "correct_answer": "适合 / 合适",
                "explanation_vi": "Có tân ngữ '我' đi sau → dùng động từ 适合; đứng cuối làm vị ngữ tính từ → dùng 合适.",
            },
            {
                "drill_id": "u8-qd2",
                "pattern_tag": "Câu hỏi tu từ 难道",
                "question": "Câu '这点儿小困难，难道还能难倒我们吗？' mang ý nghĩa thực sự là:",
                "options": [
                    "Chút khó khăn nhỏ này chắc chắn KHÔNG thể làm khó được chúng ta!",
                    "Khó khăn này quá lớn nên chúng ta sẽ bỏ cuộc.",
                    "Hỏi xem có ai gặp khó khăn không.",
                    "Chúng ta không muốn vượt qua khó khăn.",
                ],
                "correct_answer": "Chút khó khăn nhỏ này chắc chắn KHÔNG thể làm khó được chúng ta!",
                "explanation_vi": "难道 + khẳng định + 吗 = phủ định mạnh.",
            },
            {
                "drill_id": "u8-qd3",
                "pattern_tag": "刚 vs 刚才",
                "question": "Điền từ đúng vào vị trí trước Chủ ngữ: '___谁给你打电话了？(Ban nãy ai gọi điện cho bạn thế?)'",
                "options": ["刚才", "刚", "刚刚才", "适合"],
                "correct_answer": "刚才",
                "explanation_vi": "Chỉ có danh từ thời gian 刚才 mới đứng được trước Chủ ngữ; phó từ 刚 chỉ đứng trước Động từ.",
            },
        ],
    },
    9: {
        "focus_title_vi": "Ngữ pháp Trung cấp HSK 5–6: Cấu trúc Văn viết 书面语 & Bắt lỗi 病句 Cơ bản",
        "stage_label": "Chặng 9 • Văn viết & Chẩn đoán 病句 HSK 5–6",
        "tip_vi": "Chìa khóa phá đảo HSK 6 Đọc Phần 1 (病句) là thuộc nằm lòng các mẫu câu sai kinh điển như 通过…使… (thiếu chủ ngữ) và 防止…不再… (phủ định kép).",
        "grammar_points": [
            {
                "id": "u9-g1",
                "title": "1. Lỗi Mất Chủ ngữ (缺主语): 通过/由于… + 使/让/令…",
                "formula": "SAI: 通过 + A, 使 + B + V  →  ĐÚNG: Bỏ 通过 HOẶC bỏ 使!",
                "explanation_vi": "Cả 通过 và 使 đều biến danh từ phía sau thành tân ngữ giới từ/động từ, khiến cả câu không còn chủ ngữ! Đây là bẫy số 1 của đề HSK 6.",
                "wrong_example": "通过这次培训，使我学到了很多实用技能。",
                "right_example": "通过这次培训，我学到了很多实用技能。",
                "right_pinyin": "Tōngguò zhè cì péixùn, wǒ xuédào le hěn duō shíyòng jìnéng.",
                "right_meaning_vi": "Thông qua khóa đào tạo lần này, tôi đã học được nhiều kỹ năng thực tiễn.",
                "examples": [
                    {
                        "hanzi": "这次培训使我学到了很多实用技能。",
                        "pinyin": "Zhè cì péixùn shǐ wǒ xuédào le hěn duō shíyòng jìnéng.",
                        "meaning_vi": "Khóa đào tạo lần này khiến tôi học được nhiều kỹ năng thực tiễn.",
                    },
                ],
            },
            {
                "id": "u9-g2",
                "title": "2. Khung Văn viết 书面语: 以 A 为 B & 由 + Chủ thể + Động từ",
                "formula": "以 + A + 为 + B (Lấy A làm B) • 对…而言 (Đối với… mà nói) • 由 + Đơn vị + 负责/主办",
                "explanation_vi": "Thay các mẫu khẩu ngữ bằng khung văn viết 书面语 giúp bài viết HSK 5–6 trang trọng, súc tích hơn hẳn.",
                "wrong_example": "Dùng '拿用户当中心' trong văn bản trang trọng",
                "right_example": "这家企业始终以用户需求为核心。",
                "right_pinyin": "Zhè jiā qǐyè shǐzhōng yǐ yònghù xūqiú wéi héxīn.",
                "right_meaning_vi": "Doanh nghiệp này luôn lấy nhu cầu người dùng làm cốt lõi.",
                "examples": [
                    {
                        "hanzi": "对年轻人而言，保持终身学习至关重要。",
                        "pinyin": "Duì niánqīngrén éryán, bǎochí zhōngshēn xuéxí zhìguān zhòngyào.",
                        "meaning_vi": "Đối với người trẻ mà nói, duy trì học tập suốt đời là vô cùng quan trọng.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u9-qd1",
                "pattern_tag": "病句: Thiếu chủ ngữ",
                "question": "Tìm câu BỊ LỖI 病句 (thiếu chủ ngữ):",
                "options": [
                    "由于天气原因，使航班推迟了两个小时。",
                    "由于天气原因，航班推迟了两个小时。",
                    "恶劣的天气使航班推迟了两个小时。",
                    "航班因为天气原因推迟了两个小时。",
                ],
                "correct_answer": "由于天气原因，使航班推迟了两个小时。",
                "explanation_vi": "Dùng đồng thời 由于 và 使 khiến câu mất chủ ngữ.",
            },
            {
                "drill_id": "u9-qd2",
                "pattern_tag": "Văn viết 以…为…",
                "question": "Hoàn thành câu báo chí: '本届博览会___绿色科技___主题。'",
                "options": ["以 / 为", "由 / 为", "把 / 是", "对 / 为"],
                "correct_answer": "以 / 为",
                "explanation_vi": "Khung văn viết chuẩn: 以…为主题 (lấy… làm chủ đề).",
            },
            {
                "drill_id": "u9-qd3",
                "pattern_tag": "病句: Phủ định kép",
                "question": "Câu nào BỊ LỖI thừa phủ định (否定不当)?",
                "options": [
                    "为了避免类似错误不再重犯，我们制定了新流程。",
                    "为了避免类似错误再次发生，我们制定了新流程。",
                    "大家切忌酒后驾车。",
                    "没有人否认环境保护的重要性。",
                ],
                "correct_answer": "为了避免类似错误不再重犯，我们制定了新流程。",
                "explanation_vi": "'避免' (tránh) đã hàm ý phủ định; ghép với '不再' thành ngược nghĩa.",
            },
        ],
    },
    10: {
        "focus_title_vi": "Ngữ pháp HSK 6 Chuyên sâu: Trộn cấu trúc (句式杂糅), Hai mặt–Một mặt & Sắc thái Thành ngữ",
        "stage_label": "Chặng 10 • Phá bẫy Ngữ pháp HSK 6",
        "tip_vi": "Chỉ cần rà đúng 2 dấu hiệu '原因是…造成的' và '能否/是否' là bạn loại bỏ ngay các bẫy khó nhất trong đề HSK 6!",
        "grammar_points": [
            {
                "id": "u10-g1",
                "title": "1. Bẫy Trộn Cấu trúc (句式杂糅)",
                "formula": "CHỈ CHỌN 1: '原因是…' HOẶC '是由…造成的' (CẤM ghép thành '原因是…造成的'!)",
                "explanation_vi": "Tương tự: không viết '本着…为原则' (chọn 本着…的原则 hoặc 以…为原则), không viết '深受…所欢迎'.",
                "wrong_example": "问题产生的原因主要是由缺乏沟通造成的。",
                "right_example": "问题产生的主要原因是缺乏沟通。",
                "right_pinyin": "Wèntí chǎnshēng de zhǔyào yuányīn shì quēfá gōutōng.",
                "right_meaning_vi": "Nguyên nhân chính dẫn đến vấn đề là do thiếu giao tiếp.",
                "examples": [
                    {
                        "hanzi": "这个问题主要是由缺乏沟通造成的。",
                        "pinyin": "Zhège wèntí zhǔyào shì yóu quēfá gōutōng zàochéng de.",
                        "meaning_vi": "Vấn đề này chủ yếu là do thiếu giao tiếp gây ra.",
                    },
                ],
            },
            {
                "id": "u10-g2",
                "title": "2. Bẫy Hai mặt đối Một mặt (两面对一面)",
                "formula": "2 mặt (能否 / 是否 / 好坏 / 高低)  ↔  Phải đi với 2 mặt (能否 / 是否 / 决定着…)",
                "explanation_vi": "Nếu vế đầu có '能否' (có thể hay không) mà vế sau chỉ nói 1 kết quả tốt (是成功的关键), câu mất cân xứng logic.",
                "wrong_example": "能否认真复习，是考取高分的保证。",
                "right_example": "认真复习是考取高分的保证。",
                "right_pinyin": "Rènzhēn fùxí shì kǎoqǔ gāofēn de bǎozhèng.",
                "right_meaning_vi": "Ôn tập nghiêm túc là sự đảm bảo để đạt điểm cao.",
                "examples": [
                    {
                        "hanzi": "能否认真复习，直接关系到考试能否取得高分。",
                        "pinyin": "Néngfǒu rènzhēn fùxí, zhíjiē guānxì dào kǎoshì néngfǒu qǔdé gāofēn.",
                        "meaning_vi": "Có ôn tập nghiêm túc hay không liên quan trực tiếp đến việc có đạt điểm cao hay không.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u10-qd1",
                "pattern_tag": "句式杂糅",
                "question": "Tìm câu ĐÚNG không bị trộn cấu trúc:",
                "options": [
                    "这部电影深受年轻观众的喜爱。",
                    "这部电影深受年轻观众所喜爱。",
                    "这部电影成功的原因是由导演用心拍摄造成的。",
                    "据官方数据显示表明，票房再创新高。",
                ],
                "correct_answer": "这部电影深受年轻观众的喜爱。",
                "explanation_vi": "Khung chuẩn: 深受…的喜爱 (không trộn thêm 所).",
            },
            {
                "drill_id": "u10-qd2",
                "pattern_tag": "两面对一面",
                "question": "Câu nào BỊ LỖI mất cân xứng hai mặt – một mặt?",
                "options": [
                    "产品质量的好坏，是企业赢得市场的关键。",
                    "过硬的产品质量，是企业赢得市场的关键。",
                    "产品质量的好坏，决定了企业能否赢得市场。",
                    "提升产品质量有助于增强品牌竞争力。",
                ],
                "correct_answer": "产品质量的好坏，是企业赢得市场的关键。",
                "explanation_vi": "'好坏' có 2 mặt (tốt/xấu) nhưng '赢得市场' chỉ có 1 mặt tích cực.",
            },
            {
                "drill_id": "u10-qd3",
                "pattern_tag": "Sắc thái Thành ngữ",
                "question": "Thành ngữ nào mang sắc thái KHEN (褒义) dùng để khen sự kiên trì không bỏ cuộc?",
                "options": ["坚持不懈", "半途而废", "画蛇添足", "坐井观天"],
                "correct_answer": "坚持不懈",
                "explanation_vi": "坚持不懈 (kiên trì không mệt mỏi) mang sắc thái tích cực; 3 thành ngữ còn lại đều mang nghĩa chê.",
            },
        ],
    },
    11: {
        "focus_title_vi": "Ngữ pháp Học thuật HSK 7–9: Hư từ Văn ngôn hiện đại (之/其/所/而) & Lập luận Phản biện",
        "stage_label": "Chặng 11 • Ngữ pháp Học thuật HSK 7–9",
        "tip_vi": "Ở trình độ Cao cấp, việc dùng cô đọng 之, 其, 所, 而 và cặp lập luận 诚然…然而… tạo nên văn phong học thuật chuẩn C2.",
        "grammar_points": [
            {
                "id": "u11-g1",
                "title": "1. Ứng dụng Hư từ Văn ngôn rút gọn: 之 / 其 / 所 / 而",
                "formula": "换言之 (Nói cách khác) • 所 + V + 的 + N (những gì đã…) • 固然…，然而… (tuy quả thật… nhưng…)",
                "explanation_vi": "所 + Động từ danh từ hóa hành động rất gọn trong báo cáo/xã luận; 其 quy chiếu về chủ thể đã nêu tránh lặp danh từ.",
                "wrong_example": "Dùng lặp lại danh từ dài 3 lần trong một câu học thuật",
                "right_example": "这项改革固然成效显著，然而其潜在风险亦不容忽视。",
                "right_pinyin": "Zhè xiàng gǎigé gùrán chéngxiào xiǎnzhù, rán'ér qí qiánzài fēngxiǎn yì bùróng hūshì.",
                "right_meaning_vi": "Cuộc cải cách này quả thực đạt hiệu quả rõ rệt, tuy nhiên rủi ro tiềm ẩn của nó cũng không thể xem nhẹ.",
                "examples": [
                    {
                        "hanzi": "换言之，技术创新所带来的机遇远大于挑战。",
                        "pinyin": "Huànyánzhī, jìshù chuàngxīn suǒ dàilái de jīyù yuǎn dàyú tiǎozhàn.",
                        "meaning_vi": "Nói cách khác, cơ hội do đổi mới công nghệ mang lại lớn hơn thách thức rất nhiều.",
                    },
                ],
            },
            {
                "id": "u11-g2",
                "title": "2. Cấu trúc Phân tích Xu hướng & Số liệu chuẩn Học thuật",
                "formula": "呈 + [Xu hướng] + 趋势 • 占比达…% • 同比增长 / 环比下降 • 综上所述",
                "explanation_vi": "Dùng đúng cặp động từ thống kê giúp câu văn phân tích biểu đồ đạt độ chuẩn xác cao nhất.",
                "wrong_example": "数字很上去得快。",
                "right_example": "近五年该领域投资规模呈稳步上升趋势。",
                "right_pinyin": "Jìn wǔ nián gāi lǐngyù tóuzī guīmó chéng wěnbù shàngshēng qūshì.",
                "right_meaning_vi": "5 năm gần đây, quy mô đầu tư lĩnh vực này có xu hướng tăng trưởng ổn định.",
                "examples": [
                    {
                        "hanzi": "综上所述，完善配套机制势在必行。",
                        "pinyin": "Zōngshàng suǒshù, wánshàn pèitào jīzhì shìzàibìxíng.",
                        "meaning_vi": "Tóm lại, việc hoàn thiện cơ chế đồng bộ là xu thế tất yếu.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u11-qd1",
                "pattern_tag": "Hư từ 所",
                "question": "Điền hư từ tạo cụm danh từ học thuật: '报告全面梳理了项目过去三年___取得的成果。'",
                "options": ["所", "被", "把", "将"],
                "correct_answer": "所",
                "explanation_vi": "所 + 取得 + 的成果 = những thành quả đã đạt được.",
            },
            {
                "drill_id": "u11-qd2",
                "pattern_tag": "Lập luận 固然…然而…",
                "question": "Cặp từ nối học thuật nào biểu thị 'nhượng bộ một mặt rồi phản biện chiều sâu'?",
                "options": ["固然…，然而…", "一边…，一边…", "不仅…，而且…", "只要…，就…"],
                "correct_answer": "固然…，然而…",
                "explanation_vi": "固然 thừa nhận mặt hợp lý, 然而 chuyển hướng sang lập luận phản biện.",
            },
            {
                "drill_id": "u11-qd3",
                "pattern_tag": "Mô tả số liệu",
                "question": "Cụm từ '同比增长 15%' có nghĩa chuẩn là:",
                "options": [
                    "Tăng 15% so với cùng kỳ năm ngoái",
                    "Tăng 15% so với tháng liền trước",
                    "Chiếm 15% tổng doanh thu",
                    "Giảm 15% trong quý này",
                ],
                "correct_answer": "Tăng 15% so với cùng kỳ năm ngoái",
                "explanation_vi": "同比 (Year-over-Year) so với cùng kỳ năm trước; 环比 so với kỳ liền trước.",
            },
        ],
    },
    12: {
        "focus_title_vi": "Ngữ pháp Đỉnh cao HSK 7–9 & BCT: Khung Câu Thương mại, Ngoại giao & Chuyển thể Việt–Trung",
        "stage_label": "Chặng 12 • Thương mại BCT & Biên Phiên dịch",
        "tip_vi": "Trong tiếng Trung thương mại và biên dịch chuyên nghiệp, động từ hóa chuỗi danh từ và dùng đúng khung 就…达成共识 quyết định sự chuyên nghiệp.",
        "grammar_points": [
            {
                "id": "u12-g1",
                "title": "1. Khung Câu Thương mại & Đàm phán chuẩn BCT",
                "formula": "就 + [Chủ đề] + 达成共识 / 签署协议  •  鉴于 + [Bối cảnh], 谨此…  •  承蒙贵公司大力支持",
                "explanation_vi": "Giới từ 就 (về vấn đề…) đi với động từ trang trọng 达成, 展开, 交换意见 là cấu trúc xương sống trong email và đàm phán.",
                "wrong_example": "关于合作的事情我们两个都同意了。(Quá khẩu ngữ)",
                "right_example": "双方就深化战略合作达成了重要共识。",
                "right_pinyin": "Shuāngfāng jiù shēnhuà zhànlüè hézuò dáchéng le zhòngyào gòngshí.",
                "right_meaning_vi": "Hai bên đã đạt được nhận thức chung quan trọng về việc làm sâu sắc hợp tác chiến lược.",
                "examples": [
                    {
                        "hanzi": "鉴于原材料价格波动，我方拟对报价方案作出适当调整。",
                        "pinyin": "Jiànyú yuáncáiliào jiàgé bōdòng, wǒfāng nǐ duì bàojià fāng'àn zuòchū shìdàng tiáozhěng.",
                        "meaning_vi": "Xét thấy giá nguyên vật liệu biến động, phía chúng tôi dự kiến điều chỉnh phù hợp phương án báo giá.",
                    },
                ],
            },
            {
                "id": "u12-g2",
                "title": "2. Chuyển thể Động từ hóa khi dịch Việt → Trung",
                "formula": "Danh từ hóa tiếng Việt ('Sự phát triển của A mang lại sự thay đổi…') → Mệnh đề Động từ ngắn tiếng Trung ('A发展迅速，带来了…')",
                "explanation_vi": "Tiếng Trung ưa cấu trúc chủ–vị ngắn nối tiếp theo trình tự nhân quả, tránh gom quá nhiều danh từ trừu tượng thành 1 cụm dài.",
                "wrong_example": "人工智能的快速发展带来了行业的深刻变化的产生。",
                "right_example": "人工智能发展迅速，推动行业深刻变革。",
                "right_pinyin": "Réngōng zhìnéng fāzhǎn xùnsù, tuīdòng hángyè shēnkè biàngé.",
                "right_meaning_vi": "Trí tuệ nhân tạo phát triển nhanh chóng, thúc đẩy ngành nghề chuyển mình sâu sắc.",
                "examples": [
                    {
                        "hanzi": "数字化转型有助于企业降本增效。",
                        "pinyin": "Shùzìhuà zhuǎnxíng yǒuzhùyú qǐyè jiàngběn zēngxiào.",
                        "meaning_vi": "Chuyển đổi số giúp doanh nghiệp giảm chi phí, tăng hiệu suất.",
                    },
                ],
            },
        ],
        "quick_drills": [
            {
                "drill_id": "u12-qd1",
                "pattern_tag": "Khung câu BCT 就…",
                "question": "Điền giới từ trang trọng chuẩn thương mại: '双方___跨境电商合作展开了深入交流。'",
                "options": ["就", "把", "离", "给"],
                "correct_answer": "就",
                "explanation_vi": "就 + [Chủ đề] + 展开深入交流 (triển khai trao đổi sâu rộng về...).",
            },
            {
                "drill_id": "u12-qd2",
                "pattern_tag": "Hán-Việt giả bạn",
                "question": "Dịch chuẩn câu 'Ông ấy là Tiến sĩ kinh tế, không phải bác sĩ':",
                "options": [
                    "他是经济学博士，不是医生。",
                    "他是经济学医生，不是博士。",
                    "他是经济学便宜，不是医生。",
                    "他是经济学方便，不是博士。",
                ],
                "correct_answer": "他是经济学博士，不是医生。",
                "explanation_vi": "博士 = Tiến sĩ (PhD); 医生 = Bác sĩ.",
            },
            {
                "drill_id": "u12-qd3",
                "pattern_tag": "Giới từ 鉴于",
                "question": "Từ mở đầu '鉴于…' trong văn bản hợp đồng/email BCT mang nghĩa gì?",
                "options": [
                    "Xét thấy / Căn cứ vào (bối cảnh/lý do khách quan)",
                    "Mặc dù / Cho dù",
                    "Nếu không thì",
                    "Tóm lại một câu",
                ],
                "correct_answer": "鉴于… = Xét thấy / Căn cứ vào (bối cảnh/lý do khách quan)".replace("鉴于… = ", ""),
                "explanation_vi": "鉴于 (giám vu) = Xét thấy / Căn cứ vào tình hình…",
            },
        ],
    },
}


EN_DEFAULT_GRAMMAR_PACK: dict[str, Any] = {
    "focus_title_vi": "Ngữ pháp Tiếng Anh Trọng tâm Hôm nay: Hiện tại đơn, Quá khứ đơn & Hòa hợp Chủ–Vị",
    "stage_label": "CEFR Grammar Focus",
    "tip_vi": "Nắm chắc chia động từ số ít/số nhiều và mốc thời gian quá khứ để nói và viết chính xác ngay lập tức.",
    "grammar_points": [
        {
            "id": "en-g1",
            "title": "1. Subject-Verb Agreement with Indefinite Pronouns",
            "formula": "Everyone / Someone / Each + Singular Verb (-s / -es / is / has)",
            "explanation_vi": "Các đại từ bất định như Everyone, Everybody, Someone, Each luôn chia động từ ở NGÔI THỨ 3 SỐ ÍT.",
            "wrong_example": "Everyone in my team speak English every day.",
            "right_example": "Everyone in my team speaks English every day.",
            "right_pinyin": "/ˈevriwʌn ɪn maɪ tiːm spiːks ˈɪŋɡlɪʃ ˈevri deɪ/",
            "right_meaning_vi": "Mọi người trong nhóm tôi đều nói tiếng Anh mỗi ngày.",
            "examples": [
                {
                    "hanzi": "Each student has a personalized study roadmap.",
                    "pinyin": "/iːtʃ ˈstjuːdənt hæz ə ˈpɜːsənəlaɪzd ˈstʌdi ˈrəʊdmæp/",
                    "meaning_vi": "Mỗi học viên đều có một lộ trình học cá nhân hóa.",
                }
            ],
        },
        {
            "id": "en-g2",
            "title": "2. Past Simple vs Present Perfect",
            "formula": "Finished past time (yesterday, last week, in 2024) → Past Simple (V2/ed)",
            "explanation_vi": "Khi có mốc thời gian cụ thể đã kết thúc trong quá khứ (yesterday, last week), bắt buộc dùng Quá khứ đơn.",
            "wrong_example": "Yesterday I go to the office and meet my client.",
            "right_example": "Yesterday I went to the office and met my client.",
            "right_pinyin": "/ˈjestədeɪ aɪ went tuː ði ˈɒfɪs ænd met maɪ ˈklaɪənt/",
            "right_meaning_vi": "Hôm qua tôi đã đến văn phòng và gặp khách hàng.",
            "examples": [
                {
                    "hanzi": "I have studied English for three years.",
                    "pinyin": "/aɪ hæv ˈstʌdid ˈɪŋɡlɪʃ fɔː θriː jɪəz/",
                    "meaning_vi": "Tôi đã học tiếng Anh được 3 năm (đến hiện tại).",
                }
            ],
        },
    ],
    "quick_drills": [
        {
            "drill_id": "en-qd1",
            "pattern_tag": "Subject-Verb Agreement",
            "question": "Choose the grammatically correct sentence:",
            "options": [
                "Everyone in the class prepares for the checkpoint test.",
                "Everyone in the class prepare for the checkpoint test.",
                "Everyone in the class are preparing yesterday.",
                "Everyone in the class have prepare for the test.",
            ],
            "correct_answer": "Everyone in the class prepares for the checkpoint test.",
            "explanation_vi": "'Everyone' luôn đi với động từ chia số ít ('prepares').",
        },
        {
            "drill_id": "en-qd2",
            "pattern_tag": "Past Simple",
            "question": "Complete: 'Last Friday, we ___ an important presentation.'",
            "options": ["delivered", "deliver", "have delivered", "delivering"],
            "correct_answer": "delivered",
            "explanation_vi": "'Last Friday' là mốc thời gian quá khứ đã kết thúc → dùng Quá khứ đơn ('delivered').",
        },
    ],
}


def _merge_pack_with_expansion(
    base_pack: dict[str, Any],
    expansion: dict[str, Any] | None,
    extra_points: list[dict[str, Any]] | None = None,
    extra_struct_drills: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    extra_examples_map: dict[str, list[dict[str, Any]]] = (
        expansion.get("extra_examples_by_point", {}) if expansion else {}
    )
    merged_points: list[dict[str, Any]] = []
    for gp in base_pack.get("grammar_points", []):
        base_examples = list(gp.get("examples", []))
        extra_examples = list(extra_examples_map.get(gp["id"], []))
        merged_points.append({**gp, "examples": [*base_examples, *extra_examples]})

    if extra_points:
        for ep in extra_points:
            merged_points.append({**ep, "examples": list(ep.get("examples", []))})

    merged_drills = [
        {
            "audio_text": "",
            **qd,
            "options": shuffle_options(qd.get("options", [])),
        }
        for qd in base_pack.get("quick_drills", [])
    ]
    if expansion:
        merged_drills.extend(
            {
                "audio_text": "",
                **qd,
                "options": shuffle_options(qd.get("options", [])),
            }
            for qd in expansion.get("extra_drills", [])
        )
    if extra_struct_drills:
        merged_drills.extend(
            {
                "audio_text": "",
                **qd,
                "options": shuffle_options(qd.get("options", [])),
            }
            for qd in extra_struct_drills
        )

    return {
        **base_pack,
        "grammar_points": merged_points,
        "listening_examples": list(
            expansion.get("listening_examples", []) if expansion else []
        ),
        "quick_drills": merged_drills,
    }


def get_grammar_focus_for_unit(language_code: str, unit_number: int) -> dict[str, Any]:
    if language_code != "zh":
        return _merge_pack_with_expansion(EN_DEFAULT_GRAMMAR_PACK, EN_EXPANSION)
    clamped = max(1, min(12, unit_number))
    base_pack = ZH_UNIT_GRAMMAR_BANK.get(clamped, ZH_UNIT_GRAMMAR_BANK[2])
    expansion = ZH_UNIT_EXPANSIONS.get(clamped)
    extra_points = ZH_EXTRA_GRAMMAR_POINTS.get(clamped)
    extra_struct_drills = ZH_EXTRA_STRUCTURE_DRILLS.get(clamped)
    return _merge_pack_with_expansion(
        base_pack, expansion, extra_points, extra_struct_drills
    )
