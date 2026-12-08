import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.curriculum import (
    Course,
    Exercise,
    ExerciseQuestion,
    LearningPath,
    Lesson,
    LessonContent,
    ProficiencyLevel,
)

logger = logging.getLogger(__name__)


async def _upsert_course(
    db: AsyncSession,
    level_id,
    slug: str,
    title: str,
    description: str,
    order_index: int,
    estimated_minutes: int,
) -> Course:
    existing = (
        await db.execute(select(Course).where(Course.slug == slug))
    ).scalar_one_or_none()
    if existing:
        return existing
    c = Course(
        level_id=level_id,
        slug=slug,
        title=title,
        description=description,
        order_index=order_index,
        is_gatekeeper_required=True,
        estimated_minutes=estimated_minutes,
    )
    db.add(c)
    await db.flush()
    return c


async def _upsert_lesson(
    db: AsyncSession,
    course_id,
    slug: str,
    title: str,
    summary: str,
    lesson_type: str,
    order_index: int,
    estimated_minutes: int,
    is_gatekeeper: bool,
    xp_reward: int,
    skill_tags: list[str],
    contents: list[dict],
    exercise_title: str,
    exercise_instr: str,
    skill_focus: str,
    questions: list[dict],
) -> bool:
    """
    Create a lesson with all contents/exercise/questions if missing;
    if the lesson already exists with fewer questions, idempotently append missing questions.
    """
    existing = (
        await db.execute(select(Lesson).where(Lesson.slug == slug))
    ).scalar_one_or_none()
    if existing:
        ex = (
            await db.execute(
                select(Exercise)
                .where(Exercise.lesson_id == existing.id)
                .order_by(Exercise.id.asc())
            )
        ).scalars().first()
        if not ex:
            return False
        existing_qs = (
            await db.execute(
                select(ExerciseQuestion).where(ExerciseQuestion.exercise_id == ex.id)
            )
        ).scalars().all()
        existing_orders = {q.order_index for q in existing_qs}
        if len(existing_orders) >= len(questions):
            return False

        per_q_pts = round(100.0 / max(1, len(questions)), 1)
        for eq in existing_qs:
            eq.points = per_q_pts

        added_q = False
        for q_idx, q in enumerate(questions, start=1):
            if q_idx in existing_orders:
                continue
            db.add(
                ExerciseQuestion(
                    exercise_id=ex.id,
                    order_index=q_idx,
                    question_type=q.get("question_type", "multiple_choice"),
                    skill_tag=q["skill_tag"],
                    points=per_q_pts,
                    prompt_json={
                        "question": q["question"],
                        "options": q["options"],
                    },
                    answer_schema_json={
                        "correct_answer": q["correct_answer"],
                        "explanation_vi": q["explanation_vi"],
                        "mistake_type": q.get("mistake_type", "grammar"),
                    },
                )
            )
            added_q = True
        return added_q

    lesson = Lesson(
        course_id=course_id,
        slug=slug,
        title=title,
        summary=summary,
        lesson_type=lesson_type,
        order_index=order_index,
        estimated_minutes=estimated_minutes,
        passing_threshold=80,
        is_gatekeeper=is_gatekeeper,
        xp_reward=xp_reward,
        skill_tags=skill_tags,
    )
    db.add(lesson)
    await db.flush()

    for idx, c_item in enumerate(contents, start=1):
        db.add(
            LessonContent(
                lesson_id=lesson.id,
                order_index=idx,
                title=c_item["title"],
                content_type=c_item["content_type"],
                body_json=c_item["body_json"],
            )
        )

    ex = Exercise(
        lesson_id=lesson.id,
        title=exercise_title,
        instructions_vi=exercise_instr,
        exercise_type="unit_gatekeeper" if is_gatekeeper else "practice",
        skill_focus=skill_focus,
        passing_score=80.0,
    )
    db.add(ex)
    await db.flush()

    per_q_pts = round(100.0 / max(1, len(questions)), 1)
    for q_idx, q in enumerate(questions, start=1):
        db.add(
            ExerciseQuestion(
                exercise_id=ex.id,
                order_index=q_idx,
                question_type=q.get("question_type", "multiple_choice"),
                skill_tag=q["skill_tag"],
                points=per_q_pts,
                prompt_json={
                    "question": q["question"],
                    "options": q["options"],
                },
                answer_schema_json={
                    "correct_answer": q["correct_answer"],
                    "explanation_vi": q["explanation_vi"],
                    "mistake_type": q.get("mistake_type", "grammar"),
                },
            )
        )
    return True


async def ensure_chinese_extended_curriculum(db: AsyncSession) -> int:
    """
    Idempotently populate & enrich full Pinyin -> HSK 1-9 courses & interactive lessons
    across all 6 Chinese ProficiencyLevel stages (22 total lessons, 100+ questions).
    """
    zh_path = (
        await db.execute(
            select(LearningPath).where(LearningPath.language_code == "zh")
        )
    ).scalars().first()
    if not zh_path:
        return 0

    levels = {
        lvl.code: lvl
        for lvl in (
            await db.execute(
                select(ProficiencyLevel).where(
                    ProficiencyLevel.learning_path_id == zh_path.id
                )
            )
        )
        .scalars()
        .all()
    }
    if not levels:
        return 0

    changed = 0

    # ==========================================================================
    # STAGE 0: PINYIN — Add Lesson 0.2 (Vận mẫu khó, ü, -n/-ng & Thanh nhẹ)
    # ==========================================================================
    if "PINYIN" in levels:
        u0 = await _upsert_course(
            db,
            levels["PINYIN"].id,
            "zh-pinyin-unit-1-tones-and-sandhi",
            "Unit 1: Thanh mẫu dễ nhầm (z/c/s vs zh/ch/sh) & Quy tắc Biến điệu (Tone Sandhi)",
            "Xây dựng nền tảng phát âm Bắc Kinh chuẩn xác.",
            1,
            60,
        )
        if await _upsert_lesson(
            db,
            u0.id,
            slug="zh-pinyin-u1-l2-finals-u-umlaut-neutral-tone",
            title="Lesson 0.2: Vận mẫu khó (ü với j/q/x/y), Âm mũi -n/-ng, Thanh nhẹ & Quy tắc đánh dấu thanh",
            summary="Hoàn thiện 100% quy tắc ghép vần Pinyin: khi nào bỏ hai chấm trên ü, phân biệt âm mũi trước -n và mũi sau -ng, cách đọc thanh nhẹ tự nhiên.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=25,
            is_gatekeeper=True,
            xp_reward=80,
            skill_tags=["zh_pinyin_finals_u", "zh_tone_3_sandhi", "zh_yi_bu_sandhi"],
            contents=[
                {
                    "title": "4 Quy tắc Vàng Ghép Vần & Đánh Dấu Thanh Pinyin",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Quy tắc bỏ 2 chấm của ü khi ghép với j, q, x, y",
                                "formula": "j/q/x/y + ü → ju, qu, xu, yu (vẫn đọc là ü tròn môi!) | n/l + ü giữ nguyên: nǚ (女), lǜ (绿)",
                                "explanation_vi": "Tiếng Trung KHÔNG có tổ hợp j/q/x/y + u thường, nên khi viết ju/qu/xu/yu ta phải chu môi đọc là ü.",
                            },
                            {
                                "rule_name": "2. Thứ tự ưu tiên đánh dấu thanh điệu (a → o → e → i/u → ü)",
                                "formula": "ưu tiên: a > o > e > i/u (nếu i và u đi cùng như iu/ui thì đánh lên nguyên âm ĐỨNG SAU: liù, duì)",
                                "explanation_vi": "Ghi nhớ mẹo 'iu, ui đánh chữ sau' giúp bạn gõ và viết Pinyin không bao giờ sai vị trí dấu.",
                            },
                            {
                                "rule_name": "3. Phân biệt Âm mũi trước (-n) vs Âm mũi sau (-ng) & Thanh nhẹ (轻声)",
                                "formula": "心 xīn (đầu lưỡi chạm lợi) ≠ 星 xīng (cuống lưỡi nâng) | 妈妈 māma, 东西 dōngxi (âm thứ 2 ngắn, nhẹ)",
                                "explanation_vi": "Thanh nhẹ làm câu tiếng Trung có nhịp điệu tự nhiên; một số từ đổi nghĩa nếu đọc thanh nhẹ (VD: 东西 dōngxi đồ vật vs dōngxī đông tây).",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Giai đoạn 0: Toàn tập Pinyin & Biến điệu (Pass >= 80%)",
            exercise_instr="Hoàn thành bài kiểm tra ngữ âm Pinyin để tự tin bước vào HSK 3.0 Cấp 1.",
            skill_focus="speaking",
            questions=[
                {
                    "skill_tag": "zh_pinyin_finals_u",
                    "question": "Khi ghép thanh mẫu 'q' với vận mẫu 'ü' để viết chữ '去 (đi)', cách viết và phát âm Pinyin chuẩn là gì?",
                    "options": [
                        "Viết 'qù' (bỏ 2 chấm) nhưng vẫn chu môi phát âm là ü",
                        "Viết 'qǜ' (giữ nguyên 2 chấm trên ü)",
                        "Viết 'qù' và phát âm như âm 'u' trong 'bù'",
                        "Viết 'qü' không cần dấu thanh",
                    ],
                    "correct_answer": "Viết 'qù' (bỏ 2 chấm) nhưng vẫn chu môi phát âm là ü",
                    "explanation_vi": "ü đi sau j, q, x, y bắt buộc lược bỏ 2 chấm thành u khi viết, nhưng khẩu hình vẫn là ü tròn môi.",
                    "mistake_type": "pronunciation",
                },
                {
                    "skill_tag": "zh_pinyin_finals_u",
                    "question": "Từ nào dưới đây BẮT BUỘC phải giữ nguyên dấu hai chấm trên chữ ü khi viết Pinyin?",
                    "options": [
                        "lǚyóu (旅游 — du lịch) và nǚér (女儿 — con gái)",
                        "jùzi (句子 — câu văn) và xuéxí (学习 — học tập)",
                        "yǔyán (语言 — ngôn ngữ) và qùnián (去年 — năm ngoái)",
                        "xūyào (需要 — cần) và jǔxíng (举行 — tổ chức)",
                    ],
                    "correct_answer": "lǚyóu (旅游 — du lịch) và nǚér (女儿 — con gái)",
                    "explanation_vi": "Với thanh mẫu l và n có cả âm u thường (lù 路, nǔ 努) lẫn âm ü (lǚ 旅, nǚ 女), nên bắt buộc giữ 2 chấm để phân biệt.",
                    "mistake_type": "pronunciation",
                },
                {
                    "skill_tag": "zh_pinyin_finals_u",
                    "question": "Theo quy tắc đánh dấu thanh Pinyin, cách ghi dấu nào ĐÚNG cho hai từ 'đúng (对)' và 'số sáu (六)'?",
                    "options": ["duì và liù", "dùi và líu", "duì và líu", "dùi và liù"],
                    "correct_answer": "duì và liù",
                    "explanation_vi": "Với cặp 'ui' và 'iu', dấu thanh luôn đặt trên nguyên âm đứng sau (duì, liù).",
                    "mistake_type": "pronunciation",
                },
                {
                    "skill_tag": "zh_yi_bu_sandhi",
                    "question": "Trong câu '我买了一张机票 (Tôi đã mua một tấm vé máy bay)', chữ '一' đứng trước '张 (zhāng - thanh 1)' biến điệu thành gì?",
                    "options": [
                        "yì (Thanh 4): yì zhāng",
                        "yí (Thanh 2): yí zhāng",
                        "yī (Giữ nguyên Thanh 1): yī zhāng",
                        "yǐ (Thanh 3): yǐ zhāng",
                    ],
                    "correct_answer": "yì (Thanh 4): yì zhāng",
                    "explanation_vi": "'一' đứng trước thanh 1, 2, 3 đều đọc biến điệu thành thanh 4 (yì zhāng).",
                    "mistake_type": "tone",
                },
                {
                    "skill_tag": "zh_tone_3_sandhi",
                    "question": "Cách phân biệt thanh điệu của cặp từ đồng tự '东西' khi mang nghĩa 'đồ vật' so với 'hướng Đông và hướng Tây' là gì?",
                    "options": [
                        "Đồ vật: dōngxi (thanh nhẹ) • Hướng Đông–Tây: dōngxī (thanh 1 + thanh 1)",
                        "Cả hai nghĩa đều đọc giống hệt nhau là dōngxī",
                        "Đồ vật: dōngxī • Hướng Đông–Tây: dōngxi",
                        "Đồ vật: dóngxì • Hướng Đông–Tây: dǒngxǐ",
                    ],
                    "correct_answer": "Đồ vật: dōngxi (thanh nhẹ) • Hướng Đông–Tây: dōngxī (thanh 1 + thanh 1)",
                    "explanation_vi": "Âm tiết thứ hai đọc thanh nhẹ (dōngxi) mang nghĩa 'đồ vật', còn giữ nguyên thanh 1 (dōngxī) chỉ phương hướng Đông Tây.",
                    "mistake_type": "tone",
                },
            ],
        ):
            changed += 1

    # ==========================================================================
    # STAGE 1: HSK3-L1 (HSK 2.0 Cấp 1–2) — Enrich L1.2 & L1.3 + Add Unit 2 (L1.4 & L1.5)
    # ==========================================================================
    if "HSK3-L1" in levels:
        u1 = await _upsert_course(
            db,
            levels["HSK3-L1"].id,
            "zh-hsk3-band1-unit-1-greetings-svo-hanzi",
            "Unit 1 (HSK 3.0 Cấp 1): Chữ Hán Cốt lõi, Trật tự câu SVO, Lượng từ & Thứ tự nét",
            "Nền tảng 500 từ HSK 3.0 Cấp 1 (bao trọn HSK 2.0 Cấp 1–2).",
            1,
            90,
        )
        if await _upsert_lesson(
            db,
            u1.id,
            slug="zh-hsk3-b1-u1-l2-er-liang-adjectives-questions",
            title="Lesson 1.2: Phân biệt 二/两, Vị ngữ tính từ (Bỏ 是) & Câu hỏi cơ bản",
            summary="Khắc phục lỗi dịch từ tiếng Việt ('我是很高兴'), dùng chuẩn 二/两 trước lượng từ và đặt câu hỏi chính phản (V不V), 吗, 呢, 几 vs 多少.",
            lesson_type="grammar",
            order_index=2,
            estimated_minutes=20,
            is_gatekeeper=False,
            xp_reward=70,
            skill_tags=["zh_er_vs_liang", "zh_shi_adjective_error", "zh_measure_words"],
            contents=[
                {
                    "title": "Quy tắc Ngữ pháp Cốt lõi HSK 1–2 (Tránh lỗi người Việt hay mắc)",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Vị ngữ Tính từ: Chủ ngữ + 很 / 非常 + Tính từ (KHÔNG dùng 是)",
                                "formula": "S + 很 / 非常 / 太 + Adj  (VD: 我很高兴 • 今天天气很凉快)",
                                "explanation_vi": "Người Việt/Anh hay nói nhầm '我是很高兴' (I am very happy). Trong tiếng Trung, tính từ tự làm vị ngữ với phó từ 很 đệm phía trước.",
                            },
                            {
                                "rule_name": "2. Phân biệt 二 (èr) và 两 (liǎng)",
                                "formula": "两 + Lượng từ (两个, 两本, 两点, 两年)  ≠  二 (đếm số, số thứ tự 第二, ngày tháng 二月)",
                                "explanation_vi": "Cứ đứng ngay trước lượng từ là dùng 两 (liǎng); không nói '二个' hay '二本书'.",
                            },
                            {
                                "rule_name": "3. Câu hỏi Chính phản (V不V / Adj不Adj) & 几 vs 多少",
                                "formula": "你去不去？ (KHÔNG thêm 吗 ở cuối!) | 几 + Lượng từ (số < 10: 几个人) ≠ 多少 (mọi số lượng: 多少钱)",
                                "explanation_vi": "Trong một câu hỏi chỉ dùng 1 dấu hiệu nghi vấn: đã dùng '去不去' hoặc '什么/多少' thì tuyệt đối không thêm '吗'.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Luyện tập: Phân biệt 二/两, Vị ngữ tính từ & Câu hỏi (Pass >= 80%)",
            exercise_instr="Chọn câu tiếng Trung chuẩn bản xứ HSK 1–2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_shi_adjective_error",
                    "question": "Câu nào đúng ngữ pháp cho nghĩa 'Hôm nay tôi rất bận'?",
                    "options": ["今天我很忙。", "今天我是很忙。", "今天我忙很。", "我是今天很忙。"],
                    "correct_answer": "今天我很忙。",
                    "explanation_vi": "Không dùng '是' trước tính từ '很忙'.",
                },
                {
                    "skill_tag": "zh_er_vs_liang",
                    "question": "Điền từ đúng cho cụm 'hai quyển từ điển và lúc 2 giờ': ___本词典，___点。",
                    "options": ["两 / 两", "二 / 二", "二 / 两", "两 / 二"],
                    "correct_answer": "两 / 两",
                    "explanation_vi": "Cả lượng từ 本 và giờ 点 đều dùng 两 (两本, 两点).",
                },
                {
                    "skill_tag": "zh_er_vs_liang",
                    "question": "Cụm nào sau đây dùng ĐÚNG chữ '二 (èr)'?",
                    "options": [
                        "二月十二号、第二名 (Ngày 12 tháng 2, hạng nhì)",
                        "二个人、二杯咖啡",
                        "二点半、二张票",
                        "二本书、二年时间",
                    ],
                    "correct_answer": "二月十二号、第二名 (Ngày 12 tháng 2, hạng nhì)",
                    "explanation_vi": "Ngày tháng, số thứ tự (第二) và số có hàng chục (十二) luôn dùng 二.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Câu hỏi chính phản nào viết ĐÚNG ngữ pháp cho ý 'Bạn có muốn uống cà phê không?'",
                    "options": [
                        "你想不想喝咖啡？",
                        "你想不想喝咖啡吗？",
                        "你喝咖啡想不想吗？",
                        "你是不是喝咖啡吗？",
                    ],
                    "correct_answer": "你想不想喝咖啡？",
                    "explanation_vi": "Câu hỏi chính phản '想不想' không bao giờ đi cùng trợ từ nghi vấn '吗' ở cuối câu.",
                },
                {
                    "skill_tag": "zh_measure_words",
                    "question": "Hỏi 'Nhà bạn có mấy người?' và 'Cốc trà sữa này bao nhiêu tiền?' bằng cặp từ để hỏi nào chuẩn nhất?",
                    "options": [
                        "你家有几口人？ / 这杯奶茶多少钱？",
                        "你家有多少口人？ / 这杯奶茶几钱？",
                        "你家有几个人吗？ / 这杯奶茶多少钱吗？",
                        "你家有几人？ / 这杯奶茶多钱？",
                    ],
                    "correct_answer": "你家有几口人？ / 这杯奶茶多少钱？",
                    "explanation_vi": "Hỏi thành viên gia đình (số nhỏ) dùng 几口人; hỏi giá tiền luôn dùng 多少钱.",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u1.id,
            slug="zh-hsk3-b1-u1-l3-tense-particles-le-guo-zhengzai",
            title="Lesson 1.3: Trợ từ Thời thái (正在 / 了 / 过) & Phủ định 没 không đi cùng 了",
            summary="Nắm chắc cách diễn đạt hành động đang diễn ra (正在), đã hoàn thành (了), từng trải nghiệm (过) và quy tắc phủ định quá khứ với 没.",
            lesson_type="grammar",
            order_index=3,
            estimated_minutes=25,
            is_gatekeeper=True,
            xp_reward=90,
            skill_tags=["zh_mei_le_conflict", "zh_word_order_svo"],
            contents=[
                {
                    "title": "Hệ thống Trợ từ Thời thái (Aspect Particles) HSK 1–2",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "正在 + V (Đang làm) | V + 了 (Đã hoàn thành) | V + 过 (Đã từng)",
                                "formula": "我正在学中文呢 • 我买了两本书 • 我去过上海",
                                "explanation_vi": "Tiếng Trung không chia động từ theo thì mà dùng trợ từ đặt trước/sau động từ để biểu thị trạng thái hành động.",
                            },
                            {
                                "rule_name": "Quy tắc CẤM trong phủ định quá khứ: 没(有) + V (KHÔNG có 了)",
                                "formula": "我没去 (Đúng)  ≠  我没去了 (Sai!)  |  我没去过北京 (Giữ 过)",
                                "explanation_vi": "Khi phủ định hành động chưa xảy ra bằng 没/没有, phải bỏ 了 đi; nhưng với 过 (trải nghiệm) thì vẫn giữ 过.",
                            },
                            {
                                "rule_name": "Phân biệt Trợ từ 动态 'V + 了' vs Trợ từ ngữ khí cuối câu '…了' (Thay đổi trạng thái)",
                                "formula": "下雨了 (Trời đổ mưa rồi — chuyển trạng thái) • 他今年三十岁了 • 我不喝咖啡了 (không uống nữa)",
                                "explanation_vi": "Khi cuối câu có 了 đi với phủ định '不…了' nghĩa là 'không … nữa' (khác hẳn với 没 + V!).",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Unit 1 HSK 1–2: Trợ từ 正在 / 了 / 过 (Pass >= 80%)",
            exercise_instr="Hoàn thành 5 câu kiểm tra trợ từ thời thái để mở khóa Unit 2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_mei_le_conflict",
                    "question": "Câu phủ định nào đúng cho ý 'Hôm qua tôi chưa ăn cơm tối'?",
                    "options": ["昨天我没吃晚饭。", "昨天我没吃了晚饭。", "昨天我不吃晚饭了。", "昨天我没有晚饭吃了。"],
                    "correct_answer": "昨天我没吃晚饭。",
                    "explanation_vi": "Phủ định quá khứ dùng 没 + Động từ và tuyệt đối không dùng 了.",
                },
                {
                    "skill_tag": "zh_mei_le_conflict",
                    "question": "Chọn câu diễn đạt đúng ý 'Tôi chưa từng đến Bắc Kinh':",
                    "options": ["我没去过北京。", "我不去过北京。", "我没去了北京。", "我没北京去过。"],
                    "correct_answer": "我没去过北京。",
                    "explanation_vi": "Phủ định trải nghiệm dùng 没 + V + 过.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Chọn câu diễn đạt tự nhiên nhất cho ý 'Đừng làm ồn, em gái đang làm bài tập đấy':",
                    "options": [
                        "别吵，妹妹正在做作业呢。",
                        "别吵，妹妹做正在作业了。",
                        "别吵，妹妹做过作业呢。",
                        "别吵，妹妹没做正在作业。",
                    ],
                    "correct_answer": "别吵，妹妹正在做作业呢。",
                    "explanation_vi": "Cấu trúc đang diễn ra: 正在 + V + O + 呢.",
                },
                {
                    "skill_tag": "zh_mei_le_conflict",
                    "question": "Câu '我已经买了三张火车票。' khác câu '我买三张火车票了。' như thế nào khi đặt 了?",
                    "options": [
                        "Khi tân ngữ có số lượng cụ thể (三张火车票), 了 ưu tiên đặt ngay sau động từ (买了三张…)",
                        "Không bao giờ được đặt 了 sau động từ 买",
                        "Đã có 已经 thì tuyệt đối không được dùng 了",
                        "Cả hai câu đều sai vì thiếu 是",
                    ],
                    "correct_answer": "Khi tân ngữ có số lượng cụ thể (三张火车票), 了 ưu tiên đặt ngay sau động từ (买了三张…)",
                    "explanation_vi": "Tân ngữ có định ngữ số lượng (三张火车票) yêu cầu trợ từ động thái 了 đứng ngay sau động từ: 买了三张火车票.",
                },
                {
                    "skill_tag": "zh_mei_le_conflict",
                    "question": "Câu '天气太冷了，我不去游泳了。' mang ý nghĩa gì?",
                    "options": [
                        "Trời lạnh quá rồi, tôi không đi bơi nữa (thay đổi quyết định)",
                        "Hôm qua trời lạnh nên tôi đã không đi bơi",
                        "Tôi chưa từng đi bơi khi trời lạnh",
                        "Câu này sai ngữ pháp vì 不 không đi với 了",
                    ],
                    "correct_answer": "Trời lạnh quá rồi, tôi không đi bơi nữa (thay đổi quyết định)",
                    "explanation_vi": "Cấu trúc '不 + V + 了' hoàn toàn đúng ngữ pháp và mang nghĩa 'không làm gì nữa' (biểu thị sự thay đổi ý định).",
                },
            ],
        ):
            changed += 1

        # NEW UNIT 2 for HSK3-L1
        u1_2 = await _upsert_course(
            db,
            levels["HSK3-L1"].id,
            "zh-hsk3-band1-unit-2-daily-life-location-modals",
            "Unit 2 (HSK 3.0 Cấp 1): Thời gian, Mua sắm, Phương vị từ & Động từ năng nguyện (会/能/可以)",
            "Mở rộng toàn diện ngữ cảnh đời sống HSK 1–2: hỏi giờ, ngày tháng, mua sắm mặc cả, mô tả vị trí không gian và xin phép lịch sự.",
            2,
            70,
        )
        if await _upsert_lesson(
            db,
            u1_2.id,
            slug="zh-hsk3-b1-u2-l1-time-dates-shopping",
            title="Lesson 1.4: Thời gian, Ngày tháng (年/月/日/星期), Tiền tệ & Giao tiếp Mua sắm",
            summary="Nắm vững quy tắc sắp xếp thời gian từ LỚN ĐẾN NHỎ trong tiếng Trung, cách đọc giờ (点/分/刻/差) và mẫu câu mua sắm HSK 1–2.",
            lesson_type="vocabulary",
            order_index=1,
            estimated_minutes=20,
            is_gatekeeper=False,
            xp_reward=80,
            skill_tags=["zh_word_order_svo", "zh_er_vs_liang", "zh_measure_words"],
            contents=[
                {
                    "title": "Quy tắc Thời gian (Từ Lớn đến Nhỏ) & Giao tiếp Mua sắm HSK 1–2",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Thứ tự thời gian chuẩn: Năm → Tháng → Ngày → Thứ → Buổi → Giờ → Phút",
                                "formula": "2026年5月18号星期一下午三点一刻 (15:15 Thứ Hai ngày 18/5/2026)",
                                "explanation_vi": "Ngược hoàn toàn với tiếng Việt! Tiếng Trung luôn đặt đơn vị thời gian LỚN nhất lên trước.",
                            },
                            {
                                "rule_name": "2. Cách nói giờ kém (差) & 15 phút (一刻) & Rưỡi (半)",
                                "formula": "差十分八点 (8 giờ kém 10 = 7:50) • 两点一刻 (2:15) • 九点半 (9:30)",
                                "explanation_vi": "Trong đề nghe HSK 1–2, '差一刻十点' (10 giờ kém 15 = 9:45) là bẫy cực kỳ phổ biến!",
                            },
                            {
                                "rule_name": "3. Đơn vị tiền tệ khẩu ngữ vs văn viết & Mặc cả",
                                "formula": "Khẩu ngữ: 块 (tệ) / 毛 (hào) / 分 (xu) ↔ Văn viết: 元 / 角 / 分 | 太贵了，便宜一点儿吧！",
                                "explanation_vi": "Ví dụ: 15.5 RMB đọc khẩu ngữ là '十五块五 (毛)'.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Thời gian, Ngày tháng & Mua sắm HSK 1–2",
            exercise_instr="Chọn cách diễn đạt thời gian và mua sắm chuẩn tiếng Trung.",
            skill_focus="vocabulary",
            questions=[
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Cách sắp xếp cụm '8 giờ tối thứ Sáu tuần này' đúng quy tắc từ lớn đến nhỏ là gì?",
                    "options": [
                        "这个星期五晚上八点",
                        "八点晚上星期五这个",
                        "晚上八点这个星期五",
                        "星期五这个八点晚上",
                    ],
                    "correct_answer": "这个星期五晚上八点",
                    "explanation_vi": "Tuần này (这个星期五) → buổi tối (晚上) → 8 giờ (八点).",
                },
                {
                    "skill_tag": "zh_listening_detail_comprehension",
                    "question": "Cụm '差一刻九点 (chà yí kè jiǔ diǎn)' chỉ mấy giờ?",
                    "options": ["8 giờ 45 phút", "9 giờ 15 phút", "8 giờ 15 phút", "9 giờ 45 phút"],
                    "correct_answer": "8 giờ 45 phút",
                    "explanation_vi": "一刻 = 15 phút; 差一刻九点 = 9 giờ kém 15 = 8:45.",
                },
                {
                    "skill_tag": "zh_er_vs_liang",
                    "question": "Cách nói 'Hôm nay là Chủ nhật ngày 2 tháng 10' đúng chuẩn là:",
                    "options": [
                        "今天是十月二号星期天。",
                        "今天是二号十月星期七。",
                        "今天是十月两号星期日。",
                        "今天是星期七十月二号。",
                    ],
                    "correct_answer": "今天是十月二号星期天。",
                    "explanation_vi": "Chủ nhật là 星期天 / 星期日 (KHÔNG có '星期七'), và ngày 2 dùng 二号.",
                },
                {
                    "skill_tag": "zh_measure_words",
                    "question": "Trong siêu thị, giá táo ghi '一斤八块五 (8.5 tệ/cân TQ)'. Nếu mua 2 cân táo phải trả bao nhiêu?",
                    "options": ["十七块 (17 tệ)", "十六块五 (16.5 tệ)", "十八块 (18 tệ)", "九块五 (9.5 tệ)"],
                    "correct_answer": "十七块 (17 tệ)",
                    "explanation_vi": "8.5 × 2 = 17 tệ (十七块). Lưu ý 1 斤 (cân Trung Quốc) = 500 gram.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Khi muốn mặc cả lịch sự tại chợ ở Trung Quốc, câu nào tự nhiên nhất?",
                    "options": [
                        "这件衣服太贵了，能便宜一点儿吗？",
                        "这件衣服是很贵，便宜我！",
                        "这件衣服贵太了，一点儿便宜吗？",
                        "我不要贵衣服，给便宜！",
                    ],
                    "correct_answer": "这件衣服太贵了，能便宜一点儿吗？",
                    "explanation_vi": "'太 + Adj + 了' (quá...) + '能便宜一点儿吗？' (có thể bớt chút không?) là mẫu câu chuẩn mực.",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u1_2.id,
            slug="zh-hsk3-b1-u2-l2-location-existence-modals",
            title="Lesson 1.5: Câu Tồn tại (有 / 在 / 是), Phương vị từ & Động từ Năng nguyện (会 / 能 / 可以)",
            summary="Phân biệt rạch ròi vị trí dùng 在 vs tồn tại dùng 有, sử dụng phương vị từ (上面/里面/旁边/对面) và chọn đúng 会/能/可以 trong từng ngữ cảnh.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=25,
            is_gatekeeper=True,
            xp_reward=100,
            skill_tags=["zh_word_order_svo", "zh_measure_words"],
            contents=[
                {
                    "title": "Mô tả Không gian (在 vs 有) & Bộ ba Động từ Năng nguyện 会 / 能 / 可以",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Khác biệt cốt lõi giữa 在 (định vị vật đã biết) và 有 (tồn tại vật chưa biết)",
                                "formula": "Vật + 在 + Nơi chốn (手机在桌子上)  ≠  Nơi chốn + 有 + Vật (桌子上有一部手机)",
                                "explanation_vi": "Không nói '有一部手机在桌子上' trong câu tồn tại thuần túy; hãy đưa địa điểm lên đầu câu trước 有!",
                            },
                            {
                                "rule_name": "2. Phân biệt 会 (kỹ năng qua học tập), 能 (khả năng khách quan) & 可以 (xin phép)",
                                "formula": "我会说汉语 (kỹ năng học được) • 我今天不能去 (điều kiện không cho phép) • 这里可以拍照吗？ (xin phép)",
                                "explanation_vi": "Phủ định câu xin phép '这里可以吸烟吗？' dùng '不能' hoặc '不可以' (KHÔNG trả lời '不会').",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper HSK 3.0 Cấp 1: Không gian & Động từ Năng nguyện (Pass >= 80%)",
            exercise_instr="Hoàn thành bài kiểm tra cuối chặng HSK 3.0 Cấp 1.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Câu nào diễn đạt chuẩn xác nhất ý 'Bên cạnh ngân hàng có một quán cà phê'?",
                    "options": [
                        "银行旁边有一家咖啡馆。",
                        "一家咖啡馆有在银行旁边。",
                        "旁边银行有一家咖啡馆。",
                        "银行旁边在一家咖啡馆。",
                    ],
                    "correct_answer": "银行旁边有一家咖啡馆。",
                    "explanation_vi": "Phương vị từ đứng SAU danh từ (银行旁边) + 有 + Đối tượng tồn tại (一家咖啡馆).",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Muốn nói 'Chìa khóa của tôi đang ở trong ba lô', chọn câu chuẩn:",
                    "options": [
                        "我的钥匙在书包里面。",
                        "在书包里面有我的钥匙。",
                        "我的钥匙有在里面书包。",
                        "书包里面在我的钥匙。",
                    ],
                    "correct_answer": "我的钥匙在书包里面。",
                    "explanation_vi": "Định vị vật cụ thể đã biết ('我的钥匙') dùng cấu trúc: Vật + 在 + Nơi chốn + Phương vị từ.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Chọn động từ năng nguyện đúng cho nghĩa 'Cô ấy biết nấu món Trung Quốc (nhờ đã học kỹ năng)': 她___做中国菜。",
                    "options": ["会 (huì)", "可以 (kěyǐ)", "在 (zài)", "是 (shì)"],
                    "correct_answer": "会 (huì)",
                    "explanation_vi": "Kỹ năng có được thông qua học tập, rèn luyện (nấu ăn, lái xe, nói ngoại ngữ) dùng 会.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Câu hỏi: '请问，这里可以停车吗？' (Xin hỏi ở đây có được đỗ xe không?) — Câu trả lời từ chối chuẩn xác là:",
                    "options": [
                        "对不起，这里不能停车。",
                        "对不起，这里不会停车。",
                        "对不起，这里没停车。",
                        "对不起，这里不是停车。",
                    ],
                    "correct_answer": "对不起，这里不能停车。",
                    "explanation_vi": "Cấm đoán hoặc không cho phép trong quy định dùng 不能 / 不可以, tuyệt đối không dùng 不会.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Điền động từ đúng cho câu 'Hôm nay tôi bị cảm rồi, không thể đi chạy bộ cùng bạn được': 今天我感冒了，___跟你去跑步了。",
                    "options": ["不能", "不会", "没会", "不是"],
                    "correct_answer": "不能",
                    "explanation_vi": "Điều kiện khách quan (bị ốm) cản trở khả năng thực hiện hành động → 不能.",
                },
            ],
        ):
            changed += 1

    # ==========================================================================
    # STAGE 2: HSK3-L2 (HSK 2.0 Cấp 2–3) — Enrich L2.1, L2.2 + Add Unit 2 (L2.3 & L2.4)
    # ==========================================================================
    if "HSK3-L2" in levels:
        u2 = await _upsert_course(
            db,
            levels["HSK3-L2"].id,
            "zh-hsk3-band2-unit-1-ba-bei-bi-de",
            "Unit 1 (HSK 3.0 Cấp 2 ↔ HSK 2.0 Cấp 3): Câu chữ 比, Bổ ngữ 得, Câu chữ 把/被 & 才/就",
            "Làm chủ 6 cấu trúc ngữ pháp xương sống quyết định điểm đọc–viết–nói HSK 3 & HSKK Sơ cấp.",
            1,
            80,
        )
        if await _upsert_lesson(
            db,
            u2.id,
            slug="zh-hsk3-b2-u1-l1-bi-comparison-and-de-complement",
            title="Lesson 2.1: Câu so sánh chữ 比 (比…得多) & Bổ ngữ trình độ 得",
            summary="Thành thạo câu so sánh tự nhiên (比, 没有…这么, 跟…一样) và cách khen/đánh giá mức độ hành động ('说得很流利') không mắc lỗi kẹp tân ngữ.",
            lesson_type="grammar",
            order_index=1,
            estimated_minutes=25,
            is_gatekeeper=False,
            xp_reward=90,
            skill_tags=["zh_bi_comparison", "zh_de_particles"],
            contents=[
                {
                    "title": "Công thức Vàng Câu So Sánh 比 & Bổ Ngữ Trình Độ 得",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Câu so sánh chữ 比 (TUYỆT ĐỐI không dùng 很/非常 trước tính từ)",
                                "formula": "A + 比 + B + Adj + 得多 / 多了 / 一点儿 / Số lượng cụ thể (VD: 我比他大两岁)",
                                "explanation_vi": "Nếu muốn nói hơn rất nhiều, đặt 得多/多了 ở sau tính từ; không bao giờ nói '比开车很快'.",
                            },
                            {
                                "rule_name": "2. So sánh ngang bằng (跟…一样) & So sánh không bằng (A 没有 B + Adj)",
                                "formula": "姐姐跟妹妹一样高 • 今天没有昨天那么冷 (Hôm nay không lạnh bằng hôm qua)",
                                "explanation_vi": "Phủ định của A比B cao hơn là 'A没有B (那么) Adj' — không dùng '不比' trừ khi phản bác ý kiến người khác.",
                            },
                            {
                                "rule_name": "3. Bổ ngữ trình độ 得 khi động từ có tân ngữ",
                                "formula": "S + O + V + 得 + 很 + Adj  HOẶC  S + V + O + V + 得 + 很 + Adj",
                                "explanation_vi": "Ví dụ: '你汉语说得很流利' hoặc '你说汉语说得很流利' (không nói '你说得很流利汉语').",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Câu chữ 比 & Bổ ngữ 得 (5 câu chuẩn HSK 3)",
            exercise_instr="Chọn đáp án chuẩn ngữ pháp HSK 3.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_bi_comparison",
                    "question": "Câu so sánh nào chuẩn ngữ pháp: 'Hôm nay lạnh hơn hôm qua nhiều'?",
                    "options": ["今天比昨天冷得多。", "今天比昨天很冷。", "今天比昨天非常冷。", "今天冷比昨天得多。"],
                    "correct_answer": "今天比昨天冷得多。",
                    "explanation_vi": "Sau 比 không dùng 很/非常; dùng 得多 sau tính từ 冷.",
                },
                {
                    "skill_tag": "zh_de_particles",
                    "question": "Chọn câu chuẩn cho ý 'Anh ấy viết chữ Hán rất đẹp':",
                    "options": ["他汉字写得很漂亮。", "他写得很漂亮汉字。", "他汉字写的很漂亮。", "他写汉字很漂亮。"],
                    "correct_answer": "他汉字写得很漂亮。",
                    "explanation_vi": "Đưa tân ngữ 汉字 lên trước động từ 写 và dùng trợ từ 得.",
                },
                {
                    "skill_tag": "zh_bi_comparison",
                    "question": "Muốn nói 'Cửa hàng này bán rẻ hơn cửa hàng kia 20 tệ', câu nào đúng trật tự?",
                    "options": [
                        "这家店比那家店便宜二十块。",
                        "这家店比那家店二十块便宜。",
                        "这家店便宜二十块比那家店。",
                        "这家店比那家店很便宜二十块。",
                    ],
                    "correct_answer": "这家店比那家店便宜二十块。",
                    "explanation_vi": "Con số chênh lệch cụ thể (二十块) luôn đặt SAU tính từ (便宜二十块).",
                },
                {
                    "skill_tag": "zh_bi_comparison",
                    "question": "Câu 'Tiếng Trung của tôi chưa lưu loát bằng cô ấy' diễn đạt bằng cấu trúc 没有 chuẩn là:",
                    "options": [
                        "我的中文没有她说得那么流利。",
                        "我的中文没有比她更流利。",
                        "我中文没她流利很。",
                        "她没有我的中文流利。",
                    ],
                    "correct_answer": "我的中文没有她说得那么流利。",
                    "explanation_vi": "Cấu trúc 'A 没有 B (那么) + Adj' diễn tả A không bằng B (không dùng kèm 比).",
                },
                {
                    "skill_tag": "zh_de_particles",
                    "question": "Phủ định của câu '他起得很早' (Anh ấy dậy rất sớm) là gì?",
                    "options": ["他起得不早。", "他不起得很早。", "他没起得很早。", "他起不得早。"],
                    "correct_answer": "他起得不早。",
                    "explanation_vi": "Phủ định bổ ngữ trình độ 得 đặt '不' ngay SAU 得 (起得不早), không đặt trước động từ.",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u2.id,
            slug="zh-hsk3-b2-u1-l2-ba-bei-cai-jiu-you-zai",
            title="Lesson 2.2: Câu chữ 把, Câu bị động 被 & Phân biệt 才/就, 又/再",
            summary="Nắm trọn bộ tứ ngữ pháp hay ra thi nhất ở HSK 3–4 và HSK 3.0 Cấp 2.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=30,
            is_gatekeeper=True,
            xp_reward=120,
            skill_tags=["zh_ba_sentence_structure", "zh_bei_passive_structure", "zh_you_vs_zai"],
            contents=[
                {
                    "title": "Hệ thống Câu chữ 把 / 被 và Phó từ 才/就, 又/再",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Câu chữ 把 (Xử trí) & 被 (Bị động)",
                                "formula": "S + (没/不/想) + 把/被 + O + V + Bổ ngữ/了",
                                "explanation_vi": "Phó từ phủ định và động từ năng nguyện LUÔN đặt TRƯỚC 把 và 被. Sau động từ chính phải có thành phần bổ sung (在/到/完/了).",
                            },
                            {
                                "rule_name": "2. Phân biệt 又 (đã lặp lại) vs 再 (sẽ lặp lại) & 才 (muộn/điều kiện cần) vs 就 (sớm/dễ)",
                                "formula": "昨天又下雨了 (đã xảy ra)  ≠  请再说一遍 (tương lai)  |  九点才到 (muộn) ≠ 七点就到 (sớm)",
                                "explanation_vi": "Đây là 2 cặp phó từ xuất hiện liên tục trong đề HSK 3–4 và HSK 3.0.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Unit 1 HSK 3.0 Cấp 2 (5 câu)",
            exercise_instr="Đạt >= 80% để hoàn thành Unit 1 chặng HSK 3.0 Cấp 2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_ba_sentence_structure",
                    "question": "Câu nào đặt đúng vị trí phủ định trong câu chữ 把?",
                    "options": ["我还没把作业写完。", "我把作业还没写完。", "我还没写完把作业。", "我把还没作业写完。"],
                    "correct_answer": "我还没把作业写完。",
                    "explanation_vi": "Phó từ phủ định 还没 đứng trước 把.",
                },
                {
                    "skill_tag": "zh_you_vs_zai",
                    "question": "Chọn phó từ đúng: 'Bài hát này hay quá, ngày mai tôi muốn nghe thêm một lần nữa' -> 明天我想___听一遍。",
                    "options": ["再 (zài)", "又 (yòu)", "才 (cái)", "刚 (gāng)"],
                    "correct_answer": "再 (zài)",
                    "explanation_vi": "Lặp lại trong tương lai ('明天') bắt buộc dùng 再.",
                },
                {
                    "skill_tag": "zh_bei_passive_structure",
                    "question": "Câu bị động chữ 被 nào đúng ngữ pháp cho ý 'Chiếc bánh gato trên bàn bị mèo ăn mất rồi'?",
                    "options": [
                        "桌子上的蛋糕被小猫吃掉了。",
                        "桌子上的蛋糕被吃掉小猫了。",
                        "小猫被桌子上的蛋糕吃掉了。",
                        "桌子上的蛋糕把小猫吃掉了。",
                    ],
                    "correct_answer": "桌子上的蛋糕被小猫吃掉了。",
                    "explanation_vi": "Chủ thể bị tác động (蛋糕) + 被 + Tác nhân (小猫) + Động từ + Bổ ngữ (吃掉了).",
                },
                {
                    "skill_tag": "zh_you_vs_zai",
                    "question": "Chọn 才 / 就 phù hợp: '8 giờ vào học mà 7 giờ 20 anh ấy đã tới lớp rồi; còn tôi 8 giờ 15 mới tới' → 八点上课，他七点二十___到了，我八点一刻___到。",
                    "options": ["就 / 才", "才 / 就", "又 / 再", "再 / 又"],
                    "correct_answer": "就 / 才",
                    "explanation_vi": "Đến sớm hơn dự kiến dùng 就 (七点二十就到了); đến muộn hơn dự kiến dùng 才 (八点一刻才到 — lưu ý sau 才 không dùng 了 ở cuối câu trong trường hợp này).",
                },
                {
                    "skill_tag": "zh_ba_sentence_structure",
                    "question": "Vì sao câu '我把苹果吃。' bị coi là SAI ngữ pháp?",
                    "options": [
                        "Thiếu thành phần bổ sung sau động từ 吃 (phải sửa thành 吃完了 / 吃掉了 / 吃了)",
                        "Chữ 苹果 không thể làm tân ngữ trong câu chữ 把",
                        "Chủ ngữ 我 không được dùng với 把",
                        "Phải bỏ chữ 把 mới nói được",
                    ],
                    "correct_answer": "Thiếu thành phần bổ sung sau động từ 吃 (phải sửa thành 吃完了 / 吃掉了 / 吃了)",
                    "explanation_vi": "Động từ trong câu chữ 把 không được đứng trơ một mình; phải có kết quả/trạng thái tác động (完/掉/了/在/到).",
                },
            ],
        ):
            changed += 1

        # NEW UNIT 2 for HSK3-L2
        u2_2 = await _upsert_course(
            db,
            levels["HSK3-L2"].id,
            "zh-hsk3-band2-unit-2-complements-duration-patterns",
            "Unit 2 (HSK 3.0 Cấp 2): Bổ ngữ Kết quả, Bổ ngữ Xu hướng, Thời lượng & Câu Phức Cơ bản",
            "Chinh phục hệ thống bổ ngữ đặc trưng của tiếng Trung (完/懂/错, 出来/进去, Học 2 năm) và các mẫu câu liên kết 一边…一边…, 越来越…",
            2,
            85,
        )
        if await _upsert_lesson(
            db,
            u2_2.id,
            slug="zh-hsk3-b2-u2-l1-result-and-directional-complements",
            title="Lesson 2.3: Bổ ngữ Kết quả (完/懂/见/错/好) & Bổ ngữ Xu hướng (出来/进去/回来)",
            summary="Phân biệt động từ đơn lẻ ('看' nhìn) với động từ mang kết quả ('看见' nhìn thấy, '看懂' đọc hiểu) và cách đặt tân ngữ trong bổ ngữ xu hướng kép.",
            lesson_type="grammar",
            order_index=1,
            estimated_minutes=25,
            is_gatekeeper=False,
            xp_reward=100,
            skill_tags=["zh_potential_complement", "zh_word_order_svo"],
            contents=[
                {
                    "title": "Hệ thống Bổ ngữ Kết quả & Bổ ngữ Xu hướng Chuẩn HSK 3",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Bổ ngữ Kết quả (结果补语): V + 完 / 懂 / 见 / 错 / 好 / 到 / 干净",
                                "formula": "听懂 (nghe hiểu) • 写完 (viết xong) • 买到 (mua được) • 准备好 (chuẩn bị ổn thỏa) | Phủ định: 没 + V + Kết quả",
                                "explanation_vi": "Trong tiếng Trung, '听' chỉ là hành động nghe, còn '听懂' mới là nghe hiểu; phủ định dùng 没听懂 (KHÔNG dùng 不听懂 cho sự việc đã xảy ra).",
                            },
                            {
                                "rule_name": "2. Bổ ngữ Xu hướng (趋向补语): 来 (hướng về người nói) vs 去 (xa người nói)",
                                "formula": "V + 上/下/进/出/回/过/起 + 来/去 | Tân ngữ chỉ NƠI CHỐN bắt buộc kẹp trước 来/去: 走进教室去, 回到家来",
                                "explanation_vi": "Quy tắc vàng HSK 3: Khi có tân ngữ địa điểm (教室, 家, 楼), LUÔN kẹp địa điểm vào TRƯỚC 来/去 (走进教室来, KHÔNG nói '走进来教室')!",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Bổ ngữ Kết quả & Xu hướng (5 câu)",
            exercise_instr="Chọn bổ ngữ kết quả và trật tự bổ ngữ xu hướng chính xác.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_potential_complement",
                    "question": "Muốn nói 'Thầy giáo nói nhanh quá, tôi nghe không hiểu', chọn câu đúng chuẩn:",
                    "options": [
                        "老师说得太快了，我没听懂。",
                        "老师说得太快了，我没听见。",
                        "老师说得太快了，我不听完。",
                        "老师说得太快了，我没懂听。",
                    ],
                    "correct_answer": "老师说得太快了，我没听懂。",
                    "explanation_vi": "听懂 = nghe hiểu (khác 听见 = nghe thấy âm thanh); phủ định dùng 没听懂.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Người nói đang đứng TRONG phòng và mời bạn bước vào: câu nào đúng về hướng và trật tự?",
                    "options": [
                        "外面太冷了，快进房间来吧！",
                        "外面太冷了，快进房间去吧！",
                        "外面太冷了，快进来房间吧！",
                        "外面太冷了，快房间进来吧！",
                    ],
                    "correct_answer": "外面太冷了，快进房间来吧！",
                    "explanation_vi": "Hướng về phía người nói dùng 来; tân ngữ địa điểm (房间) phải đặt giữa 进 và 来 → 进房间来.",
                },
                {
                    "skill_tag": "zh_potential_complement",
                    "question": "Điền bổ ngữ kết quả đúng cho câu 'Chuyến tàu cuối cùng tôi đã mua được vé rồi': 我终于买___最后一张高铁票了！",
                    "options": ["到 (dào)", "错 (cuò)", "懂 (dǒng)", "醒 (xǐng)"],
                    "correct_answer": "到 (dào)",
                    "explanation_vi": "V + 到 biểu thị đạt được mục đích (买到 mua được, 找到 tìm thấy).",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Câu '我把行李搬上楼去了' có ý nghĩa và vị trí người nói như thế nào?",
                    "options": [
                        "Tôi đã chuyển hành lý lên lầu rồi (người nói đang ở dưới lầu nhìn lên)",
                        "Tôi đã chuyển hành lý xuống lầu rồi",
                        "Người nói đang ở trên lầu gọi xuống",
                        "Câu sai vì 把 không đi với bổ ngữ xu hướng",
                    ],
                    "correct_answer": "Tôi đã chuyển hành lý lên lầu rồi (người nói đang ở dưới lầu nhìn lên)",
                    "explanation_vi": "搬上楼去 dùng 去 (rời xa người nói ở dưới lầu để đi lên lầu).",
                },
                {
                    "skill_tag": "zh_potential_complement",
                    "question": "Chọn bổ ngữ phù hợp cho nghĩa 'Bữa tối đã chuẩn bị xong xuôi đâu vào đấy cả rồi': 晚饭已经准备___了。",
                    "options": ["好 (hǎo)", "见 (jiàn)", "懂 (dǒng)", "走 (zǒu)"],
                    "correct_answer": "好 (hǎo)",
                    "explanation_vi": "V + 好 diễn đạt hành động hoàn thành ổn thỏa, sẵn sàng (准备好, 做好, 写好).",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u2_2.id,
            slug="zh-hsk3-b2-u2-l2-duration-and-paired-structures",
            title="Lesson 2.4: Bổ ngữ Thời lượng (学了两年中文) & Mẫu câu 一边…一边… / 越来越… / 一…就…",
            summary="Nắm chắc cách diễn đạt làm việc gì trong bao lâu (kèm tân ngữ & hành động vẫn tiếp diễn 了…了) và 4 cấu trúc liên kết tăng độ mượt khi nói HSKK.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=30,
            is_gatekeeper=True,
            xp_reward=120,
            skill_tags=["zh_word_order_svo", "zh_hsk4_conjunctions"],
            contents=[
                {
                    "title": "Bổ ngữ Thời lượng (时量补语) & 3 Cấu trúc Liên kết Tần suất cao",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Bổ ngữ Thời lượng khi động từ có tân ngữ (Học tiếng Trung 2 năm)",
                                "formula": "S + V + 了 + Thời lượng + (的) + O (我学了两年中文了)  HOẶC  S + V + O + V + 了 + Thời lượng",
                                "explanation_vi": "Nếu có hai chữ 了 (đầu sau V, cuối ở cuối câu: 学了两年中文了) nghĩa là đã học 2 năm VÀ HIỆN VẪN ĐANG HỌC!",
                            },
                            {
                                "rule_name": "2. Một loạt cấu trúc ăn điểm: 一边…一边… | 一…就… | 越来越…",
                                "formula": "一边听音乐，一边做笔记 (vừa… vừa…) • 他一到家就开始做饭 (hễ… là…) • 天气越来越暖和 (càng ngày càng…)",
                                "explanation_vi": "Lưu ý: Sau 越来越 TUYỆT ĐỐI không dùng 很 (không nói '越来越很好')!",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper HSK 3.0 Cấp 2: Thời lượng & Cấu trúc Liên kết (Pass >= 80%)",
            exercise_instr="Hoàn thành bài kiểm tra cuối cấp HSK 3.0 Cấp 2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Câu nào diễn đạt chuẩn 'Tôi đã học tiếng Trung được 2 năm rồi (và hiện vẫn đang học)'?",
                    "options": [
                        "我学了两年中文了。",
                        "我学中文两年了。",
                        "我两年学了中文。",
                        "我学了中文两年。",
                    ],
                    "correct_answer": "我学了两年中文了。",
                    "explanation_vi": "Bổ ngữ thời lượng đặt giữa V+了 và tân ngữ 中文, kết hợp 了 cuối câu biểu thị hành động vẫn tiếp diễn.",
                },
                {
                    "skill_tag": "zh_word_order_svo",
                    "question": "Khi tân ngữ là ĐẠI TỪ NHÂN XƯNG ('đợi anh ấy nửa tiếng'), trật tự bắt buộc là gì?",
                    "options": [
                        "我等了他半个小时。",
                        "我等了半个小时他。",
                        "我半个小时等了他。",
                        "他我等了半个小时。",
                    ],
                    "correct_answer": "我等了他半个小时。",
                    "explanation_vi": "Khi tân ngữ là đại từ nhân xưng (他/你/我), đại từ phải đứng TRƯỚC bổ ngữ thời lượng: 等了他半个小时.",
                },
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "question": "Chọn cấu trúc phù hợp: 'Trời càng ngày càng nóng rồi' → 天气___热了。",
                    "options": ["越来越", "越来越很", "一边一边", "一就"],
                    "correct_answer": "越来越",
                    "explanation_vi": "越来越 + Tính từ, không thêm 很 vào giữa.",
                },
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "question": "Điền cặp từ đúng cho nghĩa 'Hễ trời mưa là đường lại tắc xe': ___下雨，路上___堵车。",
                    "options": ["一 …… 就 ……", "一边 …… 一边 ……", "虽然 …… 但是 ……", "因为 …… 才 ……"],
                    "correct_answer": "一 …… 就 ……",
                    "explanation_vi": "'一 A 就 B' diễn tả hễ sự kiện A xảy ra thì B lập tức kéo theo.",
                },
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "question": "Câu nào dùng ĐÚNG cấu trúc '一边…一边…' (làm 2 hành động đồng thời)?",
                    "options": [
                        "她喜欢一边喝咖啡，一边听中文播客。",
                        "今天一边下雨，一边很冷。",
                        "我一边考完试，一边去旅游。",
                        "他一边很高，一边很帅。",
                    ],
                    "correct_answer": "她喜欢一边喝咖啡，一边听中文播客。",
                    "explanation_vi": "一边…一边… chỉ dùng với 2 ĐỘNG TỪ hành động có thể làm cùng lúc; tính từ ('cao và đẹp trai') phải dùng 又…又….",
                },
            ],
        ):
            changed += 1

    # ==========================================================================
    # STAGE 3: HSK3-L3 (HSK 2.0 Cấp 4 & HSKK) — Enrich L3.1, L3.2 + Add Unit 2 (L3.3 & L3.4)
    # ==========================================================================
    if "HSK3-L3" in levels:
        u3 = await _upsert_course(
            db,
            levels["HSK3-L3"].id,
            "zh-hsk3-band3-unit-1-hsk4-connectors-hskk",
            "Unit 1 (HSK 3.0 Cấp 3 ↔ HSK 2.0 Cấp 4 & HSKK): Liên từ Cặp, Bổ ngữ Khả năng & Xếp đoạn ABC",
            "Hoàn thiện toàn bộ cấu trúc liên từ phức HSK 4, bổ ngữ khả năng và kỹ thuật xử lý đề HSK 4 + HSKK.",
            1,
            90,
        )
        if await _upsert_lesson(
            db,
            u3.id,
            slug="zh-hsk3-b3-u1-l1-hsk4-conjunctions-mastery",
            title="Lesson 3.1: Bộ Liên Từ Cốt Lõi HSK 4 (既然…就 / 尽管…但是 / 连…都 / 不是…而是)",
            summary="Phân biệt rạch ròi 6 cặp liên từ tần suất cao nhất trong đề thi thật Hanban HSK 4.",
            lesson_type="grammar",
            order_index=1,
            estimated_minutes=25,
            is_gatekeeper=False,
            xp_reward=100,
            skill_tags=["zh_hsk4_conjunctions", "zh_lian_dou_emphasis", "zh_bushi_ershi_structure"],
            contents=[
                {
                    "title": "Bản đồ 6 Cặp Liên Từ Ăn Điểm HSK 4 (Theo HSK Standard Course 4)",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "既然…就… (Đã… thì…) | 尽管…但是… (Mặc dù… nhưng…) | 即使…也… (Cho dù… cũng…)",
                                "formula": "既然决定了，就别后悔 • 尽管很远，但是风景很美 • 即使下雨，我们也去",
                                "explanation_vi": "既然 dựa trên sự thật đã rồi; 尽管 là nhượng bộ sự thật; 即使 là giả thuyết chưa xảy ra.",
                            },
                            {
                                "rule_name": "连…都/也… (Ngay cả… cũng…) | 不是…而是… (Không phải… mà là…) | 无论…都… (Bất kể… đều…)",
                                "formula": "忙得连午饭都来不及吃 • 靠的不是运气，而是坚持 • 无论遇到什么困难，都不要放弃",
                                "explanation_vi": "Cực kỳ hiệu quả cho cả bài đọc HSK 4 lẫn bài nói HSKK Trung cấp.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Liên từ HSK 4 (5 câu)",
            exercise_instr="Chọn cặp liên từ chuẩn ngữ nghĩa và ngữ cảnh.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "question": "___已经报名了HSK四级，___应该每天坚持复习。",
                    "options": ["既然 …… 就 ……", "即使 …… 也 ……", "无论 …… 都 ……", "连 …… 都 ……"],
                    "correct_answer": "既然 …… 就 ……",
                    "explanation_vi": "Dựa vào sự thật đã đăng ký thi để suy ra hành động nên làm → 既然…就….",
                },
                {
                    "skill_tag": "zh_bushi_ershi_structure",
                    "question": "学好外语靠的___天赋，___日积月累的练习。",
                    "options": ["不是 …… 而是 ……", "虽然 …… 但是 ……", "因为 …… 所以 ……", "只要 …… 就 ……"],
                    "correct_answer": "不是 …… 而是 ……",
                    "explanation_vi": "Phủ định yếu tố đầu và khẳng định yếu tố sau → 不是…而是….",
                },
                {
                    "skill_tag": "zh_lian_dou_emphasis",
                    "question": "他工作太忙了，昨天忙得___一口水___没顾上喝。",
                    "options": ["连 …… 都 ……", "只要 …… 就 ……", "不但 …… 而且 ……", "既然 …… 就 ……"],
                    "correct_answer": "连 …… 都 ……",
                    "explanation_vi": "Nhấn mạnh mức độ cực đoan ('ngay cả một ngụm nước cũng chưa kịp uống') dùng 连…都/也….",
                },
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "question": "___工作多忙，他每天晚上___坚持看半小时书。",
                    "options": ["无论 …… 都 ……", "既然 …… 就 ……", "不是 …… 而是 ……", "只有 …… 才 ……"],
                    "correct_answer": "无论 …… 都 ……",
                    "explanation_vi": "无论 (bất kể) đi kèm từ nghi vấn/mức độ (多忙) và vế sau luôn phối hợp với 都.",
                },
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "question": "___明天可能会下大雨，我___打算按计划出发。",
                    "options": ["即使 …… 也 ……", "既然 …… 就 ……", "因为 …… 所以 ……", "只有 …… 才 ……"],
                    "correct_answer": "即使 …… 也 ……",
                    "explanation_vi": "Giả thiết chưa xảy ra ('ngày mai có thể mưa to') dùng 即使…也… (cho dù… cũng…).",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u3.id,
            slug="zh-hsk3-b3-u1-l2-potential-complements-abc-hskk",
            title="Lesson 3.2: Bổ ngữ Khả năng (V得/不), Chiến thuật Xếp đoạn ABC & HSKK 4W",
            summary="Thành thạo bổ ngữ khả năng (看得懂/来得及), mẹo giải 排列顺序 ABC trong 10 giây và khung mô tả tranh HSKK Trung cấp.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=30,
            is_gatekeeper=True,
            xp_reward=130,
            skill_tags=["zh_potential_complement", "zh_hsk4_abc_ordering", "zh_hskk_discourse_structure"],
            contents=[
                {
                    "title": "Chiến thuật Vượt ải HSK 4 & HSKK Sơ–Trung cấp",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Bổ ngữ Khả năng (可能补语): V + 得/不 + Bổ ngữ",
                                "formula": "看得懂 / 看不懂 • 听得清 / 听不清 • 来得及 / 来不及 • 吃得下 / 吃不下 • 找得到 / 找不到",
                                "explanation_vi": "Phủ định chỉ thay 得 bằng 不, không bao giờ nói '不看得懂'.",
                            },
                            {
                                "rule_name": "2. Khung 4W Mô tả tranh HSKK Trung cấp & Quy tắc Xếp ABC",
                                "formula": "4W: 时间 → 地点 → 人物动作(一边…一边…) → 感受 | ABC: Giới thiệu chủ đề → 因为/甚至 → 因此/可是",
                                "explanation_vi": "Luôn dựa vào liên từ đầu câu để xác định thứ tự A/B/C và dùng khung 4W để không bao giờ bí ý khi thi nói HSKK.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Unit 1 HSK 4 & HSKK (5 câu)",
            exercise_instr="Đạt >= 80% để mở khóa Unit 2 HSK 4.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_potential_complement",
                    "question": "Dạng phủ định chuẩn của '听得清楚' (nghe rõ được) là gì?",
                    "options": ["听不清楚", "不听得清楚", "听得不清楚", "没听得清楚"],
                    "correct_answer": "听不清楚",
                    "explanation_vi": "Đổi 得 thành 不 ngay giữa động từ và bổ ngữ: 听不清楚.",
                },
                {
                    "skill_tag": "zh_hsk4_abc_ordering",
                    "question": "Trong bài xếp đoạn ABC (排列顺序), câu bắt đầu bằng '因此 / 所以 / 总之' thường nằm ở vị trí nào?",
                    "options": ["Câu cuối cùng (chốt kết luận)", "Câu đầu tiên mở đoạn", "Luôn đứng trước câu có 因为", "Không bao giờ dùng trong HSK 4"],
                    "correct_answer": "Câu cuối cùng (chốt kết luận)",
                    "explanation_vi": "因此 / 所以 / 总之 mang chức năng kết luận cho toàn đoạn nên nằm cuối.",
                },
                {
                    "skill_tag": "zh_potential_complement",
                    "question": "Còn 15 phút nữa máy bay đóng cửa, muốn nói 'Không kịp nữa rồi!', ta dùng cụm nào?",
                    "options": ["来不及了！", "不来得及了！", "没来得及了！", "来不得及了！"],
                    "correct_answer": "来不及了！",
                    "explanation_vi": "来得及 (kịp) ↔ 来不及 (không kịp) là cặp bổ ngữ khả năng tần suất cực cao trong HSK 4.",
                },
                {
                    "skill_tag": "zh_hsk4_abc_ordering",
                    "question": "Sắp xếp 3 câu sau thành đoạn văn logic:\nA. 因此，我们在买东西前最好先列好清单。\nB. 很多人逛超市时，常常会买回一些并不需要的物品。\nC. 这不仅浪费钱，还会占满家里的空间。",
                    "options": ["B — C — A", "A — B — C", "C — B — A", "B — A — C"],
                    "correct_answer": "B — C — A",
                    "explanation_vi": "B nêu hiện tượng → C giải thích hệ quả ('这' quy chiếu về B) → A chốt giải pháp bằng '因此'.",
                },
                {
                    "skill_tag": "zh_potential_complement",
                    "question": "Câu '行李箱太小了，这么多书根本放___！' (Va-li nhỏ quá, nhiều sách thế không nhét vừa được) điền gì?",
                    "options": ["不下 (fàng bu xià)", "不完 (fàng bu wán)", "不懂 (fàng bu dǒng)", "不起 (fàng bu qǐ)"],
                    "correct_answer": "不下 (fàng bu xià)",
                    "explanation_vi": "V + 得下 / 不下 biểu thị không gian/sức chứa có đủ chỗ hay không (放不下 = không để vừa, 坐不下 = không ngồi vừa).",
                },
            ],
        ):
            changed += 1

        # NEW UNIT 2 for HSK3-L3 (HSK 4 Confusables + Reading & Translation)
        u3_2 = await _upsert_course(
            db,
            levels["HSK3-L3"].id,
            "zh-hsk3-band3-unit-2-confusables-reading-translation",
            "Unit 2 (HSK 3.0 Cấp 3 ↔ HSK 4): Từ Dễ Nhầm Kinh Điển, Đọc Hiểu Suy Luận & Dịch Câu",
            "Gỡ sạch 10 cặp từ cận nghĩa bẫy nặng nhất của HSK 4 (经历/经验, 适合/合适, 刚/刚才, 居然/果然) và rèn kỹ năng Dịch thuật chuẩn HSK 3.0 Cấp 3.",
            2,
            90,
        )
        if await _upsert_lesson(
            db,
            u3_2.id,
            slug="zh-hsk3-b3-u2-l1-hsk4-confusable-words",
            title="Lesson 3.3: Từ Dễ Nhầm HSK 4 Kinh Điển (经历/经验, 适合/合适, 刚/刚才, 居然/果然)",
            summary="Phân biệt rạch ròi theo Từ loại + Vị trí câu + Sắc thái ngữ nghĩa 5 cặp từ cận nghĩa xuất hiện dày đặc nhất trong đề thi thật HSK 4.",
            lesson_type="vocabulary",
            order_index=1,
            estimated_minutes=25,
            is_gatekeeper=False,
            xp_reward=110,
            skill_tags=["zh_hsk4_confusables", "zh_hsk5_synonyms"],
            contents=[
                {
                    "title": "Bảng Giải Phẫu 5 Cặp Từ Dễ Nhầm Kinh Điển HSK 4",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. 适合 (Động từ — mang tân ngữ) vs 合适 (Tính từ — KHÔNG mang tân ngữ)",
                                "formula": "这件衣服很适合你 (Động từ + 你)  ≠  这件衣服很合适 (Tính từ đứng cuối)",
                                "explanation_vi": "Mẹo 2 giây: Thấy sau chỗ trống có tân ngữ (你/工作/孩子) → chọn 适合; không có tân ngữ và đi với 很 → chọn 合适!",
                            },
                            {
                                "rule_name": "2. 刚 (Phó từ — sau chủ ngữ) vs 刚才 (Danh từ thời gian — trước/sau chủ ngữ)",
                                "formula": "他刚走 (Vừa mới đi — có thể chỉ 2 ngày trước: 刚来中国两天) ≠ 刚才谁打电话？ (Vừa nãy — vài phút trước)",
                                "explanation_vi": "刚才 có thể đứng đầu câu trước chủ ngữ và kết hợp với phủ định phía sau (刚才我没看见他); 刚 không đứng đầu câu.",
                            },
                            {
                                "rule_name": "3. 居然 (Bất ngờ ngoài dự đoán) vs 果然 (Quả nhiên đúng như dự đoán)",
                                "formula": "预报说会下雨，下午果然下雨了 (đúng dự báo) ≠ 这么难的题他居然做对了 (bất ngờ!)",
                                "explanation_vi": "Cặp 居然 / 果然 ra thi cực đều ở HSK 4 & HSK 5; chỉ cần đọc vế trước xem có dự đoán trước không!",
                            },
                            {
                                "rule_name": "4. 经历 (Trải nghiệm — Động/Danh từ) vs 经验 (Kinh nghiệm đúc kết — Danh từ)",
                                "formula": "经历了很多困难 (Động từ) • 一段难忘的经历  ≠  积累丰富的工作经验 (Danh từ)",
                                "explanation_vi": "Đi sau động từ 积累 (tích lũy) / 总结 (tổng kết) luôn là 经验.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Phân biệt Từ Dễ Nhầm HSK 4 (5 câu)",
            exercise_instr="Áp dụng quy tắc từ loại và ngữ cảnh để chọn từ chính xác tuyệt đối.",
            skill_focus="vocabulary",
            questions=[
                {
                    "skill_tag": "zh_hsk4_confusables",
                    "question": "这份工作非常___你，时间安排也很___。",
                    "options": ["适合 / 合适", "合适 / 适合", "适合 / 适合", "合适 / 合适"],
                    "correct_answer": "适合 / 合适",
                    "explanation_vi": "Chỗ 1 có tân ngữ 你 → động từ 适合; chỗ 2 đứng cuối sau 很 làm vị ngữ → tính từ 合适.",
                },
                {
                    "skill_tag": "zh_hsk4_confusables",
                    "question": "天气预报说今天有雷阵雨，果然下午三点天空就暗了下来。Ở câu trên, vì sao dùng '果然' mà KHÔNG dùng '居然'?",
                    "options": [
                        "Vì sự việc diễn ra ĐÚNG NHƯ dự báo thời tiết đã nói trước đó",
                        "Vì trời mưa gây bất ngờ hoàn toàn ngoài dự kiến",
                        "Vì 居然 chỉ dùng trong câu phủ định",
                        "Vì 果然 là danh từ chỉ thời gian",
                    ],
                    "correct_answer": "Vì sự việc diễn ra ĐÚNG NHƯ dự báo thời tiết đã nói trước đó",
                    "explanation_vi": "果然 = quả nhiên (khớp với dự đoán); 居然 = lại/ngờ đâu (trái với dự đoán).",
                },
                {
                    "skill_tag": "zh_hsk4_confusables",
                    "question": "___王经理来找过你，你正好去开会了。",
                    "options": ["刚才 (gāngcái)", "刚 (gāng)", "刚刚 (gānggāng)", "刚才的"],
                    "correct_answer": "刚才 (gāngcái)",
                    "explanation_vi": "Đứng trước chủ ngữ '王经理' ở đầu câu bắt buộc dùng danh từ thời gian 刚才 (phó từ 刚 chỉ đứng sau chủ ngữ).",
                },
                {
                    "skill_tag": "zh_hsk4_confusables",
                    "question": "通过三年的实习，她积累了非常丰富的项目管理___。",
                    "options": ["经验 (jīngyàn)", "经历 (jīnglì)", "经过 (jīngguò)", "经常 (jīngcháng)"],
                    "correct_answer": "经验 (jīngyàn)",
                    "explanation_vi": "Collocation chuẩn: 积累…经验 (tích lũy kinh nghiệm).",
                },
                {
                    "skill_tag": "zh_hsk4_confusables",
                    "question": "他平时从不运动，今天___一口气跑完了十公里！",
                    "options": ["居然 (jūrán)", "果然 (guǒrán)", "竟然不", "当然 (dāngrán)"],
                    "correct_answer": "居然 (jūrán)",
                    "explanation_vi": "Bình thường không tập thể dục nhưng hôm nay lại chạy liền 10km → ngoài sức tưởng tượng ⇒ 居然.",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u3_2.id,
            slug="zh-hsk3-b3-u2-l2-hsk30-reading-inference-translation",
            title="Lesson 3.4: Đọc hiểu Suy luận HSK 4 & Dịch Câu Trung–Việt (Chuẩn HSK 3.0 Cấp 3)",
            summary="Luyện kỹ năng tìm ý chính, nhận diện thái độ tác giả trong đoạn đọc HSK 4 và kỹ thuật dịch câu có định ngữ dài theo chuẩn HSK 3.0.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=30,
            is_gatekeeper=True,
            xp_reward=140,
            skill_tags=["zh_reading_logical_connectors", "zh_hsk30_translation"],
            contents=[
                {
                    "title": "Kỹ thuật Đọc Suy luận & Dịch Định ngữ dài (的) Chuẩn HSK 3.0 Cấp 3",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Dịch cụm định ngữ dài chứa '的': Đảo ngược từ sau '的' ra trước!",
                                "formula": "[我昨天在书店买的] + 的 + [那本中文词典] → Cuốn từ điển tiếng Trung [mà hôm qua tôi mua ở hiệu sách]",
                                "explanation_vi": "Trong tiếng Trung định ngữ nằm TRƯỚC danh từ trung tâm; khi dịch sang tiếng Việt phải dịch danh từ sau 的 trước rồi mới dịch phần định ngữ.",
                            },
                            {
                                "rule_name": "2. Chiến thuật Đọc hiểu HSK 4: Bắt từ chuyển ngoặt '但是 / 不过 / 其实 / 实际上'",
                                "formula": "Ý trước 但是 là nền/nhượng bộ → Ý SAU 但是 / 其实 mới là luận điểm chính tác giả muốn hỏi!",
                                "explanation_vi": "Trong hơn 70% câu hỏi '这段话主要想告诉我们什么', đáp án nằm ngay vế sau từ chuyển ngoặt hoặc câu cuối đoạn.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper HSK 3.0 Cấp 3 (HSK 4): Đọc Suy luận & Dịch thuật (Pass >= 80%)",
            exercise_instr="Đạt >= 80% để hoàn tất Giai đoạn Sơ cấp HSK 3.0 và mở khóa Trung cấp (Cấp 4–6).",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk30_translation",
                    "question": "Bản dịch tiếng Việt chuẩn nhất cho câu '他把老师刚才讲的重点都认真记在了笔记本上' là gì?",
                    "options": [
                        "Anh ấy đã ghi chép cẩn thận toàn bộ trọng điểm thầy giáo vừa giảng vào vở.",
                        "Thầy giáo vừa ghi chép cẩn thận trọng điểm của anh ấy lên vở.",
                        "Anh ấy vừa giảng toàn bộ trọng điểm trong vở cho thầy giáo.",
                        "Anh ấy chưa kịp ghi chép trọng điểm thầy giáo giảng.",
                    ],
                    "correct_answer": "Anh ấy đã ghi chép cẩn thận toàn bộ trọng điểm thầy giáo vừa giảng vào vở.",
                    "explanation_vi": "Định ngữ '老师刚才讲的' bổ nghĩa cho '重点' (trọng điểm mà thầy giáo vừa giảng); câu chữ 把 + 记在了笔记本上.",
                },
                {
                    "skill_tag": "zh_reading_logical_connectors",
                    "question": "Đọc đoạn: '很多人以为工作效率低是因为时间不够，实际上，真正的原因往往是注意力太容易被手机分散。' — Tác giả cho rằng nguyên nhân thực sự khiến hiệu suất làm việc thấp là gì?",
                    "options": [
                        "Sự tập trung quá dễ bị điện thoại làm phân tán",
                        "Thời gian làm việc mỗi ngày quá ngắn",
                        "Không có đủ phần mềm hỗ trợ công việc",
                        "Mọi người làm việc quá chăm chỉ",
                    ],
                    "correct_answer": "Sự tập trung quá dễ bị điện thoại làm phân tán",
                    "explanation_vi": "Từ báo hiệu trọng tâm '实际上，真正的原因往往是...' chỉ thẳng nguyên nhân là '注意力太容易被手机分散'.",
                },
                {
                    "skill_tag": "zh_hsk30_translation",
                    "question": "Dịch sang tiếng Trung câu: 'Học một ngoại ngữ không chỉ cần ghi nhớ từ vựng mà còn phải thường xuyên luyện nghe nói.'",
                    "options": [
                        "学一门外语不仅需要背单词，而且还要经常练习听说。",
                        "学一个外语虽然需要背单词，但是经常练习听说。",
                        "学一门外语不仅背单词，或者经常练习听说。",
                        "学外语一门不仅要背单词，所以练习听说。",
                    ],
                    "correct_answer": "学一门外语不仅需要背单词，而且还要经常练习听说。",
                    "explanation_vi": "Lượng từ của môn học/ngoại ngữ là 门 (一门外语); cặp liên từ tăng tiến 'không chỉ… mà còn…' là 不仅…而且还….",
                },
                {
                    "skill_tag": "zh_reading_logical_connectors",
                    "question": "Đọc đoạn: '遇到意见不同的时候，与其急着反驳对方，不如先耐心听完对方的想法。' — Lời khuyên của đoạn văn là gì?",
                    "options": [
                        "Thay vì vội phản bác, hãy kiên nhẫn lắng nghe hết suy nghĩ của đối phương trước",
                        "Nên phản bác ngay lập tức để bảo vệ quan điểm",
                        "Tuyệt đối không nên trao đổi khi có ý kiến khác nhau",
                        "Chỉ lắng nghe khi đối phương đồng ý với mình",
                    ],
                    "correct_answer": "Thay vì vội phản bác, hãy kiên nhẫn lắng nghe hết suy nghĩ của đối phương trước",
                    "explanation_vi": "Cấu trúc '与其 A，不如 B' = Thay vì A, chi bằng B (ưu tiên vế B).",
                },
                {
                    "skill_tag": "zh_hsk30_translation",
                    "question": "Cấu trúc câu nhấn mạnh '是……的' trong '这份合作方案是我们团队熬夜讨论出来的' nhấn mạnh điều gì?",
                    "options": [
                        "Nhấn mạnh đối tượng thực hiện và cách thức tạo ra phương án (do đội ngũ chúng tôi thức đêm thảo luận mà ra)",
                        "Nhấn mạnh phương án này sẽ được làm vào ngày mai",
                        "Nhấn mạnh phương án này bị hủy bỏ",
                        "Là câu định nghĩa danh từ thông thường",
                    ],
                    "correct_answer": "Nhấn mạnh đối tượng thực hiện và cách thức tạo ra phương án (do đội ngũ chúng tôi thức đêm thảo luận mà ra)",
                    "explanation_vi": "Cấu trúc 是…的 nhấn mạnh thời gian, địa điểm, người thực hiện hoặc cách thức của hành động đã xảy ra.",
                },
            ],
        ):
            changed += 1

    # ==========================================================================
    # STAGE 4: HSK3-L4-L6 (HSK 2.0 Cấp 5–6) — Enrich L4.1, L4.2 + Add Unit 2 (L4.3 & L4.4)
    # ==========================================================================
    if "HSK3-L4-L6" in levels:
        u4 = await _upsert_course(
            db,
            levels["HSK3-L4-L6"].id,
            "zh-hsk3-band4-6-unit-1-hsk56-synonyms-bingju",
            "Unit 1 (HSK 3.0 Cấp 4–6 ↔ HSK 2.0 Cấp 5–6): Cận nghĩa, Thành ngữ 成语 & Tìm Câu Sai 病句",
            "Chinh phục từ vựng báo chí/học thuật (3.245 → 5.456 từ), thành ngữ 4 chữ và dạng 病句 khó nhất của HSK 6.",
            1,
            100,
        )
        if await _upsert_lesson(
            db,
            u4.id,
            slug="zh-hsk3-b4-6-u1-l1-synonyms-and-chengyu",
            title="Lesson 4.1: Phân biệt Từ Cận Nghĩa HSK 5 & Ứng dụng Thành Ngữ 4 Chữ (成语)",
            summary="Nắm quy tắc phân biệt 偶尔/偶然, 体现/表现, 从而/于是 và dùng lợi thế âm Hán-Việt để ghi nhớ nhanh Thành ngữ HSK 5–6.",
            lesson_type="reading",
            order_index=1,
            estimated_minutes=30,
            is_gatekeeper=False,
            xp_reward=120,
            skill_tags=["zh_hsk5_synonyms", "zh_hsk5_chengyu_idioms", "zh_hsk5_formal_connectors"],
            contents=[
                {
                    "title": "Bí quyết Cận Nghĩa & Thành Ngữ HSK 5–6 Cho Người Việt",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Cặp cận nghĩa hay thi nhất HSK 5",
                                "formula": "偶尔 (tần suất: thỉnh thoảng) ≠ 偶然 (tình cờ) • 体现 (vật thể hiện giá trị) ≠ 表现 (người biểu hiện) • 从而 (văn viết dẫn kết quả) ≠ 于是 (kể chuyện)",
                                "explanation_vi": "Khi làm điền khuyết HSK 5, phân tích từ loại và chủ ngữ (người vs sự vật) sẽ loại được 2–3 đáp án ngay lập tức.",
                            },
                            {
                                "rule_name": "2. Mẹo Thành ngữ (成语) qua âm Hán-Việt",
                                "formula": "半途而废 (Bán đồ nhi phế) • 循序渐进 (Tuần tự tiệm tiến) • 相辅相成 (Tương phụ tương thành) • 精益求精 (Tinh ích cầu tinh)",
                                "explanation_vi": "Dịch sang Hán-Việt + xét sắc thái tích cực/tiêu cực giúp người Việt giải Thành ngữ HSK 5–6 vượt trội.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Cận Nghĩa & Thành Ngữ HSK 5 (5 câu)",
            exercise_instr="Chọn từ cận nghĩa và thành ngữ chuẩn sắc thái.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk5_synonyms",
                    "question": "我平时很少喝奶茶，周末才___喝一杯。",
                    "options": ["偶尔 (thỉnh thoảng)", "偶然 (tình cờ)", "必然 (tất nhiên)", "忽然 (đột nhiên)"],
                    "correct_answer": "偶尔 (thỉnh thoảng)",
                    "explanation_vi": "Chỉ tần suất ít → 偶尔.",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "Thành ngữ nào mang nghĩa 'tuần tự từng bước tiến lên'?",
                    "options": ["循序渐进", "半途而废", "画蛇添足", "自相矛盾"],
                    "correct_answer": "循序渐进",
                    "explanation_vi": "循序渐进 (Tuần tự tiệm tiến) = từng bước theo trình tự.",
                },
                {
                    "skill_tag": "zh_hsk5_synonyms",
                    "question": "这座古老的建筑充分___了当地工匠的智慧与审美。",
                    "options": ["体现 (tǐxiàn)", "表现 (biǎoxiàn)", "发现 (fāxiàn)", "出现 (chūxiàn)"],
                    "correct_answer": "体现 (tǐxiàn)",
                    "explanation_vi": "Chủ ngữ là sự vật (建筑) thể hiện giá trị/trí tuệ trừu tượng (智慧与审美) → 体现.",
                },
                {
                    "skill_tag": "zh_hsk5_formal_connectors",
                    "question": "学校优化了课程结构，___大大提高了学生的自主学习能力。",
                    "options": ["从而 (cóng'ér — từ đó dẫn tới)", "反而 (fǎn'ér — trái lại)", "然而 (rán'ér — tuy nhiên)", "否则 (fǒuzé — nếu không thì)"],
                    "correct_answer": "从而 (cóng'ér — từ đó dẫn tới)",
                    "explanation_vi": "从而 dùng trong văn viết để dẫn ra kết quả/mục đích tích cực từ biện pháp ở vế trước.",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "Thành ngữ nào diễn tả việc 'vốn đã xong đẹp rồi nhưng lại làm thêm chi tiết thừa thãi thành hỏng việc'?",
                    "options": ["画蛇添足 (Họa xà thiêm túc)", "雪中送炭 (Tuyết trung tống thán)", "一举两得 (Nhất cử lưỡng đắc)", "精益求精 (Tinh ích cầu tinh)"],
                    "correct_answer": "画蛇添足 (Họa xà thiêm túc)",
                    "explanation_vi": "画蛇添足 = vẽ rắn thêm chân (làm thừa thãi).",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u4.id,
            slug="zh-hsk3-b4-6-u1-l2-hsk6-bingju-mastery",
            title="Lesson 4.2: Phá Đảo HSK 6 病句 (Tìm Câu Sai Ngữ Pháp) & Đọc Báo Chí",
            summary="Hệ thống hóa 3 loại lỗi 病句 xuất hiện nhiều nhất trong HSK 6 Đọc hiểu Phần 1: Thiếu chủ ngữ (通过…使…), Phối hợp sai & Phủ định thừa.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=35,
            is_gatekeeper=True,
            xp_reward=150,
            skill_tags=["zh_hsk6_bingju_missing_subject", "zh_hsk6_bingju_collocation", "zh_hsk6_bingju_double_negation"],
            contents=[
                {
                    "title": "3 Công Thức Vàng Nhận Diện Lỗi 病句 (HSK 6 Reading Part 1)",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "Bẫy 1: Thiếu chủ ngữ do Giới từ + Động từ sai khiến",
                                "formula": "通过 / 随着 / 由于 + ... + 使 / 让 / 令 + ... ⇒ SAI! (Bỏ 1 trong 2 từ)",
                                "explanation_vi": "Chiếm gần 30% số câu 病句 trong đề thật HSK 6.",
                            },
                            {
                                "rule_name": "Bẫy 2: Phủ định kép ngược nghĩa & 1 Động từ kéo 2 Tân ngữ",
                                "formula": "防止/避免/禁止 + 不/不再 ⇒ SAI!  |  提高质量和服务态度 ⇒ SAI (phải tách 改善服务态度)",
                                "explanation_vi": "Luôn kiểm tra động từ phủ định ẩn và tách riêng từng cặp Động–Tân ngữ khi thấy chữ '和/与'.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Unit 1 HSK 5–6: Chẩn đoán 病句 (5 câu)",
            exercise_instr="Tìm câu mắc lỗi 语病 chuẩn đề thi thật HSK 6.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk6_bingju_missing_subject",
                    "question": "Câu nào MẮC LỖI thiếu chủ ngữ (病句)?",
                    "options": [
                        "通过这次培训，使我的口语表达能力提高了很多。",
                        "通过这次培训，我的口语表达能力提高了很多。",
                        "这次培训使我的口语表达能力提高了很多。",
                        "参加这次培训后，我对HSKK考试更有信心了。",
                    ],
                    "correct_answer": "通过这次培训，使我的口语表达能力提高了很多。",
                    "explanation_vi": "Dùng đồng thời 通过 và 使 khiến câu mất chủ ngữ.",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_double_negation",
                    "question": "Câu nào MẮC LỖI phủ định thừa ngược nghĩa?",
                    "options": [
                        "我们必须采取措施，防止类似错误不再发生。",
                        "我们必须采取措施，防止类似错误再次发生。",
                        "在正式场合应尽量避免使用网络流行语。",
                        "只有不断总结错题，才能避免重复犯错。",
                    ],
                    "correct_answer": "我们必须采取措施，防止类似错误不再发生。",
                    "explanation_vi": "防止 đã mang nghĩa phủ định, không đi cùng 不再.",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào MẮC LỖI phối hợp Động–Tân ngữ sai (搭配不当)?",
                    "options": [
                        "这家医院不断改进医疗设备和医护人员的服务水平。",
                        "这家医院不断更新医疗设备，提高医护人员的服务水平。",
                        "学校为学生们提供了安静舒适的自习环境。",
                        "阅读经典文学作品可以开阔我们的视野。",
                    ],
                    "correct_answer": "这家医院不断改进医疗设备和医护人员的服务水平。",
                    "explanation_vi": "'改进' (cải tiến) không đi với '水平' (trình độ — phải dùng 提高水平), cũng ít đi với '设备' (thường dùng 更新设备).",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_missing_subject",
                    "question": "Câu nào MẮC LỖI '随着…让…' thiếu chủ ngữ?",
                    "options": [
                        "随着移动支付的普及，让人们的日常消费变得更加便捷。",
                        "随着移动支付的普及，人们的日常消费变得更加便捷。",
                        "移动支付的普及让人们的日常消费变得更加便捷。",
                        "移动支付不仅方便了市民，也降低了商家的结算成本。",
                    ],
                    "correct_answer": "随着移动支付的普及，让人们的日常消费变得更加便捷。",
                    "explanation_vi": "随着 + ... + 让 tạo lỗi thiếu chủ ngữ kinh điển; phải bỏ 随着 hoặc bỏ 让.",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào MẮC LỖI dư thừa từ lặp nghĩa (成分赘余)?",
                    "options": [
                        "他忍俊不禁地笑了起来。",
                        "听到这个好消息，大家都不约而同地鼓起掌来。",
                        "经过反复试验，科研人员终于找到了解决办法。",
                        "这座博物馆珍藏着数千件珍贵的古代文物。",
                    ],
                    "correct_answer": "他忍俊不禁地笑了起来。",
                    "explanation_vi": "Thành ngữ '忍俊不禁' (nhẫn tuấn bất cấm) bản thân đã mang nghĩa 'không nhịn được cười', thêm '笑了起来' là lặp nghĩa thừa (bẫy cực kinh điển HSK 6!).",
                },
            ],
        ):
            changed += 1

        # NEW UNIT 2 for HSK3-L4-L6 (Chengyu Mastery + Advanced Bingju)
        u4_2 = await _upsert_course(
            db,
            levels["HSK3-L4-L6"].id,
            "zh-hsk3-band4-6-unit-2-idioms-advanced-bingju",
            "Unit 2 (HSK 3.0 Cấp 4–6): Thành Ngữ Sắc Thái Tu Từ & Bẫy 病句 Nâng Cao (句式杂糅 / 两面对一面)",
            "Chuyên sâu về Thành ngữ khen/chê dễ dùng sai ngữ cảnh và 3 dạng 病句 khó nhất của HSK 6: Trộn cấu trúc, Hai mặt đối Một mặt & Trật tự định ngữ nhiều tầng.",
            2,
            100,
        )
        if await _upsert_lesson(
            db,
            u4_2.id,
            slug="zh-hsk3-b4-6-u2-l1-chengyu-nuance-and-register",
            title="Lesson 4.3: Kho Thành Ngữ 4 Chữ (成语) Trọng Điểm HSK 5–6 & Sắc Thái Khen/Chê",
            summary="Phân biệt sắc thái khen (褒义) – chê (贬义) – trung tính của 12 thành ngữ HSK 5–6 hay bị dùng nhầm nhất trong bài đọc và viết luận.",
            lesson_type="vocabulary",
            order_index=1,
            estimated_minutes=30,
            is_gatekeeper=False,
            xp_reward=130,
            skill_tags=["zh_hsk5_chengyu_idioms", "zh_hsk5_synonyms"],
            contents=[
                {
                    "title": "Bẫy Sắc Thái Thành Ngữ HSK 5–6 (褒义 Khen vs 贬义 Chê)",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Nhóm Thành ngữ Tích cực (褒义) cho Viết luận & Thuyết trình",
                                "formula": "精益求精 (càng tinh xảo càng tốt) • 相辅相成 (bổ trợ lẫn nhau) • 实事求是 (thực tế khách quan) • 持之以恒 (kiên trì bền bỉ)",
                                "explanation_vi": "Dùng 1–2 thành ngữ tích cực này trong bài viết HSK 5–6 giúp điểm từ vựng vọt lên nhóm xuất sắc.",
                            },
                            {
                                "rule_name": "2. Nhóm Thành ngữ Bẫy sắc thái Chê (贬义) — TUYỆT ĐỐI không dùng để khen!",
                                "formula": "处心积虑 (mưu mô tính toán xấu) ≠ 殚精竭虑 (dốc hết tâm sức tốt) • 夸夸其谈 (ba hoa) • 急功近利 (nóng vội ham lợi trước mắt)",
                                "explanation_vi": "Đề HSK 6 rất thích gài thành ngữ nghĩa chê vào câu khen ngợi để kiểm tra độ tinh tế từ vựng.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Thành ngữ 4 chữ & Sắc thái Tu từ (5 câu)",
            exercise_instr="Chọn thành ngữ phù hợp nhất với sắc thái và ngữ cảnh học thuật.",
            skill_focus="vocabulary",
            questions=[
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "理论学习与实践锻炼是___的，缺一不可。(Lý thuyết và thực tiễn bổ trợ cho nhau, không thể thiếu một trong hai)",
                    "options": ["相辅相成", "自相矛盾", "势不两立", "背道而驰"],
                    "correct_answer": "相辅相成",
                    "explanation_vi": "相辅相成 (Tương phụ tương thành) = bổ trợ lẫn nhau để cùng hoàn thiện.",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "这位老匠人几十年来对每一件作品都___，从不敷衍。(Người nghệ nhân mấy chục năm luôn cầu toàn, không ngừng nâng cao chất lượng)",
                    "options": ["精益求精", "马马虎虎", "急功近利", "纸上谈兵"],
                    "correct_answer": "精益求精",
                    "explanation_vi": "精益求精 (Tinh ích cầu tinh) = đã tốt lại càng muốn tốt hơn.",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "Thành ngữ nào mang nghĩa CHÊ (贬义) chỉ người chỉ nói lý thuyết suông mà thiếu kinh nghiệm thực tế?",
                    "options": ["纸上谈兵 (Chỉ thượng đàm binh)", "实事求是 (Thực sự cầu thị)", "胸有成竹 (Hung hữu thành trúc)", "雪中送炭 (Tuyết trung tống thán)"],
                    "correct_answer": "纸上谈兵 (Chỉ thượng đàm binh)",
                    "explanation_vi": "纸上谈兵 = bàn việc binh trên giấy (lý thuyết suông, xa rời thực tế).",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "企业发展如果只追求短期利润而___，最终很难赢得消费者的长期信任。",
                    "options": ["急功近利 (nóng vội ham lợi trước mắt)", "持之以恒 (kiên trì bền bỉ)", "一举两得 (một công đôi việc)", "名副其实 (danh xứng với thực)"],
                    "correct_answer": "急功近利 (nóng vội ham lợi trước mắt)",
                    "explanation_vi": "Ngữ cảnh chỉ việc chạy theo lợi nhuận ngắn hạn → 急功近利.",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "question": "Trong lúc doanh nghiệp gặp khó khăn nhất về vốn, khoản đầu tư này thực sự là ___ (giúp đỡ đúng lúc nguy nan nhất).",
                    "options": ["雪中送炭 (Tuyết trung tống thán)", "锦上添花 (Cẩm thượng thiêm hoa)", "画蛇添足 (Họa xà thiêm túc)", "半途而废 (Bán đồ nhi phế)"],
                    "correct_answer": "雪中送炭 (Tuyết trung tống thán)",
                    "explanation_vi": "雪中送炭 (gửi than trong tuyết) = giúp đỡ kịp thời lúc hoạn nạn; khác 锦上添花 (thêu hoa trên gấm = đã tốt lại thêm tốt).",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u4_2.id,
            slug="zh-hsk3-b4-6-u2-l2-advanced-bingju-structures",
            title="Lesson 4.4: Bẫy 病句 Nâng Cao HSK 6 (句式杂糅 Trộn Cấu Trúc & 两面对一面)",
            summary="Chẩn đoán 3 loại lỗi 病句 cấp độ 6 khó nhận ra nhất: 两面对一面 (能否… sẽ thành công), 句式杂糅 (是因为…造成的) và Lỗi logic bao hàm.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=35,
            is_gatekeeper=True,
            xp_reward=160,
            skill_tags=["zh_hsk6_bingju_collocation", "zh_hsk6_bingju_missing_subject"],
            contents=[
                {
                    "title": "3 Bẫy 病句 Cấp Cao HSK 6 (Ra Thi Liên Tục 2020–2026)",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. 两面对一面 (Hai mặt đối Một mặt — Không cân xứng)",
                                "formula": "能否坚持复习 (2 mặt: có/không) + 是考出好成绩的关键 (1 mặt: tốt) ⇒ SAI! Phải sửa 2 mặt đối 2 mặt hoặc 1 đối 1.",
                                "explanation_vi": "Cứ thấy từ 2 mặt '能否, 是否, 好坏, 高低, 成败' ở vế 1, lập tức kiểm tra vế 2 có từ 2 mặt tương ứng không!",
                            },
                            {
                                "rule_name": "2. 句式杂糅 (Trộn lẫn 2 công thức thành 1 câu lỗi)",
                                "formula": "是因为…造成的 (SAI — trộn 是因为… và 是由…造成的) | 本着…为原则 (SAI — trộn 本着…的原则 và 以…为原则)",
                                "explanation_vi": "Chỉ được giữ MỘT công thức chuẩn; dùng hai khung ngữ pháp lồng vào nhau là lỗi 句式杂糅 kinh điển.",
                            },
                            {
                                "rule_name": "3. Lỗi Logic Bao Hàm (并列不当)",
                                "formula": "超市卖苹果、香蕉和水果 (SAI — táo và chuối vốn ĐÃ là trái cây, không được liệt kê ngang hàng với 水果!)",
                                "explanation_vi": "Khi thấy chữ '和 / 与 / 以及' nối 3 danh từ, kiểm tra xem có danh từ lớn bao hàm danh từ nhỏ không.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper HSK 3.0 Trung cấp (Cấp 4–6): 病句 Chuyên sâu (Pass >= 80%)",
            exercise_instr="Đạt >= 80% để hoàn tất Giai đoạn Trung cấp và mở khóa HSK 3.0 Cao cấp Band 7–9.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào MẮC LỖI '两面对一面' (hai mặt không cân xứng với một mặt)?",
                    "options": [
                        "能否养成良好的阅读习惯，是提高写作水平的关键。",
                        "养成良好的阅读习惯，是提高写作水平的关键。",
                        "能否养成良好的阅读习惯，直接影响写作水平的高低。",
                        "坚持每天朗读课文，有助于增强语感。",
                    ],
                    "correct_answer": "能否养成良好的阅读习惯，是提高写作水平的关键。",
                    "explanation_vi": "Vế 1 có '能否' (2 mặt: có thể hay không), nhưng vế 2 chỉ nói 1 mặt ('nâng cao trình độ viết'). Phải bỏ '能否' hoặc thêm '能否' ở vế 2.",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào MẮC LỖI trộn cấu trúc (句式杂糅)?",
                    "options": [
                        "这次航班延误的主要原因是由于极端天气造成的。",
                        "这次航班延误的主要原因是极端天气。",
                        "这次航班延误主要是由极端天气造成的。",
                        "由于遭遇极端天气，这趟航班不得不推迟起飞。",
                    ],
                    "correct_answer": "这次航班延误的主要原因是由于极端天气造成的。",
                    "explanation_vi": "Trộn 3 khung '原因是…' + '由于…' + '由…造成的' vào một câu.",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào MẮC LỖI logic bao hàm khi liệt kê (并列不当)?",
                    "options": [
                        "展会上展示了笔记本电脑、智能手机和电子产品。",
                        "展会上展示了笔记本电脑、智能手机等电子产品。",
                        "图书馆新采购了一批历史、哲学与经济学著作。",
                        "这次论坛邀请了来自高校、科研院所及企业的专家。",
                    ],
                    "correct_answer": "展会上展示了笔记本电脑、智能手机和电子产品。",
                    "explanation_vi": "Laptop và smartphone đều là sản phẩm điện tử, không dùng '和' ngang hàng mà phải dùng '等' (để liệt kê rồi bao hàm).",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào MẮC LỖI số lượng 'giảm đi theo số lần (倍)'?",
                    "options": [
                        "采用新工艺后，这项产品的生产成本降低了两倍。",
                        "采用新工艺后，这项产品的生产成本降低了百分之四十。",
                        "采用新工艺后，这条生产线的产能提高了两倍。",
                        "相比去年同期，今年第一季度的出口额增长了一倍多。",
                    ],
                    "correct_answer": "采用新工艺后，这项产品的生产成本降低了两倍。",
                    "explanation_vi": "Trong tiếng Trung, tăng trưởng (增加/提高) mới dùng 倍 (gấp mấy lần); giảm đi (降低/减少) BẮT BUỘC dùng phân số hoặc phần trăm (百分之四十 / 一半), không nói '降低两倍'!",
                },
                {
                    "skill_tag": "zh_hsk6_bingju_collocation",
                    "question": "Câu nào viết ĐÚNG hoàn toàn (KHÔNG có lỗi 病句)?",
                    "options": [
                        "这项政策本着公平公开的原则，保障了每位参与者的权益。",
                        "这项政策本着公平公开为原则，保障了每位参与者的权益。",
                        "大家对于这项政策是否合理的问题，展开了热烈地讨论起来。",
                        "超过三百名左右的观众出席了昨晚的音乐会。",
                    ],
                    "correct_answer": "这项政策本着公平公开的原则，保障了每位参与者的权益。",
                    "explanation_vi": "A đúng ('本着…的原则'); B trộn '本着…为原则'; C lặp '展开了…起来'; D mâu thuẫn ước lượng '超过' + '左右'.",
                },
            ],
        ):
            changed += 1

    # ==========================================================================
    # STAGE 5: HSK3-L7-L9 (HSK 3.0 Cao cấp 7–9 & BCT) — Enrich L5.1 + Add Unit 2 (L5.2 & L5.3)
    # ==========================================================================
    if "HSK3-L7-L9" in levels:
        u5 = await _upsert_course(
            db,
            levels["HSK3-L7-L9"].id,
            "zh-hsk3-band7-9-unit-1-academic-bct-interpretation",
            "Unit 1 (HSK 3.0 Cao Cấp Band 7–9 & HSKK Cao Cấp): Học thuật, Thương mại BCT & Biên phiên dịch",
            "Đỉnh cao 11.092 từ vựng HSK 3.0: văn phong học thuật, đàm phán thương mại BCT, dịch thuật song ngữ và biện luận HSKK Cao cấp.",
            1,
            60,
        )
        if await _upsert_lesson(
            db,
            u5.id,
            slug="zh-hsk3-b7-9-u1-l1-academic-bct-hskk-advanced",
            title="Lesson 5.1: Văn phong Học thuật, Đàm phán BCT & Biện luận HSKK Cao cấp 2,5 phút",
            summary="Tổng hợp cấu trúc nghị luận học thuật (固然…但…, 诚然…然而…, 总而言之…), ngôn ngữ thương mại BCT và kỹ thuật dịch Việt–Trung cấp 7–9.",
            lesson_type="unit_assessment",
            order_index=1,
            estimated_minutes=40,
            is_gatekeeper=True,
            xp_reward=200,
            skill_tags=["zh_hsk6_reading_main_idea", "zh_hskk_discourse_structure"],
            contents=[
                {
                    "title": "Khung Biện luận HSKK Cao cấp & Văn phong Học thuật HSK 7–9",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Khung Biện luận Học thuật (HSKK Cao cấp & HSK 7–9 Writing)",
                                "formula": "就我个人而言… → 首先(论点一+例证) → 其次(论点二+对比) → 固然…然而…(Phản biện đa chiều) → 综上所述 / 总而言之…",
                                "explanation_vi": "Thể hiện tư duy phản biện 2 mặt (nhượng bộ rồi khẳng định) là tiêu chí phân biệt Band 7–9 với Band 5–6.",
                            },
                            {
                                "rule_name": "2. Ngôn ngữ Thương mại BCT (New Silk Road Business Chinese)",
                                "formula": "贵公司 (Quý công ty) • 互利共赢 (Đôi bên cùng có lợi) • 达成共识 (Đạt đồng thuận) • 如期交付 (Bàn giao đúng hạn)",
                                "explanation_vi": "Dùng từ ghép 4 chữ trang trọng giúp tăng độ chuyên nghiệp khi họp và đàm phán với đối tác Trung Quốc.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Unit 1 HSK 3.0 Band 7–9 & HSKK Cao cấp (5 câu)",
            exercise_instr="Hoàn thành bài kiểm tra cấp độ chuyên gia HSK 7–9.",
            skill_focus="speaking",
            questions=[
                {
                    "skill_tag": "zh_hsk6_reading_main_idea",
                    "question": "Trong câu nghị luận '自动化技术固然提高了效率，但人文关怀仍是不可替代的', trọng tâm tác giả muốn nhấn mạnh nằm ở đâu?",
                    "options": [
                        "Sự quan tâm nhân văn vẫn không thể thay thế (vế sau 但)",
                        "Công nghệ tự động hóa không hề nâng cao hiệu suất",
                        "Con người nên dừng sử dụng hoàn toàn công nghệ",
                        "Hiệu suất quan trọng hơn mọi yếu tố nhân văn",
                    ],
                    "correct_answer": "Sự quan tâm nhân văn vẫn không thể thay thế (vế sau 但)",
                    "explanation_vi": "Trong cấu trúc 固然…但…, trọng tâm luận điểm luôn nằm ở vế sau 但.",
                },
                {
                    "skill_tag": "zh_hskk_discourse_structure",
                    "question": "Cụm từ thương mại nào diễn đạt đúng 'hai bên cùng có lợi và đạt được đồng thuận'?",
                    "options": ["互利共赢、达成共识", "半途而废、画蛇添足", "马马虎虎、无所谓", "不知所措、一塌糊涂"],
                    "correct_answer": "互利共赢、达成共识",
                    "explanation_vi": "互利共赢 (hỗ lợi cộng doanh) + 达成共识 (đạt thành cộng thức) là cặp từ chuẩn mực trong đàm phán BCT/HSK 7–9.",
                },
                {
                    "skill_tag": "zh_hsk6_reading_main_idea",
                    "question": "Từ nối học thuật nào phù hợp nhất để mở đầu đoạn KẾT LUẬN tổng hợp các luận điểm đã trình bày ở trên?",
                    "options": ["综上所述 (Tống thượng sở thuật)", "反之亦然 (Phản chi diệc nhiên)", "换言之 (Hoán ngôn chi)", "诚然 (Thành nhiên)"],
                    "correct_answer": "综上所述 (Tống thượng sở thuật)",
                    "explanation_vi": "综上所述 = Tổng hợp những điều trình bày ở trên (tương đương 'In conclusion' / 'To sum up' trang trọng).",
                },
                {
                    "skill_tag": "zh_hskk_discourse_structure",
                    "question": "Trong cấu trúc văn viết cao cấp '与其……毋宁……' (Thà… còn hơn…), câu nào dùng chuẩn xác?",
                    "options": [
                        "与其盲目扩张规模，毋宁深耕核心技术。",
                        "与其努力学习，毋宁浪费时间。",
                        "因为他迟到了，毋宁错过了会议。",
                        "毋宁明天天气很好，我们去爬山。",
                    ],
                    "correct_answer": "与其盲目扩张规模，毋宁深耕核心技术。",
                    "explanation_vi": "与其 A，毋宁 B (văn ngôn trang trọng của 与其…不如…) chọn vế B ('đào sâu công nghệ cốt lõi').",
                },
                {
                    "skill_tag": "zh_hsk6_reading_main_idea",
                    "question": "Cụm từ '不可忽视' và '毋庸置疑' mang nghĩa lần lượt là gì trong bài viết nghị luận HSK 7–9?",
                    "options": [
                        "Không thể xem nhẹ / Không còn nghi ngờ gì nữa",
                        "Không đáng quan tâm / Đáng nghi ngờ",
                        "Chưa từng xuất hiện / Cần điều tra lại",
                        "Rất dễ giải quyết / Không thể thực hiện",
                    ],
                    "correct_answer": "Không thể xem nhẹ / Không còn nghi ngờ gì nữa",
                    "explanation_vi": "不可忽视 (bất khả hốt thị) = không thể bỏ qua; 毋庸置疑 (vô dung trí nghi) = không thể nghi ngờ.",
                },
            ],
        ):
            changed += 1

        # NEW UNIT 2 for HSK3-L7-L9 (BCT Commerce + Academic Translation)
        u5_2 = await _upsert_course(
            db,
            levels["HSK3-L7-L9"].id,
            "zh-hsk3-band7-9-unit-2-bct-negotiation-translation",
            "Unit 2 (HSK 3.0 Band 7–9 & BCT): Thương mại Xuất Nhập Khẩu & Biên Phiên Dịch Việt–Trung",
            "Thực chiến viết Email thương mại BCT, điều khoản hợp đồng/báo giá (报价/交货期/付款方式) và kỹ thuật dịch Việt–Trung học thuật Band 7–9.",
            2,
            90,
        )
        if await _upsert_lesson(
            db,
            u5_2.id,
            slug="zh-hsk3-b7-9-u2-l1-bct-business-email-negotiation",
            title="Lesson 5.2: Tiếng Trung Thương mại BCT (Email, Báo giá, Hợp đồng & Đàm phán)",
            summary="Làm chủ kính ngữ thương mại (敬启/顺颂商祺/烦请), từ vựng xuất nhập khẩu (FOB/CIF/信用证/交货期) và kỹ năng thương lượng giá cả chuyên nghiệp.",
            lesson_type="writing",
            order_index=1,
            estimated_minutes=30,
            is_gatekeeper=False,
            xp_reward=180,
            skill_tags=["zh_bct_business_lexicon", "zh_hsk5_formal_connectors"],
            contents=[
                {
                    "title": "Chuẩn mực Email Thương mại & Thuật ngữ Đàm phán BCT",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Khuôn mẫu Email Thương mại BCT (Mở đầu & Kết thư)",
                                "formula": "Mở: 尊敬的X总：您好！/ 兹附上最新报价单，请查收。 | Kết: 期待您的回复。顺颂商祺！(Trân trọng chúc thịnh vượng!)",
                                "explanation_vi": "Dùng '贵公司 / 贵方' (Quý công ty) và '我方 / 本公司' (Phía chúng tôi) tạo sự trang trọng tuyệt đối.",
                            },
                            {
                                "rule_name": "2. Bộ thuật ngữ Xuất nhập khẩu & Đàm phán sống còn",
                                "formula": "报价单 (bảng báo giá) • 最低起订量 MOQ • 交货期 (thời hạn giao hàng) • 信用证 L/C • 违约金 (tiền phạt vi phạm hợp đồng)",
                                "explanation_vi": "Nắm chắc 5 cụm từ này giúp bạn đọc hiểu 80% email thương mại Việt–Trung thực tế.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Tiếng Trung Thương mại BCT (5 câu)",
            exercise_instr="Chọn cách diễn đạt và thuật ngữ chuẩn mực trong bối cảnh doanh nghiệp.",
            skill_focus="writing",
            questions=[
                {
                    "skill_tag": "zh_bct_business_lexicon",
                    "question": "Trong email gửi đối tác Trung Quốc, cụm từ nào diễn đạt trang trọng nhất 'Đính kèm bảng báo giá mới nhất, xin vui lòng kiểm tra'?",
                    "options": [
                        "附件为我方最新报价单，烦请查收。",
                        "我发给你价格表了，快看吧。",
                        "这个钱的表在里面，你自己找。",
                        "请看看我的贵公司价格。",
                    ],
                    "correct_answer": "附件为我方最新报价单，烦请查收。",
                    "explanation_vi": "附件为… (đính kèm là…), 我方最新报价单 (bảng báo giá mới nhất của bên tôi), 烦请查收 (kính nhờ kiểm tra nhận).",
                },
                {
                    "skill_tag": "zh_bct_business_lexicon",
                    "question": "Câu chúc kết thư thương mại '顺颂商祺 (shùn sòng shāng qí)' thường dùng ở đâu?",
                    "options": [
                        "Cuối email hoặc thư công tác gửi đối tác, khách hàng doanh nghiệp",
                        "Mở đầu cuộc gọi điện thoại với bạn thân",
                        "Khi đặt đồ ăn tại nhà hàng",
                        "Trong tin nhắn chúc mừng sinh nhật bạn học",
                    ],
                    "correct_answer": "Cuối email hoặc thư công tác gửi đối tác, khách hàng doanh nghiệp",
                    "explanation_vi": "顺颂商祺 (Thuận tụng thương kỳ) = Trân trọng chúc Quý vị kinh doanh thuận lợi, là câu kết kinh điển của thư thương mại.",
                },
                {
                    "skill_tag": "zh_bct_business_lexicon",
                    "question": "Đối tác nói '如果贵方能将订单量提高到五千件，我们可以给予百分之八的折扣。' — Điều kiện họ đưa ra là gì?",
                    "options": [
                        "Nếu nâng số lượng đặt hàng lên 5.000 chiếc thì được chiết khấu 8%",
                        "Giảm số lượng xuống 5.000 chiếc và tăng giá 8%",
                        "Phải trả trước 80% tiền cọc",
                        "Không chấp nhận bất kỳ mức chiết khấu nào",
                    ],
                    "correct_answer": "Nếu nâng số lượng đặt hàng lên 5.000 chiếc thì được chiết khấu 8%",
                    "explanation_vi": "订单量 (số lượng đơn hàng), 提高到五千件 (tăng lên 5.000 chiếc), 给予百分之八的折扣 (chiết khấu 8%).",
                },
                {
                    "skill_tag": "zh_bct_business_lexicon",
                    "question": "Khi đàm phán về 'thời hạn giao hàng (交货期)' và 'phương thức thanh toán bằng Thư tín dụng (L/C)', hai từ tiếng Trung tương ứng là:",
                    "options": ["交货期 / 信用证", "保质期 / 身份证", "有效期 / 许可证", "截止期 / 发票"],
                    "correct_answer": "交货期 / 信用证",
                    "explanation_vi": "交货期 = Lead time / delivery schedule; 信用证 = Letter of Credit (L/C).",
                },
                {
                    "skill_tag": "zh_bct_business_lexicon",
                    "question": "Từ chối mức giá của nhà cung cấp một cách khéo léo để tiếp tục đàm phán, câu nào chuyên nghiệp nhất?",
                    "options": [
                        "贵方的报价略高于我们的预算，不知在价格方面是否还有商量余地？",
                        "你们的东西太贵了，绝对不买！",
                        "这个价钱完全不合理，马上降一半！",
                        "我不想跟你们合作了，再见。",
                    ],
                    "correct_answer": "贵方的报价略高于我们的预算，不知在价格方面是否还有商量余地？",
                    "explanation_vi": "'略高于我们的预算' (nhỉnh hơn một chút so với ngân sách) + '是否还有商量余地' (còn không gian thương lượng không) cực kỳ lịch sự và hiệu quả.",
                },
            ],
        ):
            changed += 1

        if await _upsert_lesson(
            db,
            u5_2.id,
            slug="zh-hsk3-b7-9-u2-l2-advanced-translation-and-current-affairs",
            title="Lesson 5.3: Biên Phiên Dịch Việt–Trung Học Thuật & Phân Tích Thời Sự HSK 7–9",
            summary="Rèn kỹ thuật dịch thuật thoát ý (意译), chuyển đổi cấu trúc câu chủ động ↔ bị động không dùng 被 và đọc hiểu văn bản kinh tế – công nghệ Band 7–9.",
            lesson_type="unit_assessment",
            order_index=2,
            estimated_minutes=40,
            is_gatekeeper=True,
            xp_reward=220,
            skill_tags=["zh_hsk30_translation", "zh_hsk6_reading_main_idea"],
            contents=[
                {
                    "title": "Kỹ thuật Biên Phiên Dịch Band 7–9 (Thoát Dịch Từng Chữ • 信达雅)",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "1. Tiêu chuẩn dịch thuật '信、达、雅' (Tín — Đạt — Nhã) & Tránh lạm dụng '被'",
                                "formula": "Việt: 'Vấn đề này đã được giải quyết ổn thỏa' → Trung tự nhiên: '这一问题已得到妥善解决' (dùng 得到 thay vì lạm dụng 被!)",
                                "explanation_vi": "Trong văn bản trang trọng Band 7–9, ưu tiên dùng '得到 / 受到 / 予以 / 得以' thay cho câu chữ 被 khi mang sắc thái trung tính/tích cực.",
                            },
                            {
                                "rule_name": "2. Chuyển cụm danh từ dài thành kết cấu 4 chữ đối xứng (四字格)",
                                "formula": "Phát triển kinh tế xanh bền vững → 绿色可持续发展 • Hợp tác sâu rộng toàn diện → 深化全面合作",
                                "explanation_vi": "Sử dụng kết cấu 4 chữ chuẩn mực giúp văn bản dịch tiếng Trung ngắn gọn, súc tích và mang tầm báo chí/học thuật.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper Đỉnh Cao HSK 3.0 Band 7–9: Biên Phiên Dịch & Thời Sự (Pass >= 80%)",
            exercise_instr="Chinh phục bài kiểm tra cấp độ chuyên gia cuối lộ trình HSK 3.0.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk30_translation",
                    "question": "Bản dịch tiếng Trung trang trọng, chuẩn báo chí nhất cho câu 'Đề xuất cải cách này đã nhận được sự ủng hộ rộng rãi từ giới chuyên gia' là:",
                    "options": [
                        "这项改革倡议得到了业内专家的广泛支持。",
                        "这个改的想法被专家们很喜欢地支持了。",
                        "业内专家把这个改革倡议支持得很多。",
                        "这项改革倡议是被很多专家支持着。",
                    ],
                    "correct_answer": "这项改革倡议得到了业内专家的广泛支持。",
                    "explanation_vi": "Dùng '得到…的广泛支持' (nhận được sự ủng hộ rộng rãi của…) tự nhiên và trang trọng hơn hẳn việc dịch máy móc bằng 被.",
                },
                {
                    "skill_tag": "zh_hsk30_translation",
                    "question": "Cụm từ '绿色低碳转型' (lǜsè dītàn zhuǎnxíng) trong các văn kiện kinh tế – môi trường HSK 7–9 dịch chuẩn sang tiếng Việt là gì?",
                    "options": [
                        "Chuyển đổi xanh và phát thải các-bon thấp",
                        "Chuyển nhà đến khu vực có nhiều cây xanh",
                        "Sản xuất than đá thân thiện môi trường",
                        "Thay đổi màu sắc bao bì sản phẩm",
                    ],
                    "correct_answer": "Chuyển đổi xanh và phát thải các-bon thấp",
                    "explanation_vi": "绿色 (xanh), 低碳 (ít các-bon), 转型 (chuyển đổi mô hình).",
                },
                {
                    "skill_tag": "zh_hsk6_reading_main_idea",
                    "question": "Đọc đoạn: '人工智能并非要取代人类思考，而是把人们从重复性劳动中解放出来，使创造力得以更充分地发挥。' — Từ '得以 (déyǐ)' trong câu mang chức năng gì?",
                    "options": [
                        "Biểu thị 'nhờ điều kiện phía trước mà có thể thực hiện được' (nhờ đó sức sáng tạo được phát huy đầy đủ hơn)",
                        "Mang nghĩa 'kiêu ngạo, tự đắc'",
                        "Bằng nghĩa với 'phải, bắt buộc'",
                        "Là từ phủ định mang nghĩa 'không thể'",
                    ],
                    "correct_answer": "Biểu thị 'nhờ điều kiện phía trước mà có thể thực hiện được' (nhờ đó sức sáng tạo được phát huy đầy đủ hơn)",
                    "explanation_vi": "得以 (đắc dĩ) là trợ động từ văn viết cao cấp mang nghĩa 'nhờ thế mà có thể / được'.",
                },
                {
                    "skill_tag": "zh_hsk30_translation",
                    "question": "Dịch chuẩn câu 'Hai nước nhất trí tăng cường kết nối chuỗi cung ứng và thúc đẩy thương mại song phương' sang tiếng Trung:",
                    "options": [
                        "双方一致同意加强供应链对接，推动双边贸易发展。",
                        "两个国家一起说好了连起来买东西，让生意变大。",
                        "双方同意把供应链连在一起，而且贸易双边走。",
                        "两国一致加强买卖东西的链条。",
                    ],
                    "correct_answer": "双方一致同意加强供应链对接，推动双边贸易发展。",
                    "explanation_vi": "一致同意 (nhất trí đồng ý), 供应链对接 (kết nối chuỗi cung ứng), 推动双边贸易发展 (thúc đẩy thương mại song phương).",
                },
                {
                    "skill_tag": "zh_hsk6_reading_main_idea",
                    "question": "Cặp từ '相得益彰 (xiāng dé yì zhāng)' trong bài bình luận văn hóa/công nghệ HSK 7–9 có nghĩa là gì?",
                    "options": [
                        "Hai yếu tố kết hợp với nhau càng làm nổi bật ưu điểm của nhau hơn",
                        "Hai bên mâu thuẫn gay gắt không thể dung hòa",
                        "Thành công nhờ may mắn nhất thời",
                        "Một bên hưởng lợi còn bên kia chịu thiệt thòi",
                    ],
                    "correct_answer": "Hai yếu tố kết hợp với nhau càng làm nổi bật ưu điểm của nhau hơn",
                    "explanation_vi": "相得益彰 (Tương đắc ích chương) = bổ sung cho nhau khiến cả hai cùng tỏa sáng rực rỡ hơn.",
                },
            ],
        ):
            changed += 1

    if changed > 0:
        await db.commit()
        logger.info("Synchronized %d extended/enriched HSK 0–9 roadmap lessons.", changed)
    return changed
