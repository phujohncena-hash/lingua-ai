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


async def _add_lesson_if_missing(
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
    existing = (
        await db.execute(select(Lesson).where(Lesson.slug == slug))
    ).scalar_one_or_none()
    if existing:
        return False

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

    for q_idx, q in enumerate(questions, start=1):
        db.add(
            ExerciseQuestion(
                exercise_id=ex.id,
                order_index=q_idx,
                question_type=q.get("question_type", "multiple_choice"),
                skill_tag=q["skill_tag"],
                points=q.get("points", 50.0),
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
    Idempotently populate full HSK 1 -> HSK 9 courses & interactive grammar/speaking lessons
    across all 6 Chinese ProficiencyLevel stages so every level on /roadmap is actionable.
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

    added = 0

    # 1. HSK3-L1 (HSK 2.0 Cấp 1–2): Add Lessons 1.2 & 1.3 into existing Unit 1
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
        if await _add_lesson_if_missing(
            db,
            u1.id,
            slug="zh-hsk3-b1-u1-l2-er-liang-adjectives-questions",
            title="Lesson 1.2: Phân biệt 二/两, Vị ngữ tính từ (Bỏ 是) & Câu hỏi cơ bản",
            summary="Khắc phục lỗi dịch từ tiếng Việt ('我是很高兴'), dùng chuẩn 二/两 trước lượng từ và hỏi đáp mua sắm, giờ giấc HSK 1–2.",
            lesson_type="grammar",
            order_index=2,
            estimated_minutes=20,
            is_gatekeeper=False,
            xp_reward=70,
            skill_tags=["zh_er_vs_liang", "zh_shi_adjective_error"],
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
                        ]
                    },
                }
            ],
            exercise_title="Luyện tập: Phân biệt 二/两 & Vị ngữ tính từ (Pass >= 80%)",
            exercise_instr="Chọn câu tiếng Trung chuẩn bản xứ HSK 1–2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_shi_adjective_error",
                    "points": 50.0,
                    "question": "Câu nào đúng ngữ pháp cho nghĩa 'Hôm nay tôi rất bận'?",
                    "options": ["今天我很忙。", "今天我是很忙。", "今天我忙很。", "我是今天很忙。"],
                    "correct_answer": "今天我很忙。",
                    "explanation_vi": "Không dùng '是' trước tính từ '很忙'.",
                },
                {
                    "skill_tag": "zh_er_vs_liang",
                    "points": 50.0,
                    "question": "Điền từ đúng cho cụm 'hai quyển từ điển và lúc 2 giờ': ___本词典，___点。",
                    "options": ["两 / 两", "二 / 二", "二 / 两", "两 / 二"],
                    "correct_answer": "两 / 两",
                    "explanation_vi": "Cả lượng từ 本 và giờ 点 đều dùng 两 (两本, 两点).",
                },
            ],
        ):
            added += 1

        if await _add_lesson_if_missing(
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
            skill_tags=["zh_mei_le_conflict"],
            contents=[
                {
                    "title": "Hệ thống Trợ từ Thời thái (Aspect Particles) HSK 1–2",
                    "content_type": "stroke_order_demo",
                    "body_json": {
                        "rules": [
                            {
                                "rule_name": "正在 + V (Đang làm) | V + 了 (Đã hoàn thành) | V + 过 (Đã từng)",
                                "formula": "我正在学中文 • 我买了两本书 • 我去过上海",
                                "explanation_vi": "Tiếng Trung không chia động từ theo thì mà dùng trợ từ đặt trước/sau động từ để biểu thị trạng thái hành động.",
                            },
                            {
                                "rule_name": "Quy tắc CẤM trong phủ định quá khứ: 没(有) + V (KHÔNG có 了)",
                                "formula": "我没去 (Đúng)  ≠  我没去了 (Sai!)  |  我没去过北京 (Giữ 过)",
                                "explanation_vi": "Khi phủ định hành động chưa xảy ra bằng 没/没有, phải bỏ 了 đi; nhưng với 过 (trải nghiệm) thì vẫn giữ 过.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper HSK 1–2: Trợ từ 正在 / 了 / 过 (Pass >= 80%)",
            exercise_instr="Hoàn thành bài kiểm tra trợ từ thời thái để mở khóa HSK 3.0 Cấp 2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_mei_le_conflict",
                    "points": 50.0,
                    "question": "Câu phủ định nào đúng cho ý 'Hôm qua tôi chưa ăn cơm tối'?",
                    "options": ["昨天我没吃晚饭。", "昨天我没吃了晚饭。", "昨天我不吃晚饭了。", "昨天我没有晚饭吃了。"],
                    "correct_answer": "昨天我没吃晚饭。",
                    "explanation_vi": "Phủ định quá khứ dùng 没 + Động từ và tuyệt đối không dùng 了.",
                },
                {
                    "skill_tag": "zh_mei_le_conflict",
                    "points": 50.0,
                    "question": "Chọn câu diễn đạt đúng ý 'Tôi chưa từng đến Bắc Kinh':",
                    "options": ["我没去过北京。", "我不去过北京。", "我没去了北京。", "我没北京去过。"],
                    "correct_answer": "我没去过北京。",
                    "explanation_vi": "Phủ định trải nghiệm dùng 没 + V + 过.",
                },
            ],
        ):
            added += 1

    # 2. HSK3-L2 (HSK 2.0 Cấp 2–3): Unit 2
    if "HSK3-L2" in levels:
        u2 = await _upsert_course(
            db,
            levels["HSK3-L2"].id,
            "zh-hsk3-band2-unit-1-ba-bei-bi-de",
            "Unit 2 (HSK 3.0 Cấp 2 ↔ HSK 2.0 Cấp 3): Câu chữ 比, Bổ ngữ 得, Câu chữ 把/被 & 才/就",
            "Làm chủ 6 cấu trúc ngữ pháp xương sống quyết định điểm đọc–viết–nói HSK 3 & HSKK Sơ cấp.",
            1,
            80,
        )
        if await _add_lesson_if_missing(
            db,
            u2.id,
            slug="zh-hsk3-b2-u1-l1-bi-comparison-and-de-complement",
            title="Lesson 2.1: Câu so sánh chữ 比 (比…得多) & Bổ ngữ trình độ 得",
            summary="Thành thạo câu so sánh tự nhiên và cách khen/đánh giá mức độ hành động ('说得很流利') không mắc lỗi kẹp tân ngữ.",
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
                                "formula": "A + 比 + B + Adj + 得多 / 多了 / 一点儿  (VD: 坐地铁比开车快得多)",
                                "explanation_vi": "Nếu muốn nói hơn rất nhiều, đặt 得多/多了 ở sau tính từ; không bao giờ nói '比开车很快'.",
                            },
                            {
                                "rule_name": "2. Bổ ngữ trình độ 得 khi động từ có tân ngữ",
                                "formula": "S + O + V + 得 + 很 + Adj  HOẶC  S + V + O + V + 得 + 很 + Adj",
                                "explanation_vi": "Ví dụ: '你汉语说得很流利' hoặc '你说汉语说得很流利' (không nói '你说得很流利汉语').",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Câu chữ 比 & Bổ ngữ 得",
            exercise_instr="Chọn đáp án chuẩn ngữ pháp HSK 3.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_bi_comparison",
                    "points": 50.0,
                    "question": "Câu so sánh nào chuẩn ngữ pháp: 'Hôm nay lạnh hơn hôm qua nhiều'?",
                    "options": ["今天比昨天冷得多。", "今天比昨天很冷。", "今天比昨天非常冷。", "今天冷比昨天得多。"],
                    "correct_answer": "今天比昨天冷得多。",
                    "explanation_vi": "Sau 比 không dùng 很/非常; dùng 得多 sau tính từ 冷.",
                },
                {
                    "skill_tag": "zh_de_particles",
                    "points": 50.0,
                    "question": "Chọn câu chuẩn cho ý 'Anh ấy viết chữ Hán rất đẹp':",
                    "options": ["他汉字写得很漂亮。", "他写得很漂亮汉字。", "他汉字写的很漂亮。", "他写汉字很漂亮。"],
                    "correct_answer": "他汉字写得很漂亮。",
                    "explanation_vi": "Đưa tân ngữ 汉字 lên trước động từ 写 và dùng trợ từ 得.",
                },
            ],
        ):
            added += 1

        if await _add_lesson_if_missing(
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
                                "formula": "昨天又下雨了 (đã xảy ra)  ≠  请再说一遍 (tương lai)  |  每天坚持才能提高 (才) ≠ 早上六点就出发 (就)",
                                "explanation_vi": "Đây là 2 cặp phó từ xuất hiện liên tục trong đề HSK 3–4 và HSK 3.0.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Gatekeeper HSK 3.0 Cấp 2 (HSK 2.0 Cấp 3)",
            exercise_instr="Đạt >= 80% để hoàn thành chặng HSK 3.0 Cấp 2.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_ba_sentence_structure",
                    "points": 50.0,
                    "question": "Câu nào đặt đúng vị trí phủ định trong câu chữ 把?",
                    "options": ["我还没把作业写完。", "我把作业还没写完。", "我还没写完把作业。", "我把还没作业写完。"],
                    "correct_answer": "我还没把作业写完。",
                    "explanation_vi": "Phó từ phủ định 还没 đứng trước 把.",
                },
                {
                    "skill_tag": "zh_you_vs_zai",
                    "points": 50.0,
                    "question": "Chọn phó từ đúng: 'Bài hát này hay quá, ngày mai tôi muốn nghe thêm một lần nữa' -> 明天我想___听一遍。",
                    "options": ["再 (zài)", "又 (yòu)", "才 (cái)", "刚 (gāng)"],
                    "correct_answer": "再 (zài)",
                    "explanation_vi": "Lặp lại trong tương lai ('明天') bắt buộc dùng 再.",
                },
            ],
        ):
            added += 1

    # 3. HSK3-L3 (HSK 2.0 Cấp 4 & HSKK Sơ–Trung cấp): Unit 3
    if "HSK3-L3" in levels:
        u3 = await _upsert_course(
            db,
            levels["HSK3-L3"].id,
            "zh-hsk3-band3-unit-1-hsk4-connectors-hskk",
            "Unit 3 (HSK 3.0 Cấp 3 ↔ HSK 2.0 Cấp 4 & HSKK): Liên từ Cặp, Bổ ngữ Khả năng & Xếp đoạn ABC",
            "Hoàn thiện toàn bộ cấu trúc liên từ phức HSK 4, bổ ngữ khả năng và kỹ thuật xử lý đề HSK 4 + HSKK.",
            1,
            90,
        )
        if await _add_lesson_if_missing(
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
                                "rule_name": "既然…就… (Đã… thì…) | 尽管…但是… (Mặc dù… nhưng…)",
                                "formula": "既然决定了，就别后悔 • 尽管很远，但是风景很美",
                                "explanation_vi": "既然 dựa trên sự thật đã rồi để đưa lời khuyên; 尽管 tương phản thực tế (trang trọng hơn 虽然).",
                            },
                            {
                                "rule_name": "连…都/也… (Ngay cả… cũng…) | 不是…而是… (Không phải… mà là…)",
                                "formula": "忙得连午饭都来不及吃 • 靠的不是运气，而是坚持",
                                "explanation_vi": "Cực kỳ hiệu quả cho cả bài đọc HSK 4 lẫn bài nói HSKK Trung cấp.",
                            },
                        ]
                    },
                }
            ],
            exercise_title="Thực hành Liên từ HSK 4",
            exercise_instr="Chọn cặp liên từ chuẩn ngữ nghĩa và ngữ cảnh.",
            skill_focus="grammar",
            questions=[
                {
                    "skill_tag": "zh_hsk4_conjunctions",
                    "points": 50.0,
                    "question": "___已经报名了HSK四级，___应该每天坚持复习。",
                    "options": ["既然 …… 就 ……", "即使 …… 也 ……", "无论 …… 都 ……", "连 …… 都 ……"],
                    "correct_answer": "既然 …… 就 ……",
                    "explanation_vi": "Dựa vào sự thật đã đăng ký thi để suy ra hành động nên làm → 既然…就….",
                },
                {
                    "skill_tag": "zh_bushi_ershi_structure",
                    "points": 50.0,
                    "question": "学好外语靠的___天赋，___日积月累的练习。",
                    "options": ["不是 …… 而是 ……", "虽然 …… 但是 ……", "因为 …… 所以 ……", "只要 …… 就 ……"],
                    "correct_answer": "不是 …… 而是 ……",
                    "explanation_vi": "Phủ định yếu tố đầu và khẳng định yếu tố sau → 不是…而是….",
                },
            ],
        ):
            added += 1

        if await _add_lesson_if_missing(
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
                                "formula": "看得懂 / 看不懂 • 听得清 / 听不清 • 来得及 / 来不及",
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
            exercise_title="Gatekeeper HSK 4 & HSKK Sơ–Trung cấp",
            exercise_instr="Đạt >= 80% để hoàn thành Giai đoạn Sơ cấp HSK 3.0 (tương đương HSK 4).",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_potential_complement",
                    "points": 50.0,
                    "question": "Dạng phủ định chuẩn của '听得清楚' (nghe rõ được) là gì?",
                    "options": ["听不清楚", "不听得清楚", "听得不清楚", "没听得清楚"],
                    "correct_answer": "听不清楚",
                    "explanation_vi": "Đổi 得 thành 不 ngay giữa động từ và bổ ngữ: 听不清楚.",
                },
                {
                    "skill_tag": "zh_hsk4_abc_ordering",
                    "points": 50.0,
                    "question": "Trong bài xếp đoạn ABC (排列顺序), câu bắt đầu bằng '因此 / 所以 / 总之' thường nằm ở vị trí nào?",
                    "options": ["Câu cuối cùng (chốt kết luận)", "Câu đầu tiên mở đoạn", "Luôn đứng trước câu có 因为", "Không bao giờ dùng trong HSK 4"],
                    "correct_answer": "Câu cuối cùng (chốt kết luận)",
                    "explanation_vi": "因此 / 所以 / 总之 mang chức năng kết luận cho toàn đoạn nên nằm cuối.",
                },
            ],
        ):
            added += 1

    # 4. HSK3-L4-L6 (HSK 2.0 Cấp 5–6 & HSKK Trung cấp): Unit 4
    if "HSK3-L4-L6" in levels:
        u4 = await _upsert_course(
            db,
            levels["HSK3-L4-L6"].id,
            "zh-hsk3-band4-6-unit-1-hsk56-synonyms-bingju",
            "Unit 4 (HSK 3.0 Cấp 4–6 ↔ HSK 2.0 Cấp 5–6): Cận nghĩa, Thành ngữ 成语 & Tìm Câu Sai 病句",
            "Chinh phục từ vựng báo chí/học thuật (3.245 → 5.456 từ), thành ngữ 4 chữ và dạng 病句 khó nhất của HSK 6.",
            1,
            100,
        )
        if await _add_lesson_if_missing(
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
            exercise_title="Thực hành Cận Nghĩa & Thành Ngữ HSK 5",
            exercise_instr="Chọn từ cận nghĩa và thành ngữ chuẩn sắc thái.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk5_synonyms",
                    "points": 50.0,
                    "question": "我平时很少喝奶茶，周末才___喝一杯。",
                    "options": ["偶尔 (thỉnh thoảng)", "偶然 (tình cờ)", "必然 (tất nhiên)", "忽然 (đột nhiên)"],
                    "correct_answer": "偶尔 (thỉnh thoảng)",
                    "explanation_vi": "Chỉ tần suất ít → 偶尔.",
                },
                {
                    "skill_tag": "zh_hsk5_chengyu_idioms",
                    "points": 50.0,
                    "question": "Thành ngữ nào mang nghĩa 'tuần tự từng bước tiến lên'?",
                    "options": ["循序渐进", "半途而废", "画蛇添足", "自相矛盾"],
                    "correct_answer": "循序渐进",
                    "explanation_vi": "循序渐进 (Tuần tự tiệm tiến) = từng bước theo trình tự.",
                },
            ],
        ):
            added += 1

        if await _add_lesson_if_missing(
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
            exercise_title="Gatekeeper HSK 5–6: Chẩn đoán 病句 (Pass >= 80%)",
            exercise_instr="Tìm câu mắc lỗi 语病 chuẩn đề thi thật HSK 6.",
            skill_focus="reading",
            questions=[
                {
                    "skill_tag": "zh_hsk6_bingju_missing_subject",
                    "points": 50.0,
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
                    "points": 50.0,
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
            ],
        ):
            added += 1

    # 5. HSK3-L7-L9 (HSK 3.0 Cao cấp 7–9 & HSKK Cao cấp): Unit 5
    if "HSK3-L7-L9" in levels:
        u5 = await _upsert_course(
            db,
            levels["HSK3-L7-L9"].id,
            "zh-hsk3-band7-9-unit-1-academic-bct-interpretation",
            "Unit 5 (HSK 3.0 Cao Cấp Band 7–9 & HSKK Cao Cấp): Học thuật, Thương mại BCT & Biên phiên dịch",
            "Đỉnh cao 11.092 từ vựng HSK 3.0: văn phong học thuật, đàm phán thương mại BCT, dịch thuật song ngữ và biện luận HSKK Cao cấp.",
            1,
            60,
        )
        if await _add_lesson_if_missing(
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
            exercise_title="Gatekeeper HSK 3.0 Band 7–9 & HSKK Cao cấp",
            exercise_instr="Hoàn thành bài kiểm tra cấp độ chuyên gia HSK 7–9.",
            skill_focus="speaking",
            questions=[
                {
                    "skill_tag": "zh_hsk6_reading_main_idea",
                    "points": 50.0,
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
                    "points": 50.0,
                    "question": "Cụm từ thương mại nào diễn đạt đúng 'hai bên cùng có lợi và đạt được đồng thuận'?",
                    "options": ["互利共赢、达成共识", "半途而废、画蛇添足", "马马虎虎、无所谓", "不知所措、一塌糊涂"],
                    "correct_answer": "互利共赢、达成共识",
                    "explanation_vi": "互利共赢 (hỗ lợi cộng doanh) + 达成共识 (đạt thành cộng thức) là cặp từ chuẩn mực trong đàm phán BCT/HSK 7–9.",
                },
            ],
        ):
            added += 1

    if added > 0:
        await db.commit()
        logger.info("Populated %d extended HSK 1–9 roadmap lessons.", added)
    return added
