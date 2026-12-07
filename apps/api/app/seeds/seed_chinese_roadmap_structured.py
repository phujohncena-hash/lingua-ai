import logging
from typing import Any

from sqlalchemy import func, select, update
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
from app.models.progress import LearningProgress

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
        existing.title = title
        existing.description = description
        existing.order_index = order_index
        existing.estimated_minutes = estimated_minutes
        existing.is_gatekeeper_required = True
        return existing

    course = Course(
        level_id=level_id,
        slug=slug,
        title=title,
        description=description,
        order_index=order_index,
        is_gatekeeper_required=True,
        estimated_minutes=estimated_minutes,
    )
    db.add(course)
    await db.flush()
    return course


async def _create_or_update_lesson_spec(
    db: AsyncSession,
    course: Course,
    level_id,
    spec: dict[str, Any],
    temp_order_index: int,
) -> Lesson:
    """Create missing lesson with contents/exercise/questions, or update metadata of existing lesson."""
    slug = spec["slug"]
    existing = (
        await db.execute(select(Lesson).where(Lesson.slug == slug))
    ).scalar_one_or_none()

    if existing:
        old_course_id = existing.course_id
        existing.course_id = course.id
        existing.order_index = temp_order_index
        existing.title = spec["title"]
        existing.summary = spec["summary"]
        existing.lesson_type = spec["lesson_type"]
        existing.estimated_minutes = spec["estimated_minutes"]
        existing.is_gatekeeper = spec["is_gatekeeper"]
        existing.xp_reward = spec["xp_reward"]
        if spec.get("skill_tags"):
            existing.skill_tags = spec["skill_tags"]

        if old_course_id != course.id:
            await db.execute(
                update(LearningProgress)
                .where(LearningProgress.lesson_id == existing.id)
                .values(course_id=course.id, level_id=level_id)
            )

        # Keep exercise_type aligned with gatekeeper role
        ex = (
            await db.execute(
                select(Exercise)
                .where(Exercise.lesson_id == existing.id)
                .order_by(Exercise.id.asc())
            )
        ).scalars().first()
        if ex:
            ex.exercise_type = "unit_gatekeeper" if spec["is_gatekeeper"] else "practice"
            if spec.get("exercise_title"):
                ex.title = spec["exercise_title"]
            if spec.get("exercise_instr"):
                ex.instructions_vi = spec["exercise_instr"]
        return existing

    lesson = Lesson(
        course_id=course.id,
        slug=slug,
        title=spec["title"],
        summary=spec["summary"],
        lesson_type=spec["lesson_type"],
        order_index=temp_order_index,
        estimated_minutes=spec["estimated_minutes"],
        passing_threshold=80,
        is_gatekeeper=spec["is_gatekeeper"],
        xp_reward=spec["xp_reward"],
        skill_tags=spec.get("skill_tags", ["zh_word_order_svo"]),
    )
    db.add(lesson)
    await db.flush()

    for idx, block in enumerate(spec.get("contents", []), start=1):
        db.add(
            LessonContent(
                lesson_id=lesson.id,
                order_index=idx,
                title=block["title"],
                content_type=block["content_type"],
                body_json=block["body_json"],
            )
        )

    questions = spec.get("questions", [])
    ex = Exercise(
        lesson_id=lesson.id,
        title=spec.get("exercise_title", f"Kiểm tra: {spec['title']}"),
        instructions_vi=spec.get(
            "exercise_instr",
            "Đạt từ 80% trở lên để hoàn thành và mở khóa bước tiếp theo trên lộ trình.",
        ),
        exercise_type="unit_gatekeeper" if spec["is_gatekeeper"] else "practice",
        skill_focus=spec.get("skill_focus", "grammar"),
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
    return lesson


def _build_structured_units_blueprint() -> list[dict[str, Any]]:
    """
    12 Units (Chặng 1 -> Chặng 12) across 6 official stages (PINYIN -> HSK 3.0 Band 7-9).
    Strict motivating cadence: EVERY unit has 3 Lessons + 1 Milestone Checkpoint Test (48 total).
    Grounded in HSK Standard Course 1-4, HSK 3.0 Official Syllabus (krmanik/HSK-3.0,
    drkameleon/complete-hsk-vocabulary, joelypoley/hsk_standard_course_vocab) & Chinese Grammar Wiki.
    """
    return [
        # ======================================================================
        # CHẶNG 1: PINYIN UNIT 1 (Bài 1–3 + Kiểm tra Chặng 1)
        # ======================================================================
        {
            "level_code": "PINYIN",
            "course_slug": "zh-pinyin-unit-1-tones-and-sandhi",
            "course_title": "Chặng 1: Nền tảng Pinyin, 4 Thanh điệu, Biến điệu & Chào hỏi Nhập môn",
            "course_desc": "Làm chủ hệ thống ngữ âm Bắc Kinh chuẩn HSK Standard Course 1 (Bài 1–2): thanh mẫu, vận mẫu, biến điệu bắt buộc và hội thoại chào hỏi đầu tiên.",
            "course_order": 1,
            "estimated_minutes": 85,
            "lessons": [
                {
                    "slug": "zh-pinyin-u1-l1-initials-and-tone-sandhi",
                    "title": "Bài 1: 4 Thanh điệu, Thanh mẫu z/c/s vs zh/ch/sh & Biến điệu (3+3, 一, 不)",
                    "summary": "Phân biệt chuẩn vị trí đặt lưỡi giữa nhóm đầu lưỡi thẳng và quặt lưỡi, thực hành biến điệu thanh 3 (你好 ní hǎo) cùng biến điệu của 一 và 不.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 60,
                    "skill_tags": ["zh_pinyin_initials_zh_ch_sh", "zh_tone_3_sandhi", "zh_yi_bu_sandhi"],
                    "exercise_title": "Luyện tập Bài 1: Thanh mẫu & Biến điệu cơ bản (Đạt >= 80%)",
                    "exercise_instr": "Hoàn thành 3 câu trắc nghiệm nhanh để mở khóa Bài 2.",
                },
                {
                    "slug": "zh-pinyin-u1-l2-finals-u-umlaut-neutral-tone",
                    "title": "Bài 2: Vận mẫu khó (ü với j/q/x/y), Âm mũi -n/-ng & Quy tắc đánh dấu thanh",
                    "summary": "Nắm trọn quy tắc bỏ 2 chấm của ü sau j/q/x/y, phân biệt âm mũi trước -n và mũi sau -ng, và mẹo đánh dấu thanh điệu không bao giờ sai.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 70,
                    "skill_tags": ["zh_pinyin_finals_u", "zh_tone_3_sandhi", "zh_yi_bu_sandhi"],
                    "exercise_title": "Luyện tập Bài 2: Vận mẫu ü, Âm mũi & Đánh dấu thanh (Đạt >= 80%)",
                    "exercise_instr": "Hoàn thành bài luyện tập để tiến tới Bài 3.",
                },
                {
                    "slug": "zh-pinyin-u1-l3-greetings-polite-expressions",
                    "title": "Bài 3: Chào hỏi & Phép lịch sự đầu tiên (你好 / 谢谢 / 对不起 / 再见) & Thanh nhẹ",
                    "summary": "Áp dụng ngay Pinyin vào 4 câu giao tiếp vàng theo HSK Standard Course 1 (Bài 1–2): chào hỏi kính ngữ 您好, cảm ơn 谢谢, xin lỗi 对不起 và tạm biệt 再见.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 70,
                    "skill_tags": ["zh_tone_3_sandhi", "zh_pinyin_finals_u"],
                    "skill_focus": "speaking",
                    "contents": [
                        {
                            "title": "Hội thoại Mẫu HSK 1 (Bài 1–2): Chào hỏi, Cảm ơn & Xin lỗi",
                            "content_type": "dialogue",
                            "body_json": {
                                "lines": [
                                    {
                                        "speaker": "A (Học viên)",
                                        "text": "您好！老师好！",
                                        "phonetic": "Nín hǎo! Lǎoshī hǎo!",
                                        "vi": "Chào ngài ạ! Em chào cô/thầy ạ!",
                                    },
                                    {
                                        "speaker": "B (Giáo viên)",
                                        "text": "你好！请问，你叫什么名字？",
                                        "phonetic": "Nǐ hǎo! Qǐngwèn, nǐ jiào shénme míngzi?",
                                        "vi": "Chào em! Xin hỏi em tên là gì?",
                                    },
                                    {
                                        "speaker": "A (Học viên)",
                                        "text": "谢谢老师！对不起，我来晚了。",
                                        "phonetic": "Xièxie lǎoshī! Duìbuqǐ, wǒ lái wǎn le.",
                                        "vi": "Cảm ơn cô ạ! Xin lỗi cô, em đến muộn rồi.",
                                    },
                                    {
                                        "speaker": "B (Giáo viên)",
                                        "text": "没关系！请坐。明天见，再见！",
                                        "phonetic": "Méi guānxi! Qǐng zuò. Míngtiān jiàn, zàijiàn!",
                                        "vi": "Không sao đâu! Mời ngồi. Hẹn gặp ngày mai, tạm biệt!",
                                    },
                                ]
                            },
                        },
                        {
                            "title": "4 Cặp Giao tiếp Phản xạ Bắt buộc & Cách đọc Thanh nhẹ",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. 你好 (nǐ hǎo) vs 您好 (nín hǎo)",
                                        "formula": "你好 (ní hǎo — bạn bè, đồng trang lứa) | 您好 (nín hǎo — người lớn tuổi, thầy cô, cấp trên)",
                                        "explanation_vi": "Chữ 您 có bộ Tâm (心) ở dưới chữ 你, thể hiện sự tôn trọng từ trái tim. Không dùng '您们'.",
                                    },
                                    {
                                        "rule_name": "2. Cảm ơn & Đáp lại: 谢谢 (xièxie) → 不客气 (bú kèqi)",
                                        "formula": "谢谢你 (Xièxie nǐ) ↔ 不客气 (Bú kèqi — Đừng khách sáo) / 不用谢 (Bú yòng xiè)",
                                        "explanation_vi": "Âm thứ hai của 谢谢 và âm cuối của 不客气 đều đọc thanh nhẹ, ngắn và thả lỏng. Lưu ý 不 đứng trước 客 (thanh 4) đọc biến điệu thành bú.",
                                    },
                                    {
                                        "rule_name": "3. Xin lỗi & Đáp lại: 对不起 (duìbuqǐ) → 没关系 (méi guānxi)",
                                        "formula": "对不起 (Duìbuqǐ — Xin lỗi) ↔ 没关系 (Méi guānxi — Không sao đâu)",
                                        "explanation_vi": "Tuyệt đối không dùng 不客气 để đáp lại 对不起! Cảm ơn đi với 不客气, còn Xin lỗi luôn đi với 没关系.",
                                    },
                                ]
                            },
                        },
                    ],
                    "exercise_title": "Luyện tập Bài 3: Phản xạ Chào hỏi & Phép lịch sự",
                    "exercise_instr": "Chọn cách đáp lại và phát âm chuẩn cho từng tình huống giao tiếp.",
                    "questions": [
                        {
                            "skill_tag": "zh_tone_3_sandhi",
                            "question": "Khi ai đó nói '对不起 (Duìbuqǐ — Xin lỗi)' với bạn, câu đáp lại chuẩn xác nhất là gì?",
                            "options": [
                                "没关系 (Méi guānxi — Không sao đâu)",
                                "不客气 (Bú kèqi — Không có gì)",
                                "再见 (Zàijiàn — Tạm biệt)",
                                "谢谢你 (Xièxie nǐ — Cảm ơn bạn)",
                            ],
                            "correct_answer": "没关系 (Méi guānxi — Không sao đâu)",
                            "explanation_vi": "Cặp phản xạ chuẩn: 对不起 ↔ 没关系; còn 谢谢 ↔ 不客气.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_yi_bu_sandhi",
                            "question": "Trong cụm đáp lại lời cảm ơn '不客气 (Đừng khách sáo)', chữ '不' phát âm thực tế theo thanh nào?",
                            "options": [
                                "bú (Thanh 2: bú kèqi)",
                                "bù (Thanh 4: bù kèqi)",
                                "bǔ (Thanh 3: bǔ kèqi)",
                                "bū (Thanh 1: bū kèqi)",
                            ],
                            "correct_answer": "bú (Thanh 2: bú kèqi)",
                            "explanation_vi": "Chữ 客 (kè) mang Thanh 4 nên 不 đứng trước biến điệu thành Thanh 2 (bú kèqi).",
                            "mistake_type": "tone",
                        },
                        {
                            "skill_tag": "zh_pinyin_finals_u",
                            "question": "Khi chào thầy giáo hoặc người lớn tuổi một cách trang trọng, ta nên dùng câu nào?",
                            "options": ["您好！(Nín hǎo!)", "你很好！(Nǐ hěn hǎo!)", "没关系！(Méi guānxi!)", "不客气！(Bú kèqi!)"],
                            "correct_answer": "您好！(Nín hǎo!)",
                            "explanation_vi": "您 (nín) là đại từ ngôi thứ hai số ít mang sắc thái kính trọng.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_pinyin_finals_u",
                            "question": "Từ nào sau đây có âm tiết thứ hai đọc bằng Thanh nhẹ (轻声)?",
                            "options": [
                                "谢谢 (xièxie) và 名字 (míngzi)",
                                "再见 (zàijiàn) và 老师 (lǎoshī)",
                                "中国 (Zhōngguó) và 汉语 (Hànyǔ)",
                                "明天 (míngtiān) và 学习 (xuéxí)",
                            ],
                            "correct_answer": "谢谢 (xièxie) và 名字 (míngzi)",
                            "explanation_vi": "Âm tiết lặp lại trong 谢谢 (xièxie) và hậu tố danh từ 子 trong 名字 (míngzi) đều đọc thanh nhẹ.",
                            "mistake_type": "tone",
                        },
                    ],
                },
                {
                    "slug": "zh-pinyin-u1-checkpoint-1",
                    "title": "Kiểm tra Chặng 1: Tổng hợp Ngữ âm Pinyin, Biến điệu & Chào hỏi",
                    "summary": "Bài kiểm tra định kỳ sau 3 bài nhập môn (Bài 1–3). Đạt >= 80% để nhận huy hiệu Chặng 1 và mở khóa Giai đoạn HSK 3.0 Cấp 1!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 120,
                    "skill_tags": ["zh_pinyin_initials_zh_ch_sh", "zh_tone_3_sandhi", "zh_yi_bu_sandhi", "zh_pinyin_finals_u"],
                    "skill_focus": "speaking",
                    "contents": [
                        {
                            "title": "Bảng Tổng kết Chặng 1 (Trước khi vào Bài Kiểm Tra)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "Trọng tâm Bài 1: Nhóm âm z/c/s vs zh/ch/sh & Biến điệu",
                                        "formula": "3+3 → 2+3 (你好 ní hǎo) • 不 + Thanh 4 → bú (不是, 不客气) • 一 + Thanh 4 → yí (一个), 一 + Thanh 1/2/3 → yì (一天)",
                                        "explanation_vi": "Đọc kỹ thanh điệu của âm tiết ĐỨNG SAU để quyết định biến điệu của 不 và 一.",
                                    },
                                    {
                                        "rule_name": "Trọng tâm Bài 2 & 3: Quy tắc ü, Đánh dấu thanh & Chào hỏi",
                                        "formula": "j/q/x/y + ü bỏ 2 chấm (qu, xu, yu) • n/l + ü giữ 2 chấm (nǚ, lǚ) • iu/ui đánh dấu chữ sau • 对不起 ↔ 没关系 • 谢谢 ↔ 不客气",
                                        "explanation_vi": "Đạt từ 80% (tối thiểu 5/6 câu đúng) để chính thức hoàn thành Chặng 1 và mở khóa Chặng 2 (HSK 1)!",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 1: Toàn tập Pinyin & Chào hỏi (Pass >= 80%)",
                    "exercise_instr": "Tổng hợp 6 câu hỏi bao phủ toàn bộ Bài 1, Bài 2 và Bài 3. Đạt >= 80% để mở khóa Chặng 2 (HSK 3.0 Cấp 1).",
                    "questions": [
                        {
                            "skill_tag": "zh_pinyin_initials_zh_ch_sh",
                            "question": "Cặp từ nào đối lập chính xác giữa âm đầu lưỡi thẳng (s) và âm quặt lưỡi (sh)?",
                            "options": [
                                "四 (sì — số 4) vs 十 (shí — số 10)",
                                "妈 (mā — mẹ) vs 马 (mǎ — ngựa)",
                                "去 (qù — đi) vs 吃 (chī — ăn)",
                                "你 (nǐ — bạn) vs 好 (hǎo — tốt)",
                            ],
                            "correct_answer": "四 (sì — số 4) vs 十 (shí — số 10)",
                            "explanation_vi": "四 (sì) dùng âm thẳng s; 十 (shí) dùng âm quặt lưỡi sh.",
                            "mistake_type": "pronunciation",
                        },
                        {
                            "skill_tag": "zh_tone_3_sandhi",
                            "question": "Cụm từ '我也很好 (Wǒ yě hěn hǎo — Tôi cũng rất khỏe)' có 4 thanh 3 liên tiếp. Cách ngắt nhịp biến điệu tự nhiên nhất là:",
                            "options": [
                                "wó yě / hén hǎo (ngắt 2+2: thanh 2+3 / thanh 2+3)",
                                "wǒ yě hěn hǎo (giữ nguyên cả 4 thanh 3 trầm)",
                                "wò yè hèn hào (đọc hết sang thanh 4)",
                                "wō yē hēn hāo (đọc hết sang thanh 1)",
                            ],
                            "correct_answer": "wó yě / hén hǎo (ngắt 2+2: thanh 2+3 / thanh 2+3)",
                            "explanation_vi": "Chia cụm 2+2 theo ngữ nghĩa (我也 + 很好), mỗi cặp 3+3 biến thành 2+3 → wó yě hén hǎo.",
                            "mistake_type": "tone",
                        },
                        {
                            "skill_tag": "zh_yi_bu_sandhi",
                            "question": "Chọn cách đọc biến điệu ĐÚNG cho cả hai cụm '一个 (một cái)' và '一本书 (một quyển sách)':",
                            "options": [
                                "yí gè (thanh 2) và yì běn shū (thanh 4)",
                                "yì gè (thanh 4) và yí běn shū (thanh 2)",
                                "yī gè và yī běn shū (giữ nguyên thanh 1)",
                                "yǐ gè và yǐ běn shū",
                            ],
                            "correct_answer": "yí gè (thanh 2) và yì běn shū (thanh 4)",
                            "explanation_vi": "个 vốn là thanh 4 (gè) nên 一 biến thành yí; 本 là thanh 3 nên 一 biến thành yì.",
                            "mistake_type": "tone",
                        },
                        {
                            "skill_tag": "zh_pinyin_finals_u",
                            "question": "Cách viết Pinyin nào ĐÚNG chuẩn chính tả cho hai từ 'du lịch (旅游)' và 'học tập (学习)'?",
                            "options": [
                                "lǚyóu và xuéxí",
                                "lǔyóu và xüéxí",
                                "lǚyóu và xüéxí",
                                "lǔyóu và xuéxí",
                            ],
                            "correct_answer": "lǚyóu và xuéxí",
                            "explanation_vi": "Sau l giữ hai chấm (lǚ); sau x bắt buộc bỏ hai chấm (xué).",
                            "mistake_type": "pronunciation",
                        },
                        {
                            "skill_tag": "zh_pinyin_finals_u",
                            "question": "Trong 4 cách đánh dấu thanh Pinyin sau, cách nào ĐÚNG 100%?",
                            "options": [
                                "duìbuqǐ (对不起) và liù (六)",
                                "dùibuqǐ và líu",
                                "duìbuqí và liú",
                                "dùibùqǐ và lìu",
                            ],
                            "correct_answer": "duìbuqǐ (对不起) và liù (六)",
                            "explanation_vi": "Quy tắc 'ui, iu đánh dấu nguyên âm sau': duì, liù; chữ 不 trong 对不起 đọc thanh nhẹ.",
                            "mistake_type": "pronunciation",
                        },
                        {
                            "skill_tag": "zh_tone_3_sandhi",
                            "question": "Chọn cặp hội thoại ĐÚNG ngữ cảnh giao tiếp tiếng Trung:",
                            "options": [
                                "A: 谢谢你的帮助！ → B: 不客气！",
                                "A: 对不起！ → B: 不客气！",
                                "A: 谢谢！ → B: 没关系！",
                                "A: 再见！ → B: 没关系！",
                            ],
                            "correct_answer": "A: 谢谢你的帮助！ → B: 不客气！",
                            "explanation_vi": "谢谢 đi với 不客气; 对不起 đi với 没关系.",
                            "mistake_type": "vocabulary",
                        },
                    ],
                },
            ],
        },
        # ======================================================================
        # CHẶNG 2: HSK3-L1 UNIT 1 (Bài 4–6 + Kiểm tra Chặng 2)
        # ======================================================================
        {
            "level_code": "HSK3-L1",
            "course_slug": "zh-hsk3-band1-unit-1-greetings-svo-hanzi",
            "course_title": "Chặng 2 (HSK 1): Giới thiệu Bản thân, Gia đình, Số đếm & Quy tắc Bút thuận",
            "course_desc": "HSK Standard Course 1 (Bài 3–6): Giới thiệu tên, quốc tịch, gia đình, nghề nghiệp, 7 quy tắc viết chữ Hán, phân biệt 二/两 và đặt câu hỏi cơ bản.",
            "course_order": 1,
            "estimated_minutes": 90,
            "lessons": [
                {
                    "slug": "zh-hsk3-b1-u1-l1-svo-measure-words-strokes",
                    "title": "Bài 4: Giới thiệu tên, Lượng từ cơ bản (个/本/口) & 7 Quy tắc Bút thuận Chữ Hán",
                    "summary": "Nắm vững mẫu câu giới thiệu cơ bản, trật tự câu SVO tiếng Trung, 4 lượng từ cốt lõi và 7 quy tắc viết chữ Hán chuẩn nét.",
                    "lesson_type": "vocabulary",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 75,
                    "skill_tags": ["zh_word_order_svo", "zh_measure_words", "zh_tone_3_sandhi"],
                    "exercise_title": "Luyện tập Bài 4: Trật tự câu SVO & Lượng từ (Đạt >= 80%)",
                    "exercise_instr": "Hoàn thành bài tập củng cố để mở khóa Bài 5.",
                },
                {
                    "slug": "zh-hsk3-b1-u1-l2-er-liang-adjectives-questions",
                    "title": "Bài 5: Số đếm, Tuổi tác (二 vs 两), Vị ngữ Tính từ (Bỏ 是) & Câu hỏi Chính phản",
                    "summary": "Khắc phục lỗi dịch từng từ từ tiếng Việt ('我是很高兴'), dùng chuẩn 二/两 trước lượng từ và đặt câu hỏi chính phản (V不V), 吗, 几 vs 多少.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 75,
                    "skill_tags": ["zh_er_vs_liang", "zh_shi_adjective_error", "zh_measure_words"],
                },
                {
                    "slug": "zh-hsk3-b1-u1-l3-family-jobs-de-possessive",
                    "title": "Bài 6: Gia đình, Nghề nghiệp, Trợ từ sở hữu 的 & Cấu trúc 在 + Địa điểm + Động từ",
                    "summary": "Học trọn chủ đề HSK 1 Bài 4–5–9: giới thiệu thành viên gia đình, nghề nghiệp (老师/医生/学生), lược bỏ 的 với người thân và nói nơi làm việc với 在.",
                    "lesson_type": "vocabulary",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 80,
                    "skill_tags": ["zh_word_order_svo", "zh_measure_words"],
                    "skill_focus": "vocabulary",
                    "contents": [
                        {
                            "title": "Hội thoại Mẫu HSK 1: Gia đình & Nghề nghiệp (她是我姐姐)",
                            "content_type": "dialogue",
                            "body_json": {
                                "lines": [
                                    {
                                        "speaker": "Minh (明)",
                                        "text": "你家有几口人？",
                                        "phonetic": "Nǐ jiā yǒu jǐ kǒu rén?",
                                        "vi": "Nhà bạn có mấy người?",
                                    },
                                    {
                                        "speaker": "Lan (兰)",
                                        "text": "我家有四口人：爸爸、妈妈、姐姐和我。",
                                        "phonetic": "Wǒ jiā yǒu sì kǒu rén: bàba, māma, jiějie hé wǒ.",
                                        "vi": "Nhà mình có 4 người: bố, mẹ, chị gái và mình.",
                                    },
                                    {
                                        "speaker": "Minh (明)",
                                        "text": "你姐姐在哪儿工作？",
                                        "phonetic": "Nǐ jiějie zài nǎr gōngzuò?",
                                        "vi": "Chị gái bạn làm việc ở đâu?",
                                    },
                                    {
                                        "speaker": "Lan (兰)",
                                        "text": "她是医生，她在医院工作。",
                                        "phonetic": "Tā shì yīshēng, tā zài yīyuàn gōngzuò.",
                                        "vi": "Chị ấy là bác sĩ, chị ấy làm việc ở bệnh viện.",
                                    },
                                ]
                            },
                        },
                        {
                            "title": "Ngữ pháp Cốt lõi: Sở hữu 的 & Trạng ngữ nơi chốn 在",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Trợ từ sở hữu 的 (de) — Khi nào được lược bỏ?",
                                        "formula": "Chủ sở hữu + 的 + Danh từ (我的汉语书) | Người thân mật thường bỏ 的: 我爸爸, 我家, 我朋友",
                                        "explanation_vi": "Khi danh từ sau là người thân trong gia đình hoặc nơi rất thân thuộc (家, 学校), người bản xứ thường bỏ 的 để câu tự nhiên hơn.",
                                    },
                                    {
                                        "rule_name": "2. Nói 'làm gì ở đâu': Chủ ngữ + 在 + Địa điểm + Động từ",
                                        "formula": "他在医院工作 (Đúng) ≠ 他工作在医院 (Sai!)",
                                        "explanation_vi": "Giới từ 在 + Địa điểm luôn đứng TRƯỚC động từ hành động (工作, 学习, 吃饭).",
                                    },
                                    {
                                        "rule_name": "3. Hỏi tuổi theo đối tượng: 几岁 vs 多大",
                                        "formula": "Trẻ em (<10 tuổi): 你女儿今年几岁了？ | Thanh niên/người lớn: 你今年多大了？",
                                        "explanation_vi": "Nói tuổi trực tiếp không cần 是: 她今年二十岁 (Cô ấy năm nay 20 tuổi).",
                                    },
                                ]
                            },
                        },
                    ],
                    "exercise_title": "Luyện tập Bài 6: Gia đình, Nghề nghiệp & Nơi làm việc",
                    "exercise_instr": "Hoàn thành 4 câu hỏi về cấu trúc 的, 在 + Địa điểm và hỏi tuổi.",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Dịch đúng ngữ pháp câu 'Con trai ông ấy làm việc ở bệnh viện':",
                            "options": [
                                "他儿子在医院工作。",
                                "他儿子工作在医院。",
                                "在医院他儿子是工作。",
                                "他工作在医院儿子。",
                            ],
                            "correct_answer": "他儿子在医院工作。",
                            "explanation_vi": "Trạng ngữ nơi chốn '在医院' phải đứng trước động từ '工作'.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_measure_words",
                            "question": "Khi hỏi tuổi một em bé 6 tuổi một cách tự nhiên, người Trung Quốc thường hỏi:",
                            "options": [
                                "你今年几岁了？",
                                "你今年多少钱？",
                                "你今年几号？",
                                "你今年几口岁？",
                            ],
                            "correct_answer": "你今年几岁了？",
                            "explanation_vi": "'几岁' dùng để hỏi tuổi trẻ nhỏ dưới 10 tuổi.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu nào dùng ĐÚNG trợ từ sở hữu 的 cho nghĩa 'Cô ấy là giáo viên tiếng Trung của tôi'?",
                            "options": [
                                "她是我的汉语老师。",
                                "她是汉语老师的我。",
                                "我的是她汉语老师。",
                                "她汉语老师是我的。",
                            ],
                            "correct_answer": "她是我的汉语老师。",
                            "explanation_vi": "Định ngữ sở hữu luôn đứng TRƯỚC danh từ trung tâm: 我的 + 汉语老师.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_shi_adjective_error",
                            "question": "Câu nào nói tuổi tự nhiên nhất cho nghĩa 'Em gái tôi năm nay 18 tuổi'?",
                            "options": [
                                "我妹妹今年十八岁。",
                                "我妹妹是今年十八岁。",
                                "我妹妹有十八岁。",
                                "我妹妹今年十八个岁。",
                            ],
                            "correct_answer": "我妹妹今年十八岁。",
                            "explanation_vi": "Chủ ngữ + 今年 + Số + 岁 (không thêm 是, không thêm 有, không thêm lượng từ 个 trước 岁).",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b1-u1-checkpoint-2",
                    "title": "Kiểm tra Chặng 2: Giới thiệu, Gia đình, Số đếm & Trật tự câu SVO",
                    "summary": "Bài kiểm tra tổng hợp Bài 4–6. Đạt >= 80% để hoàn tất Chặng 2 và mở khóa Chặng 3 (Thời gian, Mua sắm & Vị trí)!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 120,
                    "skill_tags": ["zh_word_order_svo", "zh_er_vs_liang", "zh_shi_adjective_error", "zh_measure_words"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "Ôn nhanh Kiến thức Chặng 2 (Bài 4 → Bài 6)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "4 Điểm cốt lõi sẽ kiểm tra trong Chặng 2",
                                        "formula": "1) S + Thời gian + 在 + Nơi chốn + V + O  |  2) S + 很 + Adj (bỏ 是)  |  3) 两 + Lượng từ ≠ 二 (số thứ tự/ngày)  |  4) Câu hỏi chính phản V不V không thêm 吗",
                                        "explanation_vi": "Hãy kiểm tra kỹ từng câu trả lời. Đạt >= 80% (5/6 câu) để mở khóa ngay Chặng 3!",
                                    }
                                ]
                            },
                        }
                    ],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 2: Nền tảng Giao tiếp & Ngữ pháp HSK 1 (Pass >= 80%)",
                    "exercise_instr": "Hoàn thành 6 câu kiểm tra tổng hợp Bài 4, 5, 6 để mở khóa Chặng 3.",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Sắp xếp câu đúng: 'Tôi ngày mai học tiếng Trung ở thư viện (图书馆)':",
                            "options": [
                                "我明天在图书馆学习汉语。",
                                "我学习汉语在图书馆明天。",
                                "我在图书馆明天学习汉语。",
                                "明天学习汉语我在图书馆。",
                            ],
                            "correct_answer": "我明天在图书馆学习汉语。",
                            "explanation_vi": "Thứ tự chuẩn: Chủ ngữ (我) + Thời gian (明天) + 在 + Địa điểm (在图书馆) + Động từ (学习) + Tân ngữ (汉语).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_shi_adjective_error",
                            "question": "Tìm câu ĐÚNG ngữ pháp tiếng Trung:",
                            "options": [
                                "今天天气很热，我们都很累。",
                                "今天天气是很热，我们都是很累。",
                                "今天很热天气，我们累都很。",
                                "今天天气热很，我是很累。",
                            ],
                            "correct_answer": "今天天气很热，我们都很累。",
                            "explanation_vi": "Vị ngữ tính từ dùng 很 + Adj (很热, 很累), không đặt 是 trước tính từ.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_er_vs_liang",
                            "question": "Điền cặp từ đúng cho câu: 'Nhà tôi có ___ người bạn Trung Quốc và hôm nay là ngày ___ tháng 12':",
                            "options": ["两 / 二", "二 / 两", "两 / 两", "二 / 二"],
                            "correct_answer": "两 / 二",
                            "explanation_vi": "Trước lượng từ 个 dùng 两 (两个朋友); ngày tháng dùng 二 (十二月二号).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_measure_words",
                            "question": "Chọn lượng từ phù hợp nhất cho cả hai danh từ: '一___书 (một quyển sách)' và '一___茶 (một cốc trà)':",
                            "options": ["本 / 杯", "口 / 本", "个 / 口", "杯 / 个"],
                            "correct_answer": "本 / 杯",
                            "explanation_vi": "本 dùng cho sách vở; 杯 dùng cho đồ uống đựng trong cốc/ly.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu hỏi nào KHÔNG bị thừa trợ từ nghi vấn?",
                            "options": [
                                "你去不去中国旅游？",
                                "你去不去中国旅游吗？",
                                "你叫什么名字吗？",
                                "你家有几口人吗？",
                            ],
                            "correct_answer": "你去不去中国旅游？",
                            "explanation_vi": "Câu hỏi chính phản (去不去) hoặc có đại từ nghi vấn (什么, 几) không bao giờ thêm 吗 ở cuối.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Chọn câu đúng để giới thiệu gia đình & nghề nghiệp:",
                            "options": [
                                "我爸爸是老师，他在大学工作。",
                                "我爸爸是老师，他工作在大学。",
                                "我爸爸老师，他在工作大学。",
                                "爸爸我的是老师，在大学工作他。",
                            ],
                            "correct_answer": "我爸爸是老师，他在大学工作。",
                            "explanation_vi": "Giới thiệu nghề nghiệp dùng 是 + Nghề; nơi làm việc dùng 在 + Địa điểm + 工作.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
            ],
        },
        # ======================================================================
        # CHẶNG 3: HSK3-L1 UNIT 2 (Bài 7–9 + Kiểm tra Chặng 3)
        # ======================================================================
        {
            "level_code": "HSK3-L1",
            "course_slug": "zh-hsk3-band1-unit-2-daily-life-location-modals",
            "course_title": "Chặng 3 (HSK 1–2): Thời gian, Mua sắm, Động từ Năng nguyện & Thời thái",
            "course_desc": "HSK Standard Course 1 (Bài 7–14): Nói giờ giấc, mua sắm mặc cả, gọi món ăn, thời tiết, động từ năng nguyện (会/能/可以) và trợ từ 正在/了/过.",
            "course_order": 2,
            "estimated_minutes": 90,
            "lessons": [
                {
                    "slug": "zh-hsk3-b1-u2-l1-time-dates-shopping",
                    "title": "Bài 7: Thời gian, Ngày tháng (年/月/日/星期), Tiền tệ & Giao tiếp Mua sắm",
                    "summary": "Nắm vững quy tắc sắp xếp thời gian từ LỚN ĐẾN NHỎ trong tiếng Trung, cách đọc giờ (点/分/刻/差) và mẫu câu mua sắm HSK 1–2.",
                    "lesson_type": "vocabulary",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 80,
                    "skill_tags": ["zh_word_order_svo", "zh_er_vs_liang", "zh_measure_words"],
                },
                {
                    "slug": "zh-hsk3-b1-u2-l2-weather-food-modals",
                    "title": "Bài 8: Gọi món Ăn uống, Thời tiết & Động từ Năng nguyện (想 / 会 / 能 / 可以)",
                    "summary": "HSK Standard Course 1 Bài 8, 10, 12: diễn đạt mong muốn (想), kỹ năng (会), xin phép (可以/能) và trò chuyện về thời tiết, đồ ăn uống.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 80,
                    "skill_tags": ["zh_word_order_svo", "zh_measure_words"],
                    "skill_focus": "speaking",
                    "contents": [
                        {
                            "title": "Hội thoại Mẫu HSK 1: Gọi đồ uống & Hỏi thời tiết",
                            "content_type": "dialogue",
                            "body_json": {
                                "lines": [
                                    {
                                        "speaker": "Khách (A)",
                                        "text": "请问，我能坐这儿吗？我想喝一杯热茶。",
                                        "phonetic": "Qǐngwèn, wǒ néng zuò zhèr ma? Wǒ xiǎng hē yì bēi rè chá.",
                                        "vi": "Xin hỏi tôi có thể ngồi đây không? Tôi muốn uống một cốc trà nóng.",
                                    },
                                    {
                                        "speaker": "Phục vụ (B)",
                                        "text": "可以，请坐！您想吃点儿什么吗？",
                                        "phonetic": "Kěyǐ, qǐng zuò! Nín xiǎng chī diǎnr shénme ma?",
                                        "vi": "Được ạ, mời ngồi! Ngài có muốn ăn chút gì không?",
                                    },
                                    {
                                        "speaker": "Khách (A)",
                                        "text": "我想吃米饭和中国菜。明天天气怎么样？",
                                        "phonetic": "Wǒ xiǎng chī mǐfàn hé Zhōngguó cài. Míngtiān tiānqì zěnmeyàng?",
                                        "vi": "Tôi muốn ăn cơm và món Trung Quốc. Thời tiết ngày mai thế nào?",
                                    },
                                    {
                                        "speaker": "Phục vụ (B)",
                                        "text": "明天不太冷，但是下午可能会下雨。",
                                        "phonetic": "Míngtiān bú tài lěng, dànshì xiàwǔ kěnéng huì xiàyǔ.",
                                        "vi": "Ngày mai không lạnh lắm, nhưng buổi chiều có khả năng sẽ mưa.",
                                    },
                                ]
                            },
                        },
                        {
                            "title": "Phân biệt 4 Động từ Năng nguyện & Mẫu câu Thời tiết (太…了)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. 想 (muốn) vs 会 (biết qua học tập / sẽ xảy ra)",
                                        "formula": "我想喝茶 (muốn) • 我会说汉语 (kỹ năng đã học) • 明天会下雨 (dự đoán sẽ xảy ra)",
                                        "explanation_vi": "Chữ 会 có 2 nghĩa cực quan trọng ở HSK 1: (1) kỹ năng học được, và (2) dự đoán khả năng xảy ra trong tương lai.",
                                    },
                                    {
                                        "rule_name": "2. 能 / 可以 (xin phép, cho phép) & Trả lời từ chối",
                                        "formula": "这儿可以坐吗？ → 可以 (Được) / 对不起，这儿不能坐 (Không được phép)",
                                        "explanation_vi": "Từ chối câu xin phép dùng 不能 hoặc 不可以, KHÔNG dùng 不会.",
                                    },
                                    {
                                        "rule_name": "3. Cấu trúc cảm thán 太 + Adj + 了 vs Phủ định 不太 + Adj",
                                        "formula": "今天太热了！(Quá nóng rồi!) | 明天不太冷 (Không lạnh lắm — KHÔNG có 了!)",
                                        "explanation_vi": "Nhớ cặp quy tắc: khẳng định 太…了 có 了, phủ định 不太 + Adj thì bỏ 了.",
                                    },
                                ]
                            },
                        },
                    ],
                    "exercise_title": "Luyện tập Bài 8: Ăn uống, Thời tiết & Động từ Năng nguyện",
                    "exercise_instr": "Chọn câu dùng đúng 想, 会, 能/可以 và 太…了.",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Diễn đạt đúng ý 'Hôm nay trời không lạnh lắm':",
                            "options": [
                                "今天天气不太冷。",
                                "今天天气不太冷了。",
                                "今天天气是不太冷。",
                                "今天天气太不冷了。",
                            ],
                            "correct_answer": "今天天气不太冷。",
                            "explanation_vi": "Phủ định của 太…了 là 不太 + Adj (không thêm 了 ở cuối).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu '明天会下雨吗？' mang ý nghĩa gì?",
                            "options": [
                                "Ngày mai trời sẽ mưa phải không? (会 chỉ khả năng xảy ra)",
                                "Ngày mai bạn biết làm mưa không?",
                                "Hôm qua trời đã mưa rồi phải không?",
                                "Ngày mai bạn muốn đi tắm mưa không?",
                            ],
                            "correct_answer": "Ngày mai trời sẽ mưa phải không? (会 chỉ khả năng xảy ra)",
                            "explanation_vi": "会 đứng trước hiện tượng thời tiết (下雨, 下雪) biểu thị dự đoán 'sẽ'.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_measure_words",
                            "question": "Khi vào nhà hàng muốn nói 'Tôi muốn uống một cốc cà phê và ăn một bát mì (面条)', chọn câu chuẩn:",
                            "options": [
                                "我想喝一杯咖啡，吃一碗面条。",
                                "我会喝一个咖啡，吃一本面条。",
                                "我想喝一口咖啡，吃一张面条。",
                                "我能喝咖啡一杯，面条一碗。",
                            ],
                            "correct_answer": "我想喝一杯咖啡，吃一碗面条。",
                            "explanation_vi": "Dùng 想 để gọi món; cốc = 杯 (bēi), bát = 碗 (wǎn).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Muốn nói 'Tôi biết viết chữ Hán (nhờ đã học)' dùng động từ nào?",
                            "options": ["我会写汉字。", "我能写汉字吗。", "我可以写汉字的。", "我写会汉字。"],
                            "correct_answer": "我会写汉字。",
                            "explanation_vi": "Kỹ năng có được qua quá trình học tập dùng 会 + Động từ.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b1-u1-l3-tense-particles-le-guo-zhengzai",
                    "title": "Bài 9: Trợ từ Thời thái (正在 / 了 / 过) & Phủ định 没 không đi cùng 了",
                    "summary": "Nắm chắc cách diễn đạt hành động đang diễn ra (正在…呢), đã hoàn thành (了), từng trải nghiệm (过) và quy tắc phủ định quá khứ với 没.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 85,
                    "skill_tags": ["zh_mei_le_conflict", "zh_word_order_svo"],
                    "exercise_title": "Luyện tập Bài 9: Trợ từ 正在 / 了 / 过 (Đạt >= 80%)",
                    "exercise_instr": "Hoàn thành 5 câu thực hành trợ từ thời thái để sẵn sàng vào Bài Kiểm Tra Chặng 3!",
                },
                {
                    "slug": "zh-hsk3-b1-u2-l2-location-existence-modals",
                    "title": "Kiểm tra Chặng 3: Thời gian, Mua sắm, Không gian (在/有) & Năng nguyện",
                    "summary": "Bài kiểm tra tổng hợp Chặng 3 (Bài 7–9 + Phương vị từ 在/有). Đạt >= 80% để nhận huy hiệu Chặng 3 và mở khóa Chặng 4!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 130,
                    "skill_tags": ["zh_word_order_svo", "zh_measure_words", "zh_mei_le_conflict"],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 3: Đời sống, Không gian & Năng nguyện (Pass >= 80%)",
                    "exercise_instr": "Hoàn thành bài kiểm tra định kỳ Chặng 3 để mở khóa Chặng 4.",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 4 (NEW): HSK3-L1 UNIT 3 (Bài 10–12 + Kiểm tra Chặng 4 — Tốt nghiệp HSK 3.0 Cấp 1)
        # ======================================================================
        {
            "level_code": "HSK3-L1",
            "course_slug": "zh-hsk3-band1-unit-3-routines-travel-hsk1-mastery",
            "course_title": "Chặng 4 (HSK 1–2): Lịch sinh hoạt, Du lịch, Sức khỏe & Tốt nghiệp HSK 3.0 Cấp 1",
            "course_desc": "HSK Standard Course 1 Bài 15 & HSK 2 Bài 1–10: cấu trúc nhấn mạnh 是…的, khoảng cách 离, sắp sửa 快要…了 và bài thi tổng kết Giai đoạn HSK 3.0 Cấp 1.",
            "course_order": 3,
            "estimated_minutes": 95,
            "lessons": [
                {
                    "slug": "zh-hsk3-b1-u3-l1-daily-routine-shi-de",
                    "title": "Bài 10: Lịch sinh hoạt hằng ngày & Cấu trúc nhấn mạnh quá khứ 是…的",
                    "summary": "HSK 1 Bài 15 & HSK 2 Bài 2: diễn đạt thói quen hằng ngày với 每…都 và nhấn mạnh thời gian, địa điểm, phương thức của sự việc đã xảy ra bằng 是…的.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 85,
                    "skill_tags": ["zh_word_order_svo", "zh_mei_le_conflict"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "Hội thoại Mẫu: Thói quen hằng ngày & Cấu trúc 是…的",
                            "content_type": "dialogue",
                            "body_json": {
                                "lines": [
                                    {
                                        "speaker": "A",
                                        "text": "你每天几点起床？",
                                        "phonetic": "Nǐ měitiān jǐ diǎn qǐchuáng?",
                                        "vi": "Mỗi ngày bạn thức dậy lúc mấy giờ?",
                                    },
                                    {
                                        "speaker": "B",
                                        "text": "我每天六点半起床，七点去跑步。",
                                        "phonetic": "Wǒ měitiān liù diǎn bàn qǐchuáng, qī diǎn qù pǎobù.",
                                        "vi": "Mỗi ngày mình dậy lúc 6 giờ rưỡi, 7 giờ đi chạy bộ.",
                                    },
                                    {
                                        "speaker": "A",
                                        "text": "你是怎么来北京的？",
                                        "phonetic": "Nǐ shì zěnme lái Běijīng de?",
                                        "vi": "Bạn đã đến Bắc Kinh bằng phương tiện gì thế?",
                                    },
                                    {
                                        "speaker": "B",
                                        "text": "我是坐飞机来的，是和朋友一起来的。",
                                        "phonetic": "Wǒ shì zuò fēijī lái de, shì hé péngyou yìqǐ lái de.",
                                        "vi": "Mình đi máy bay tới, đi cùng với bạn bè đấy.",
                                    },
                                ]
                            },
                        },
                        {
                            "title": "2 Cấu trúc Vàng HSK 2: 每…都 & Nhấn mạnh quá khứ 是…的",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Nhấn mạnh Thời gian / Phương thức / Địa điểm trong quá khứ: S + 是 + [Chi tiết] + V + 的",
                                        "formula": "我是坐飞机来的 (Nhấn mạnh phương tiện) • 我是昨天买的 (Nhấn mạnh thời gian) • Phủ định: 我不是坐火车来的",
                                        "explanation_vi": "Chỉ dùng 是…的 cho hành động ĐÃ XẢY RA khi muốn làm rõ: khi nào, ở đâu, bằng cách nào, đi với ai.",
                                    },
                                    {
                                        "rule_name": "2. Đại từ 每 (mỗi) thường đi cặp với phó từ 都 (đều)",
                                        "formula": "我每天都学习半个小时汉语 • 他每星期都去游泳",
                                        "explanation_vi": "Lưu ý: trong câu có 每 (每天, 每个人), đặt 都 ngay trước động từ để câu chuẩn khẩu ngữ bản xứ.",
                                    },
                                ]
                            },
                        },
                    ],
                    "exercise_title": "Luyện tập Bài 10: Cấu trúc 是…的 & Lịch sinh hoạt",
                    "exercise_instr": "Chọn cách dùng đúng cấu trúc nhấn mạnh 是…的 và 每…都.",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Muốn hỏi 'Bạn quen cô ấy khi nào thế?' (nhấn mạnh thời điểm đã xảy ra), câu nào chuẩn nhất?",
                            "options": [
                                "你们是什么时候认识的？",
                                "你们认识什么时候了？",
                                "你们是认识什么时候的？",
                                "什么时候是你们的认识？",
                            ],
                            "correct_answer": "你们是什么时候认识的？",
                            "explanation_vi": "Cấu trúc 是 + [什么时候] + V (认识) + 的 đặt chi tiết muốn nhấn mạnh ngay sau 是.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Phủ định của câu '我是坐出租车来的 (Tôi đi taxi tới)' là gì?",
                            "options": [
                                "我不是坐出租车来的。",
                                "我没是坐出租车来的。",
                                "我是不坐出租车来的。",
                                "我坐出租车不是来的。",
                            ],
                            "correct_answer": "我不是坐出租车来的。",
                            "explanation_vi": "Phủ định cấu trúc 是…的 luôn đặt 不 ngay trước 是 (不是…的), tuyệt đối không dùng 没是.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Điền từ vào chỗ trống: '她每天早上六点___起床去公园锻炼。'",
                            "options": ["都", "了", "的", "吗"],
                            "correct_answer": "都",
                            "explanation_vi": "Cặp kết hợp chuẩn HSK 2: 每天…都… (mỗi ngày đều...).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu '这件衣服是在网上买的。' nhấn mạnh thông tin nào?",
                            "options": [
                                "Nơi mua chiếc áo (mua trên mạng)",
                                "Chiếc áo này chưa được mua",
                                "Chiếc áo này rất đắt",
                                "Ngày mai tôi sẽ mua chiếc áo này",
                            ],
                            "correct_answer": "Nơi mua chiếc áo (mua trên mạng)",
                            "explanation_vi": "Thành phần nằm ngay sau 是 là '在网上' (trên mạng) → nhấn mạnh địa điểm mua.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b1-u3-l2-travel-distance-li",
                    "title": "Bài 11: Du lịch, Phương tiện đi lại & Khoảng cách với 离 (A 离 B 远/近)",
                    "summary": "HSK 2 Bài 1 & 7: thảo luận mùa du lịch đẹp nhất (最), diễn đạt khoảng cách giữa hai địa điểm với giới từ 离 và chỉ đường cơ bản.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 85,
                    "skill_tags": ["zh_word_order_svo", "zh_measure_words"],
                    "skill_focus": "speaking",
                    "contents": [
                        {
                            "title": "Ngữ pháp HSK 2: Khoảng cách 离 (lí) & Cực cấp 最 (zuì)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Nói khoảng cách giữa 2 địa điểm: A + 离 + B + 很远 / 很近 / [Số km]",
                                        "formula": "我家离公司很近 (Nhà tôi rất gần công ty) • 机场离市中心三十公里",
                                        "explanation_vi": "Đừng dịch kiểu tiếng Việt 'Nhà tôi rất gần công ty = 我家很近公司' (SAI!). Bắt buộc dùng giới từ 离: A 离 B 很近.",
                                    },
                                    {
                                        "rule_name": "2. Nói 'Từ A đến B': 从 A 到 B",
                                        "formula": "从我家到学校坐地铁要二十分钟 (Từ nhà tôi đến trường đi tàu điện mất 20 phút)",
                                        "explanation_vi": "Giới từ 从 (từ) + Điểm xuất phát + 到 (đến) + Điểm đích.",
                                    },
                                    {
                                        "rule_name": "3. Phó từ mức độ cao nhất 最 (nhất)",
                                        "formula": "九月去北京旅游最好 (Tháng 9 đi Bắc Kinh du lịch là đẹp nhất) • 我最喜欢喝绿茶",
                                        "explanation_vi": "最 đứng trước tính từ hoặc động từ tâm lý (喜欢, 爱, 希望).",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 11: Khoảng cách 离, Từ…đến… 从…到 & 最",
                    "exercise_instr": "Chọn câu chuẩn ngữ pháp tiếng Trung về khoảng cách và phương tiện.",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu nào diễn đạt ĐÚNG ý 'Trường học cách nhà tôi rất gần'?",
                            "options": [
                                "学校离我家很近。",
                                "学校很近我家。",
                                "学校在离我家很近。",
                                "离学校我家很近。",
                            ],
                            "correct_answer": "学校离我家很近。",
                            "explanation_vi": "Công thức chuẩn: A 离 B 很近 / 很远.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Hoàn thành câu 'Từ công ty đến sân bay đi taxi cần nửa tiếng': ___公司___机场坐出租车要半个小时。",
                            "options": ["从 / 到", "离 / 在", "在 / 到", "从 / 离"],
                            "correct_answer": "从 / 到",
                            "explanation_vi": "'Từ A đến B' luôn dùng cặp giới từ 从 A 到 B.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Hỏi 'Từ đây đến ga tàu hỏa có xa không?' bằng tiếng Trung:",
                            "options": [
                                "这儿离火车站远吗？",
                                "这儿远火车站吗？",
                                "火车站很远这儿吗？",
                                "离这儿火车站远不远吗？",
                            ],
                            "correct_answer": "这儿离火车站远吗？",
                            "explanation_vi": "A (这儿) + 离 + B (火车站) + 远吗？",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Dịch câu 'Mùa thu (秋天) đi du lịch là thoải mái nhất (舒服)':",
                            "options": [
                                "秋天去旅游最舒服。",
                                "秋天去旅游舒服最。",
                                "最秋天去旅游舒服。",
                                "秋天去最旅游舒服。",
                            ],
                            "correct_answer": "秋天去旅游最舒服。",
                            "explanation_vi": "Phó từ 最 đứng ngay trước tính từ 舒服 (最舒服).",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b1-u3-l3-health-hobbies-kuaiyao-bie",
                    "title": "Bài 12: Sức khỏe, Sở thích, Sắp xảy ra (快要…了) & Khuyên nhủ (别 / 吧)",
                    "summary": "HSK 2 Bài 5, 6, 10: nói về sức khỏe (生病/吃药/休息), diễn đạt sự việc sắp diễn ra (快要…了), khuyên ngăn lịch sự (别…了) và đề nghị (吧).",
                    "lesson_type": "reading",
                    "estimated_minutes": 20,
                    "is_gatekeeper": False,
                    "xp_reward": 85,
                    "skill_tags": ["zh_mei_le_conflict", "zh_word_order_svo"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "3 Mẫu câu Đời sống Quen thuộc nhất HSK 2",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Sắp xảy ra: 快(要) / 要 + Động từ/Danh từ + 了",
                                        "formula": "火车快要开了 (Tàu sắp chạy rồi) • 快下雨了 (Sắp mưa rồi) | Lưu ý: Nếu có mốc thời gian cụ thể thì CHỈ dùng 就要…了 (下个月就要考试了)",
                                        "explanation_vi": "Bẫy kinh điển HSK 2–3: có thời gian cụ thể phía trước (明天, 下个月) phải dùng 就要…了, KHÔNG dùng 快要…了.",
                                    },
                                    {
                                        "rule_name": "2. Khuyên ngăn: 别 / 不要 + V (+ 了)",
                                        "formula": "别玩手机了，快睡觉吧！(Đừng chơi điện thoại nữa, mau đi ngủ đi!) • 别担心 (Đừng lo lắng)",
                                        "explanation_vi": "别 = 不要 (đừng). Thêm 了 ở cuối mang sắc thái 'đừng làm việc đang làm nữa'.",
                                    },
                                    {
                                        "rule_name": "3. Trợ từ ngữ khí 吧 (đề nghị, thương lượng nhẹ nhàng)",
                                        "formula": "就买这件吧！(Mua chiếc này đi!) • 我们休息一会儿吧！(Chúng mình nghỉ một lát nhé!)",
                                        "explanation_vi": "吧 đặt cuối câu giúp câu đề nghị mềm mại, thân thiện hơn nhiều so với câu mệnh lệnh trống.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 12: 快要…了, 就要…了 & 别 / 吧",
                    "exercise_instr": "Hoàn thành 4 câu luyện tập để mở Bài Kiểm Tra Tốt nghiệp HSK 3.0 Cấp 1!",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Khi câu có mốc thời gian cụ thể 'Tuần sau sắp thi HSK rồi', chọn câu ĐÚNG chuẩn:",
                            "options": [
                                "下个星期就要参加HSK考试了。",
                                "下个星期快要参加HSK考试了。",
                                "快要下个星期参加HSK考试了。",
                                "下个星期要就参加HSK考试了。",
                            ],
                            "correct_answer": "下个星期就要参加HSK考试了。",
                            "explanation_vi": "Khi có thời gian cụ thể đứng trước (下个星期), dùng 就要…了 thay vì 快要…了.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Khuyên bạn 'Đừng uống cà phê nữa, muộn lắm rồi, mau nghỉ ngơi đi!':",
                            "options": [
                                "别喝咖啡了，太晚了，快休息吧！",
                                "没喝咖啡了，太晚了，快休息吗！",
                                "不喝咖啡吗，太晚了，休息快吧！",
                                "别喝咖啡吗，太晚，休息吧！",
                            ],
                            "correct_answer": "别喝咖啡了，太晚了，快休息吧！",
                            "explanation_vi": "别 + V + 了 (đừng làm gì nữa) + 快 + V + 吧 (mau làm gì đi).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_mei_le_conflict",
                            "question": "Câu '你怎么不吃了？(Sao bạn không ăn nữa thế?)' dùng 怎么 với sắc thái gì?",
                            "options": [
                                "Hỏi nguyên nhân kèm chút ngạc nhiên ('Sao lại...')",
                                "Hỏi cách thức nấu ăn ('Làm thế nào...')",
                                "Hỏi giá tiền món ăn",
                                "Rủ đi ăn cùng",
                            ],
                            "correct_answer": "Hỏi nguyên nhân kèm chút ngạc nhiên ('Sao lại...')",
                            "explanation_vi": "怎么 đứng trước phủ định hoặc động từ (怎么不吃了, 怎么没来) mang nghĩa 'sao lại...' (tương tự 为什么 nhưng giàu cảm xúc ngạc nhiên hơn).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Trợ từ 吧 trong câu '今天下雨了，我们打车回家吧。' có tác dụng gì?",
                            "options": [
                                "Đưa ra đề nghị nhẹ nhàng ('...đi nhé')",
                                "Hỏi xác nhận đúng sai giống 吗",
                                "Nhấn mạnh hành động đã hoàn thành trong quá khứ",
                                "Biểu thị trạng thái đang diễn ra",
                            ],
                            "correct_answer": "Đưa ra đề nghị nhẹ nhàng ('...đi nhé')",
                            "explanation_vi": "吧 ở cuối câu trần thuật biểu thị lời gợi ý, đề xuất thân mật.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b1-u3-checkpoint-4",
                    "title": "Kiểm tra Chặng 4 (Tốt nghiệp HSK 3.0 Cấp 1): Tổng ôn toàn diện Sơ cấp 1",
                    "summary": "Cột mốc lớn kết thúc toàn bộ Giai đoạn HSK 3.0 Cấp 1 (HSK 2.0 Cấp 1–2)! Đạt >= 80% để chính thức lên hạng HSK 3.0 Cấp 2!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 30,
                    "is_gatekeeper": True,
                    "xp_reward": 160,
                    "skill_tags": ["zh_word_order_svo", "zh_mei_le_conflict", "zh_er_vs_liang", "zh_measure_words"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "Tổng ôn Tốt nghiệp Giai đoạn HSK 3.0 Cấp 1 (Chặng 2–4)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "Chuẩn đầu ra HSK 3.0 Cấp 1 (500 từ • 300 chữ Hán)",
                                        "formula": "SVO + Thời gian/Nơi chốn • Trợ từ 正在/了/过 • Không gian 在/有 • Nhấn mạnh 是…的 • Khoảng cách 离 • 就要…了 / 别…了",
                                        "explanation_vi": "Hoàn thành tối thiểu 7/8 câu đúng (>= 80%) để mở khóa toàn bộ Giai đoạn HSK 3.0 Cấp 2 (Chặng 5)!",
                                    }
                                ]
                            },
                        }
                    ],
                    "exercise_title": "KIỂM TRA TỐT NGHIỆP HSK 3.0 CẤP 1 (Chặng 4 • Pass >= 80%)",
                    "exercise_instr": "8 câu tổng hợp toàn diện Giai đoạn HSK 3.0 Cấp 1 (tương đương HSK 1–2). Đạt >= 80% để lên HSK 3.0 Cấp 2!",
                    "questions": [
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu nào dùng ĐÚNG cấu trúc nhấn mạnh quá khứ 是…的?",
                            "options": [
                                "我是去年九月来中国学汉语的。",
                                "我是明天坐飞机去上海的。",
                                "我去年九月来中国是学汉语的。",
                                "我没是坐地铁来公司的。",
                            ],
                            "correct_answer": "我是去年九月来中国学汉语的。",
                            "explanation_vi": "是…的 nhấn mạnh thời điểm '去年九月' của việc đã xảy ra.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Hoàn thành câu: 'Sân bay cách khách sạn (酒店) không xa lắm': 机场___酒店不太远。",
                            "options": ["离", "在", "从", "到"],
                            "correct_answer": "离",
                            "explanation_vi": "Khoảng cách giữa A và B luôn dùng A 离 B + 远/近.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_mei_le_conflict",
                            "question": "Chọn câu phủ định quá khứ ĐÚNG ngữ pháp:",
                            "options": [
                                "昨天太忙了，我没去跑步。",
                                "昨天太忙了，我没去了跑步。",
                                "昨天太忙了，我不去了跑步。",
                                "昨天太忙了，我没有跑步了。",
                            ],
                            "correct_answer": "昨天太忙了，我没去跑步。",
                            "explanation_vi": "Phủ định hành động quá khứ: 没 + V, tuyệt đối không đi cùng 了.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu nào nói đúng ý 'Tháng sau anh ấy sắp kết hôn rồi'?",
                            "options": [
                                "下个月他就要结婚了。",
                                "下个月他快要结婚了。",
                                "他快要下个月结婚了。",
                                "下个月他没要结婚了。",
                            ],
                            "correct_answer": "下个月他就要结婚了。",
                            "explanation_vi": "Có thời gian cụ thể '下个月' đứng trước nên bắt buộc dùng 就要…了.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Muốn nói 'Trên bàn có một cốc cà phê nóng', chọn câu tồn tại chuẩn xác:",
                            "options": [
                                "桌子上有一杯热咖啡。",
                                "一杯热咖啡有在桌子上。",
                                "桌子上在一杯热咖啡。",
                                "有一杯热咖啡在桌子上面。",
                            ],
                            "correct_answer": "桌子上有一杯热咖啡。",
                            "explanation_vi": "Câu tồn tại đặt địa điểm lên đầu: Nơi chốn + 有 + Vật chưa xác định.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_er_vs_liang",
                            "question": "Chọn cụm thời gian ĐÚNG cho '7 giờ 45 tối thứ Bảy':",
                            "options": [
                                "星期六晚上差一刻八点",
                                "差一刻八点晚上星期六",
                                "星期六晚上八点一刻",
                                "星期六晚上七点差一刻",
                            ],
                            "correct_answer": "星期六晚上差一刻八点",
                            "explanation_vi": "Từ lớn đến nhỏ: Thứ → Buổi → Giờ; 7:45 = 8 giờ kém 15 = 差一刻八点.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Từ chối lịch sự câu hỏi '这里可以吸烟吗？ (Ở đây có được hút thuốc không?)':",
                            "options": [
                                "对不起，这里不能吸烟。",
                                "对不起，这里不会吸烟。",
                                "对不起，这里没吸烟。",
                                "没关系，这里不会吸烟。",
                            ],
                            "correct_answer": "对不起，这里不能吸烟。",
                            "explanation_vi": "Không được phép theo quy định dùng 不能 / 不可以.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_shi_adjective_error",
                            "question": "Chọn câu ĐÚNG hoàn toàn không mắc lỗi ngữ pháp nào:",
                            "options": [
                                "虽然今天很冷，但是大家都很高兴。",
                                "虽然今天是很冷，但是大家都是很高兴。",
                                "今天天气很冷太了，别出去了吧。",
                                "我家有二口人，妹妹今年是十岁。",
                            ],
                            "correct_answer": "虽然今天很冷，但是大家都很高兴。",
                            "explanation_vi": "Không dùng 是 trước tính từ, kết hợp chuẩn 虽然…但是… và 都.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
            ],
        },
        # ======================================================================
        # CHẶNG 5: HSK3-L2 UNIT 1 (Bài 13–15 + Kiểm tra Chặng 5)
        # ======================================================================
        {
            "level_code": "HSK3-L2",
            "course_slug": "zh-hsk3-band2-unit-1-ba-bei-bi-de",
            "course_title": "Chặng 5 (HSK 3): Câu so sánh 比, Bổ ngữ 得, Trạng thái 着 & Câu chữ 把 / 被",
            "course_desc": "HSK Standard Course 3 (Bài 3–4, 9–12, 20): Làm chủ toàn bộ cấu trúc xương sống quyết định điểm HSK 3 & HSK 3.0 Cấp 2.",
            "course_order": 1,
            "estimated_minutes": 95,
            "lessons": [
                {
                    "slug": "zh-hsk3-b2-u1-l1-bi-comparison-and-de-complement",
                    "title": "Bài 13: Câu so sánh chữ 比 (比…得多 / 跟…一样) & Bổ ngữ trình độ 得",
                    "summary": "Thành thạo câu so sánh tự nhiên (比, 没有…这么, 跟…一样) và cách đánh giá mức độ hành động ('说得很流利') không mắc lỗi kẹp tân ngữ.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 90,
                    "skill_tags": ["zh_bi_comparison", "zh_de_particles"],
                },
                {
                    "slug": "zh-hsk3-b2-u1-l2-zhe-state-and-ba-sentence",
                    "title": "Bài 14: Trợ từ trạng thái 着 (放着 / 笑着说) & Câu chữ 把 xử lý tân ngữ",
                    "summary": "HSK 3 Bài 3–4 & 11–12: mô tả trạng thái tồn tại với 着, hành động đi kèm V1着V2 và quy tắc vàng đặt câu chữ 把 không bao giờ bị cụt đuôi.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 95,
                    "skill_tags": ["zh_ba_sentence", "zh_word_order_svo"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "2 Trụ cột HSK 3: Trạng thái tiếp diễn 着 & Câu chữ 把",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Trợ từ 着 (zhe): Trạng thái duy trì & Hành động kèm theo",
                                        "formula": "桌子上放着很多饮料 (Trên bàn đang bày nhiều đồ uống) • 她总是笑着跟客人说话 (Cô ấy luôn mỉm cười nói chuyện với khách)",
                                        "explanation_vi": "V1着 + V2 diễn tả phương thức/trạng thái khi thực hiện hành động V2 (mỉm cười nói, cầm sách đọc, đứng nghe).",
                                    },
                                    {
                                        "rule_name": "2. Công thức Câu chữ 把 (Nhấn mạnh tác động làm thay đổi vị trí/trạng thái tân ngữ)",
                                        "formula": "S + 把 + Tân ngữ xác định + Động từ + Thành phần khác (了 / 在… / 给… / Bổ ngữ kết quả)",
                                        "explanation_vi": "CẤM viết động từ đứng trơ trụi ở cuối câu chữ 把! Phải nói '把空调关了' hoặc '把书放在桌子上', KHÔNG nói '把空调关'.",
                                    },
                                    {
                                        "rule_name": "3. Vị trí phó từ phủ định & năng nguyện trong câu chữ 把",
                                        "formula": "别忘了把门关上 • 我没把钥匙忘在家里 (不/没/想/要/别 luôn đứng TRƯỚC 把!)",
                                        "explanation_vi": "Tuyệt đối KHÔNG đặt 没/不/想 sau 把 (Sai: 把作业没做完 → Đúng: 没把作业做完).",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 14: Trạng thái 着 & Câu chữ 把 (HSK 3)",
                    "exercise_instr": "Chọn câu dùng đúng trợ từ 着 và câu chữ 把.",
                    "questions": [
                        {
                            "skill_tag": "zh_ba_sentence",
                            "question": "Câu chữ 把 nào dưới đây ĐÚNG ngữ pháp HSK 3?",
                            "options": [
                                "请把重要的东西放在我这儿吧。",
                                "请把重要的东西放。",
                                "请把重要的东西没放在这儿。",
                                "把东西放重要的在我这儿。",
                            ],
                            "correct_answer": "请把重要的东西放在我这儿吧。",
                            "explanation_vi": "Động từ 放 có bổ ngữ vị trí 在我这儿 đi kèm sau nó, thỏa mãn điều kiện câu chữ 把.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_ba_sentence",
                            "question": "Sắp xếp câu phủ định đúng với 把 cho nghĩa 'Tôi vẫn chưa đọc xong quyển tiểu thuyết đó':",
                            "options": [
                                "我还没把那本小说看完。",
                                "我把那本小说还没看完。",
                                "我把那本小说没看完。",
                                "我没看完把那本小说。",
                            ],
                            "correct_answer": "我还没把那本小说看完。",
                            "explanation_vi": "Phó từ phủ định 还没 bắt buộc đặt TRƯỚC giới từ 把.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_word_order_svo",
                            "question": "Câu '他拿着一束花站在门口。' miêu tả khung cảnh gì?",
                            "options": [
                                "Anh ấy đang cầm một bó hoa đứng ở cửa (hai trạng thái song song)",
                                "Anh ấy vừa vứt bó hoa đi",
                                "Anh ấy sẽ đi mua hoa vào ngày mai",
                                "Anh ấy chưa từng cầm hoa bao giờ",
                            ],
                            "correct_answer": "Anh ấy đang cầm một bó hoa đứng ở cửa (hai trạng thái song song)",
                            "explanation_vi": "拿着 (đang cầm) + 站在门口 (đứng ở cửa) dùng 着 miêu tả trạng thái kèm theo.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_ba_sentence",
                            "question": "Dịch câu 'Đừng quên tắt điều hòa (空调) nhé!' dùng câu chữ 把:",
                            "options": [
                                "别忘了把空调关了！",
                                "别忘了把空调关！",
                                "把空调别忘了关了！",
                                "别把忘了空调关了！",
                            ],
                            "correct_answer": "别忘了把空调关了！",
                            "explanation_vi": "Động từ 关 kèm 了 ở cuối (把空调关了), cụm 别忘了 đứng trước 把.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b2-u1-l3-bei-passive-cai-jiu-you-zai",
                    "title": "Bài 15: Câu bị động chữ 被 & Phân biệt Phó từ 才 vs 就, 又 vs 再",
                    "summary": "HSK 3 Bài 20: làm chủ câu bị động 被/叫/让 và chấm dứt nhầm lẫn giữa hai cặp phó từ hay thi nhất HSK 3: 才 (muộn/chậm) vs 就 (sớm/nhanh) và 又 (đã lặp) vs 再 (sẽ lặp).",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 95,
                    "skill_tags": ["zh_bei_passive", "zh_cai_vs_jiu", "zh_you_vs_zai"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "Phân biệt chuẩn xác 被, 才 vs 就 và 又 vs 再",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Câu bị động: Đối tượng chịu tác động + 被 (+ Tác nhân) + V + Thành phần khác",
                                        "formula": "我的手机被弟弟拿走了 • 蛋糕被吃完了 (Khẩu ngữ còn dùng 叫 / 让 thay 被 nhưng bắt buộc phải có tác nhân!)",
                                        "explanation_vi": "Phó từ phủ định 没/不 luôn đứng TRƯỚC 被 (VD: 照相机没被摔坏).",
                                    },
                                    {
                                        "rule_name": "2. Cặp phó từ thời gian: 就 (sớm, nhanh, dễ) ≠ 才 (muộn, chậm, lâu, khó)",
                                        "formula": "他七点就来了 (7 giờ ĐÃ đến — sớm!) ≠ 他九点才来 (9 giờ MỚI đến — muộn! KHÔNG thêm 了 cuối câu 才!)",
                                        "explanation_vi": "Mẹo ghi nhớ cực nhạy: 就 thường đi được với 了 cuối câu; còn 才 diễn đạt sự muộn/lâu thì cuối câu thường KHÔNG có 了.",
                                    },
                                    {
                                        "rule_name": "3. Cặp phó từ lặp lại: 又 (đã xảy ra lại rồi) ≠ 再 (sẽ lặp lại trong tương lai)",
                                        "formula": "昨天迟到了，今天又迟到了 (đã lặp lại) | 这个电影很好看，我想再看一遍 (dự định tương lai)",
                                        "explanation_vi": "Quá khứ/đã diễn ra dùng 又; tương lai/chưa xảy ra/lời khuyên dùng 再.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 15: Câu bị động 被, 才/就 & 又/再",
                    "exercise_instr": "Hoàn thành 4 câu hỏi trọng tâm trước khi vào Bài Kiểm Tra Chặng 5.",
                    "questions": [
                        {
                            "skill_tag": "zh_cai_vs_jiu",
                            "question": "8 giờ vào làm nhưng 7 giờ 15 anh ấy đã tới văn phòng. Điền phó từ đúng: '他七点一刻___到办公室了。'",
                            "options": ["就", "才", "再", "被"],
                            "correct_answer": "就",
                            "explanation_vi": "Đến sớm hơn dự kiến dùng 就 (七点一刻就到了).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_you_vs_zai",
                            "question": "Điền cặp từ chuẩn cho câu: 'Hôm qua anh ấy uống 2 cốc, hôm nay ___ uống nữa rồi; ngày mai đừng uống ___ nhé!':",
                            "options": ["又 / 再", "再 / 又", "就 / 才", "才 / 就"],
                            "correct_answer": "又 / 再",
                            "explanation_vi": "Hôm nay đã uống lại → 又; ngày mai (tương lai, khuyên ngăn) → 别再喝了.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_bei_passive",
                            "question": "Chọn câu bị động ĐÚNG cho nghĩa 'Bức ảnh đó không bị tôi xóa mất đâu':",
                            "options": [
                                "那张照片没被我删掉。",
                                "那张照片被我没删掉。",
                                "那张照片被我删。",
                                "我被那张照片没删掉。",
                            ],
                            "correct_answer": "那张照片没被我删掉。",
                            "explanation_vi": "Phó từ phủ định 没 đứng TRƯỚC 被, và động từ có bổ ngữ kết quả 删掉.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_cai_vs_jiu",
                            "question": "Câu '我等了他一个小时，他现在才来。' biểu thị tâm trạng gì của người nói?",
                            "options": [
                                "Cảm thấy anh ấy đến quá muộn, phải đợi rất lâu",
                                "Khen anh ấy đến rất sớm",
                                "Dự đoán anh ấy sẽ không đến",
                                "Kể rằng anh ấy đã về rồi",
                            ],
                            "correct_answer": "Cảm thấy anh ấy đến quá muộn, phải đợi rất lâu",
                            "explanation_vi": "才 (mới) nhấn mạnh sự chậm trễ so với kỳ vọng.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b2-u1-l2-ba-bei-cai-jiu-you-zai",
                    "title": "Kiểm tra Chặng 5: Tổng hợp 比 / 得 / 着 / 把 / 被 & Phó từ 才/就, 又/再",
                    "summary": "Bài kiểm tra định kỳ sau Bài 13–15. Đạt >= 80% để nhận huy hiệu Chặng 5 và mở khóa Chặng 6 (Hệ thống Bổ ngữ HSK 3)!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 140,
                    "skill_tags": ["zh_ba_sentence", "zh_bei_passive", "zh_cai_vs_jiu", "zh_you_vs_zai", "zh_bi_comparison"],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 5: Xương sống Ngữ pháp HSK 3 (Pass >= 80%)",
                    "exercise_instr": "Vượt qua bài kiểm tra Chặng 5 (>= 80%) để mở khóa Chặng 6.",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 6: HSK3-L2 UNIT 2 (Bài 16–18 + Kiểm tra Chặng 6 — Tốt nghiệp HSK 3.0 Cấp 2)
        # ======================================================================
        {
            "level_code": "HSK3-L2",
            "course_slug": "zh-hsk3-band2-unit-2-complements-duration-patterns",
            "course_title": "Chặng 6 (HSK 3): Hệ thống Bổ ngữ (Kết quả, Xu hướng, Thời lượng) & Tốt nghiệp Cấp 2",
            "course_desc": "HSK Standard Course 3 (Bài 5–8, 13–19): Làm chủ toàn bộ hệ thống bổ ngữ và mẫu câu ghép kinh điển để chinh phục trọn vẹn HSK 3.0 Cấp 2.",
            "course_order": 2,
            "estimated_minutes": 95,
            "lessons": [
                {
                    "slug": "zh-hsk3-b2-u2-l1-result-and-directional-complements",
                    "title": "Bài 16: Bổ ngữ Kết quả (完 / 懂 / 见 / 错 / 好) & Phân biệt 找 vs 找到",
                    "summary": "Làm chủ bổ ngữ kết quả để diễn đạt trọn vẹn kết quả hành động (tìm thấy 找到, nghe hiểu 听懂, làm xong 做完, chuẩn bị ổn thỏa 准备好).",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 95,
                    "skill_tags": ["zh_result_complement", "zh_directional_complement"],
                },
                {
                    "slug": "zh-hsk3-b2-u2-l2-compound-directional-workplace",
                    "title": "Bài 17: Bổ ngữ Xu hướng kép (出来 / 进去 / 回来 / 拿过来) & Nghĩa mở rộng",
                    "summary": "HSK 3 Bài 13–14 & 19: phân biệt hướng tiến lại gần 来 vs rời xa 去, vị trí đặt tân ngữ địa điểm và nghĩa ẩn dụ của 出来 (nhận ra) & 起来 (bắt đầu).",
                    "lesson_type": "speaking",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 95,
                    "skill_tags": ["zh_directional_complement", "zh_word_order_svo"],
                    "skill_focus": "speaking",
                    "contents": [
                        {
                            "title": "Bổ ngữ Xu hướng kép: Hướng không gian & Nghĩa mở rộng HSK 3–4",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Hướng chuyển động: 来 (về phía người nói) vs 去 (rời xa người nói)",
                                        "formula": "走进来 (đi vào hướng về phía tôi) ≠ 走进去 (đi vào rời xa tôi) | 拿过来 (mang lại đây)",
                                        "explanation_vi": "Nếu tân ngữ là ĐỊA ĐIỂM (教室, 家里), BẮT BUỘC kẹp địa điểm vào giữa: 走进教室来 (KHÔNG nói 走进来教室!).",
                                    },
                                    {
                                        "rule_name": "2. Nghĩa mở rộng cực hay thi của 出来 (nhận ra / làm ra) và 起来 (bắt đầu / có vẻ)",
                                        "formula": "我没看出来他是谁 (Tôi không nhận ra anh ấy là ai) • 笑起来 (bắt đầu cười) • 听起来不错 (nghe có vẻ ổn)",
                                        "explanation_vi": "HSK 3 Bài 19 chuyên kiểm tra '看出来' (nhìn ra/nhận ra) và '想起来' (nhớ lại ra).",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 17: Bổ ngữ Xu hướng kép & Nghĩa mở rộng",
                    "exercise_instr": "Chọn cách đặt tân ngữ và nghĩa mở rộng đúng của bổ ngữ xu hướng.",
                    "questions": [
                        {
                            "skill_tag": "zh_directional_complement",
                            "question": "Khi tân ngữ là địa điểm '教室 (phòng học)', câu nào viết ĐÚNG trật tự?",
                            "options": [
                                "老师走进教室来了。",
                                "老师走进来教室了。",
                                "老师教室走进来了。",
                                "老师来走进教室了。",
                            ],
                            "correct_answer": "老师走进教室来了。",
                            "explanation_vi": "Tân ngữ chỉ nơi chốn (教室) luôn đứng TRƯỚC 来/去: 走进 + 教室 + 来.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_directional_complement",
                            "question": "Cụm '你没看出来吗？' trong HSK 3 Bài 19 có nghĩa là gì?",
                            "options": [
                                "Bạn không nhìn ra / nhận ra sao?",
                                "Bạn không đi ra ngoài xem sao?",
                                "Bạn chưa từng đọc sách sao?",
                                "Bạn không nhìn vào trong sao?",
                            ],
                            "correct_answer": "Bạn không nhìn ra / nhận ra sao?",
                            "explanation_vi": "看出来 mang nghĩa mở rộng là 'nhìn ra, nhận ra, phát hiện ra' điều gì.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_directional_complement",
                            "question": "Người nói đang ở tầng 2 gọi bạn mang cốc nước lên cho mình. Chọn câu chuẩn:",
                            "options": [
                                "请帮我把水拿上来吧。",
                                "请帮我把水拿上去吧。",
                                "请帮我把水拿下去吧。",
                                "请帮我水拿上来吧。",
                            ],
                            "correct_answer": "请帮我把水拿上来吧。",
                            "explanation_vi": "Di chuyển lên trên (上) hướng về phía người nói ở tầng 2 (来) → 拿上来.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_directional_complement",
                            "question": "Điền bổ ngữ mở rộng phù hợp: '这个计划听___很不错，我们试试吧！ (Kế hoạch này nghe có vẻ rất ổn)'",
                            "options": ["起来", "下去", "进去", "回来"],
                            "correct_answer": "起来",
                            "explanation_vi": "Động từ giác quan + 起来 (听起来, 看起来) nghĩa là 'nghe có vẻ / trông có vẻ'.",
                            "mistake_type": "vocabulary",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b2-u2-l3-duration-and-compound-patterns",
                    "title": "Bài 18: Bổ ngữ Thời lượng (学了两年中文) & Mẫu câu 一边…一边 / 越来越 / 一…就",
                    "summary": "HSK 3 Bài 5, 7, 8: nói khoảng thời gian thực hiện hành động, diễn đạt hai việc song song, biến đổi tăng tiến và phản xạ tức thì.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 95,
                    "skill_tags": ["zh_duration_complement", "zh_paired_conjunctions"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "4 Cấu trúc Câu ghép & Thời lượng ghi điểm tuyệt đối HSK 3",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Bổ ngữ Thời lượng khi có Tân ngữ (Chú ý động từ ly hợp!)",
                                        "formula": "我学了两年汉语 (Hoặc lặp động từ: 我学汉语学了两年) | Động từ ly hợp (游泳, 睡觉): 我睡了八个小时觉",
                                        "explanation_vi": "Khi tân ngữ là ĐẠI TỪ NHÂN XƯNG (他, 你), đại từ đứng trước thời lượng: 我等了他半个小时 (KHÔNG nói 等了半个小时他).",
                                    },
                                    {
                                        "rule_name": "2. 一边…一边… (Vừa… vừa…) | 越来越 + Adj (Càng ngày càng…)",
                                        "formula": "我喜欢一边听音乐一边做作业 • 他的汉语越来越流利了 (KHÔNG thêm 很 sau 越来越!)",
                                        "explanation_vi": "Lưu ý: 越来越 vốn đã chỉ mức độ tăng dần nên tuyệt đối không viết '越来越很流利'.",
                                    },
                                    {
                                        "rule_name": "3. 一 + V1 + 就 + V2 (Hễ… là… / Vừa… thì lập tức…)",
                                        "formula": "我一回到家就想睡觉 • 他一喝咖啡就睡不着",
                                        "explanation_vi": "Diễn tả hành động V2 xảy ra ngay lập tức sau V1 hoặc quy luật điều kiện tất yếu.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 18: Thời lượng & Mẫu câu ghép HSK 3",
                    "exercise_instr": "Hoàn thành 4 câu luyện tập trước khi vào Kiểm tra Tốt nghiệp HSK 3.0 Cấp 2!",
                    "questions": [
                        {
                            "skill_tag": "zh_duration_complement",
                            "question": "Dịch đúng câu 'Tôi đã đợi anh ấy suốt 30 phút rồi':",
                            "options": [
                                "我等了他三十分钟了。",
                                "我等了三十分钟他了。",
                                "我三十分钟等了他。",
                                "我等他三十分钟学了。",
                            ],
                            "correct_answer": "我等了他三十分钟了。",
                            "explanation_vi": "Tân ngữ là đại từ nhân xưng (他) luôn đứng trước bổ ngữ thời lượng (三十分钟).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_paired_conjunctions",
                            "question": "Tìm câu dùng ĐÚNG cấu trúc 越来越:",
                            "options": [
                                "最近天气越来越暖和了。",
                                "最近天气越来越很暖和了。",
                                "最近天气很越来越暖和。",
                                "最近越来越天气暖和了。",
                            ],
                            "correct_answer": "最近天气越来越暖和了。",
                            "explanation_vi": "Sau 越来越 đi thẳng với tính từ (暖和), không kẹp phó từ mức độ 很.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_paired_conjunctions",
                            "question": "Hoàn thành câu 'Cô ấy vừa về tới nhà là lập tức bắt đầu nấu cơm': 她___回到家___开始做饭。",
                            "options": ["一 / 就", "一边 / 一边", "越 / 越", "因为 / 所以"],
                            "correct_answer": "一 / 就",
                            "explanation_vi": "一 + V1 + 就 + V2 diễn tả hành động xảy ra nối tiếp ngay lập tức.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_duration_complement",
                            "question": "Với động từ ly hợp '睡觉 (ngủ)', cách nói 'Hôm qua tôi ngủ 8 tiếng' chuẩn nhất là:",
                            "options": [
                                "昨天我睡了八个小时觉。",
                                "昨天我睡觉了八个小时。",
                                "昨天我八个小时睡觉了。",
                                "昨天我觉睡了八个小时。",
                            ],
                            "correct_answer": "昨天我睡了八个小时觉。",
                            "explanation_vi": "Động từ ly hợp 睡觉 tách đôi kẹp thời lượng vào giữa: 睡 + 了八个小时 + 觉.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b2-u2-l2-duration-and-paired-structures",
                    "title": "Kiểm tra Chặng 6 (Tốt nghiệp HSK 3.0 Cấp 2): Bổ ngữ & Câu ghép HSK 3",
                    "summary": "Bài kiểm tra chốt Giai đoạn HSK 3.0 Cấp 2 (HSK 2.0 Cấp 3). Đạt >= 80% để chính thức bước vào HSK 3.0 Cấp 3 (HSK 4)!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 160,
                    "skill_tags": ["zh_duration_complement", "zh_paired_conjunctions", "zh_result_complement", "zh_directional_complement"],
                    "exercise_title": "KIỂM TRA TỐT NGHIỆP HSK 3.0 CẤP 2 (Chặng 6 • Pass >= 80%)",
                    "exercise_instr": "Hoàn thành bài kiểm tra Chặng 6 (>= 80%) để mở khóa Giai đoạn HSK 3.0 Cấp 3 (Chặng 7)!",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 7: HSK3-L3 UNIT 1 (Bài 19–21 + Kiểm tra Chặng 7)
        # ======================================================================
        {
            "level_code": "HSK3-L3",
            "course_slug": "zh-hsk3-band3-unit-1-hsk4-connectors-hskk",
            "course_title": "Chặng 7 (HSK 4): Liên từ Logic, Bổ ngữ Khả năng & Chiến thuật HSKK Sơ cấp",
            "course_desc": "HSK Standard Course 4 (Bài 1–6): Liên từ lập luận phức hợp, bổ ngữ khả năng V得/不 và chiến thuật xếp đoạn ABC + mô tả tranh 4W.",
            "course_order": 1,
            "estimated_minutes": 95,
            "lessons": [
                {
                    "slug": "zh-hsk3-b3-u1-l1-hsk4-conjunctions-mastery",
                    "title": "Bài 19: Bộ Liên Từ Cốt Lõi HSK 4 (既然…就 / 尽管…但是 / 连…都 / 不是…而是)",
                    "summary": "Làm chủ 6 cặp liên từ lập luận xuất hiện dày đặc trong đọc hiểu, điền từ và viết câu HSK 4.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 100,
                    "skill_tags": ["zh_hsk4_conjunctions", "zh_sentence_logic"],
                },
                {
                    "slug": "zh-hsk3-b3-u1-l2-potential-complements-mastery",
                    "title": "Bài 20: Bổ ngữ Khả năng (V得/不: 看得懂 / 来不及 / 买不起) & Sắc thái Nhấn mạnh",
                    "summary": "Thành thạo cách diễn đạt 'có khả năng làm được hay không' (看得懂/看不懂, 买得起/买不起, 受不了, 来得及/来不及) chuẩn đề thi HSK 4.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 100,
                    "skill_tags": ["zh_potential_complement", "zh_result_complement"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "Hệ thống Bổ ngữ Khả năng V + 得 / 不 + Bổ ngữ (HSK 4 Trọng tâm)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Phân biệt Bổ ngữ Khả năng (看不懂) vs Bổ ngữ Kết quả phủ định (没看懂)",
                                        "formula": "我看不懂这篇文章 (Khả năng khách quan: không thể hiểu nổi) ≠ 我昨天没看懂 (Thực tế hôm qua đã đọc nhưng chưa hiểu)",
                                        "explanation_vi": "Bổ ngữ khả năng tuyệt đối không đi cùng 把; nó luôn dùng 得 (khẳng định) / 不 (phủ định) kẹp giữa động từ và bổ ngữ.",
                                    },
                                    {
                                        "rule_name": "2. 4 Cụm Bổ ngữ Khả năng 'tần suất vàng' trong đề HSK 4",
                                        "formula": "来得及 / 来不及 (kịp / không kịp giờ) • 买得起 / 买不起 (đủ tiền / không đủ sức mua) • 受得了 / 受不了 (chịu nổi / không chịu nổi) • 坐得下 (đủ chỗ ngồi)",
                                        "explanation_vi": "Gặp bối cảnh trễ giờ bay/họp → 来不及; gặp giá nhà đắt quá → 买不起; gặp thời tiết quá nóng/ồn → 受不了.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 20: Bổ ngữ Khả năng HSK 4",
                    "exercise_instr": "Chọn bổ ngữ khả năng phù hợp nhất với từng ngữ cảnh.",
                    "questions": [
                        {
                            "skill_tag": "zh_potential_complement",
                            "question": "Chỉ còn 10 phút nữa tàu chạy mà đường đang tắc cứng. Điền cụm chuẩn: '现在去火车站肯定___了！'",
                            "options": ["来不及", "来得及", "买不起", "受不了"],
                            "correct_answer": "来不及",
                            "explanation_vi": "来不及 nghĩa là 'không kịp (thời gian)'.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_potential_complement",
                            "question": "Ngôi nhà ở trung tâm thành phố đắt quá, tôi không đủ khả năng chi trả: '市中心的房子太贵了，我___。'",
                            "options": ["买不起", "买不完", "买不到", "没买起"],
                            "correct_answer": "买不起",
                            "explanation_vi": "V + 得起 / 不起 biểu thị có đủ năng lực tài chính hoặc điều kiện chi trả hay không.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_potential_complement",
                            "question": "Câu '房间太小了，___二十个人。 (Phòng nhỏ quá, không ngồi đủ 20 người)' điền cụm nào?",
                            "options": ["坐不下", "坐不了", "没坐下", "坐不上"],
                            "correct_answer": "坐不下",
                            "explanation_vi": "V + 得下 / 不下 biểu thị không gian có chứa nổi hay không (坐不下, 放不下).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_potential_complement",
                            "question": "Vì sao câu '我把这篇文章看不懂。' bị sai ngữ pháp?",
                            "options": [
                                "Bổ ngữ khả năng (看不懂) KHÔNG bao giờ được dùng trong câu chữ 把",
                                "Vì thiếu chữ 了 ở cuối câu",
                                "Vì 篇文章 không đi với 这",
                                "Vì phải đổi 看 thành 读",
                            ],
                            "correct_answer": "Bổ ngữ khả năng (看不懂) KHÔNG bao giờ được dùng trong câu chữ 把",
                            "explanation_vi": "Câu chữ 把 yêu cầu hành động đã tác động thực tế, không dùng với bổ ngữ khả năng; sửa đúng: 我看不懂这篇文章.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b3-u1-l3-workplace-relationships-hskk4w",
                    "title": "Bài 21: Giao tiếp Công sở, Tình bạn & Chiến thuật Xếp đoạn ABC + Tranh 4W HSKK",
                    "summary": "HSK 4 Bài 2–3: từ vựng chủ đề tình bạn & ấn tượng nơi làm việc (印象/交流/责任/耐心) kết hợp phương pháp 3 bước xếp đoạn ABC và mô tả tranh HSKK.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 100,
                    "skill_tags": ["zh_sentence_logic", "zh_hsk4_conjunctions"],
                    "skill_focus": "speaking",
                    "contents": [
                        {
                            "title": "Chiến thuật Vàng: Xếp đoạn ABC (HSK 4 Đọc Phần 2) & Nói tranh 4W",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Quy tắc 3 bước xếp đoạn ABC không sai câu nào",
                                        "formula": "Bước 1: Câu mở đầu KHÔNG chứa đại từ chỉ định (这/他/因此/但是) • Bước 2: Bắt cặp liên từ (因为→所以, 虽然→但是, 首先→其次) • Bước 3: Chốt câu tổng kết",
                                        "explanation_vi": "Trong 80% đề HSK 4, chỉ cần nhận ra câu chứa đại từ thay thế '这/那/它' phải đứng SAU câu giới thiệu danh từ gốc là chốt ngay thứ tự!",
                                    },
                                    {
                                        "rule_name": "2. Khung mô tả tranh 4W cho HSKK & Viết HSK 4",
                                        "formula": "When & Where (Thời gian/Bối cảnh) → Who & What (Ai đang làm gì + V着) → Why/Feeling (Tâm trạng, ý nghĩa) → Conclusion (Lời khuyên/Đúc kết)",
                                        "explanation_vi": "Áp dụng khung 4W giúp bạn nói trôi chảy 60–90 giây hoặc viết câu HSK 4 giàu liên từ mà không bao giờ bị bí ý.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 21: Xếp đoạn ABC & Giao tiếp Công sở HSK 4",
                    "exercise_instr": "Áp dụng chiến thuật liên kết logic để giải quyết 4 câu chuẩn HSK 4.",
                    "questions": [
                        {
                            "skill_tag": "zh_sentence_logic",
                            "question": "Xếp thứ tự 3 câu sau thành đoạn mạch lạc:\nA. 因此，经理对他的印象非常不错。\nB. 小王工作一向认真负责，从来不迟到。\nC. 遇到困难时，他总是耐心寻找解决办法。",
                            "options": ["B → C → A", "A → B → C", "C → A → B", "A → C → B"],
                            "correct_answer": "B → C → A",
                            "explanation_vi": "B giới thiệu chủ thể 小王 và tính cách chung; C bổ sung chi tiết cụ thể; A chứa liên từ kết quả '因此' chốt đoạn.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_sentence_logic",
                            "question": "Trong giao tiếp công sở HSK 4, câu '经理对我的印象不错' dùng giới từ 对 theo cấu trúc nào?",
                            "options": [
                                "A + 对 + B + (的)印象 + Adj (A có ấn tượng thế nào đối với B)",
                                "B + 对 + A + 印象",
                                "A + 印象 + 对 + B",
                                "对 + A + B + 印象",
                            ],
                            "correct_answer": "A + 对 + B + (的)印象 + Adj (A có ấn tượng thế nào đối với B)",
                            "explanation_vi": "Chủ thể đánh giá (经理) + 对 + Đối tượng được đánh giá (我) + 印象不错.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk4_conjunctions",
                            "question": "Điền cặp từ phù hợp cho chủ đề Tình bạn (HSK 4 Bài 2): '真正的朋友___在你成功时祝贺你，___在你困难时帮助你。'",
                            "options": ["不仅 / 而且", "虽然 / 但是", "既然 / 就", "无论 / 都"],
                            "correct_answer": "不仅 / 而且",
                            "explanation_vi": "Quan hệ tăng tiến (không những… mà còn…) dùng 不仅…而且…",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_sentence_logic",
                            "question": "Xếp thứ tự 3 câu sau:\nA. 其实，多交流就能减少很多误会。\nB. 两个人在一起工作，难免会有不同的看法。\nC. 只要双方愿意倾听，问题往往很容易解决。",
                            "options": ["B → A → C", "A → B → C", "C → B → A", "A → C → B"],
                            "correct_answer": "B → A → C",
                            "explanation_vi": "B nêu hiện tượng chung (bất đồng quan điểm); A mở giải pháp bằng 其实 (thực ra giao tiếp nhiều sẽ giảm hiểu lầm); C khẳng định kết quả với 只要…就….",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b3-u1-l2-potential-complements-abc-hskk",
                    "title": "Kiểm tra Chặng 7: Liên từ Logic, Bổ ngữ Khả năng & Xếp đoạn ABC",
                    "summary": "Bài kiểm tra định kỳ sau Bài 19–21. Đạt >= 80% để hoàn tất Chặng 7 và mở khóa Chặng 8 (Từ dễ nhầm & Dịch thuật HSK 3.0)!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 150,
                    "skill_tags": ["zh_potential_complement", "zh_sentence_logic", "zh_hsk4_conjunctions"],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 7: Tư duy Logic & Bổ ngữ Khả năng HSK 4 (Pass >= 80%)",
                    "exercise_instr": "Hoàn thành bài kiểm tra Chặng 7 (>= 80%) để mở khóa Chặng 8.",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 8: HSK3-L3 UNIT 2 (Bài 22–24 + Kiểm tra Chặng 8 — Tốt nghiệp Sơ cấp HSK 3.0)
        # ======================================================================
        {
            "level_code": "HSK3-L3",
            "course_slug": "zh-hsk3-band3-unit-2-confusables-reading-translation",
            "course_title": "Chặng 8 (HSK 4): Từ Dễ Nhầm, Đọc Suy luận, Dịch thuật & Tốt nghiệp Sơ cấp HSK 3.0",
            "course_desc": "HSK Standard Course 4 (Bài 7–20) & HSK 3.0 Cấp 3: Phân biệt từ dễ nhầm kinh điển, câu hỏi tu từ, đọc suy luận và dịch câu Trung–Việt.",
            "course_order": 2,
            "estimated_minutes": 95,
            "lessons": [
                {
                    "slug": "zh-hsk3-b3-u2-l1-hsk4-confusable-words",
                    "title": "Bài 22: Từ Dễ Nhầm HSK 4 Kinh điển (经历/经验, 适合/合适, 刚/刚才, 居然/果然)",
                    "summary": "Giải mã triệt để 4 cặp từ làm mất điểm nhiều nhất trong đề HSK 4 & HSK 3.0 Cấp 3 nhờ phân biệt từ loại và sắc thái.",
                    "lesson_type": "vocabulary",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 100,
                    "skill_tags": ["zh_hsk4_confusables", "zh_hsk4_conjunctions"],
                },
                {
                    "slug": "zh-hsk3-b3-u2-l2-lifestyle-rhetorical-questions",
                    "title": "Bài 23: Sức khỏe, Môi trường & Câu hỏi Tu từ (难道…吗 / 哪儿 / 怎么会)",
                    "summary": "HSK 4 Bài 7 & 14: nâng cấp khả năng biểu cảm bằng câu hỏi tu từ 难道…吗 (chẳng lẽ… sao?) và từ vựng chủ đề sức khỏe, bảo vệ môi trường.",
                    "lesson_type": "reading",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 100,
                    "skill_tags": ["zh_hsk4_conjunctions", "zh_reading_inference"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "Câu hỏi Tu từ (反问句) & Chủ đề Đời sống HSK 4",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Câu hỏi tu từ 难道…吗？ (Chẳng lẽ… sao? → Đảo ngược cực tính!)",
                                        "formula": "难道你不知道吗？ = 你应该知道！(Khẳng định ẩn) | 难道我没告诉你吗？ = 我告诉过你了！",
                                        "explanation_vi": "Quy tắc vàng giải đề đọc HSK 4: Câu tu từ KHẲNG ĐỊNH mang nghĩa PHỦ ĐỊNH, còn câu tu từ có 不/没 mang nghĩa KHẲNG ĐỊNH mạnh!",
                                    },
                                    {
                                        "rule_name": "2. Chủ đề Môi trường & Sức khỏe (HSK 4 Bài 7, 14)",
                                        "formula": "保护环境 (bảo vệ môi trường) • 节约用水 (tiết kiệm nước) • 养成好习惯 (rèn thói quen tốt) • 减少污染 (giảm ô nhiễm)",
                                        "explanation_vi": "Kết hợp cấu trúc '为了 + Mục đích, 我们应该…' giúp bạn ăn trọn điểm viết và nói HSKK.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 23: Câu hỏi Tu từ & Chủ đề Môi trường",
                    "exercise_instr": "Xác định chính xác hàm ý của câu hỏi tu từ 难道…吗 và từ vựng HSK 4.",
                    "questions": [
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Câu '这道理这么简单，难道你还没明白吗？' thực chất muốn nói điều gì?",
                            "options": [
                                "Lẽ ra bạn phải hiểu đạo lý đơn giản này từ lâu rồi!",
                                "Đạo lý này quá khó, bạn không cần hiểu đâu.",
                                "Tôi đang hỏi xem bạn muốn học thêm không.",
                                "Tôi cũng chưa hiểu đạo lý này.",
                            ],
                            "correct_answer": "Lẽ ra bạn phải hiểu đạo lý đơn giản này từ lâu rồi!",
                            "explanation_vi": "难道 + Phủ định (还没明白) + 吗 = Khẳng định mạnh (bạn đáng lẽ phải hiểu rồi).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk4_conjunctions",
                            "question": "Điền giới từ chỉ mục đích chuẩn nhất: '___保护地球环境，我们应该尽量少用一次性塑料袋。'",
                            "options": ["为了", "因为", "虽然", "被"],
                            "correct_answer": "为了",
                            "explanation_vi": "'为了 + Mục đích' (Để bảo vệ môi trường Trái Đất...).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Câu '每天熬夜加班，身体怎么会好呢？' có hàm ý gì?",
                            "options": [
                                "Thức khuya tăng ca mỗi ngày thì sức khỏe chắc chắn sẽ KHÔNG tốt được",
                                "Thức khuya tăng ca làm sức khỏe tốt lên",
                                "Hỏi bí quyết thức khuya khỏe mạnh",
                                "Khuyên mọi người nên tăng ca mỗi ngày",
                            ],
                            "correct_answer": "Thức khuya tăng ca mỗi ngày thì sức khỏe chắc chắn sẽ KHÔNG tốt được",
                            "explanation_vi": "怎么会 + Khẳng định + 呢 là câu hỏi tu từ mang nghĩa phủ định mạnh (làm sao có thể tốt được!).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk4_confusables",
                            "question": "Động từ nào kết hợp chuẩn nhất với tân ngữ '好习惯 (thói quen tốt)'?",
                            "options": ["养成 (yǎngchéng)", "发明 (fāmíng)", "发现 (fāxiàn)", "发生 (fāshēng)"],
                            "correct_answer": "养成 (yǎngchéng)",
                            "explanation_vi": "Cụm cố định HSK 4: 养成好习惯 (hình thành/rèn luyện thói quen tốt).",
                            "mistake_type": "vocabulary",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b3-u2-l3-reading-inference-translation-prep",
                    "title": "Bài 24: Chiến thuật Đọc hiểu Suy luận HSK 4 & Dịch câu Trung–Việt HSK 3.0",
                    "summary": "Luyện kỹ năng tìm câu chủ đề (中心句), nhận diện thái độ tác giả và kỹ thuật chuyển dịch cấu trúc định ngữ dài tiếng Trung sang tiếng Việt tự nhiên.",
                    "lesson_type": "reading",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 105,
                    "skill_tags": ["zh_reading_inference", "zh_translation_hsk30"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "Kỹ thuật Dịch Định ngữ dài & Đọc Suy luận (Chuẩn HSK 3.0 Cấp 3)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Quy tắc 'Dịch ngược cụm 的' từ Trung sang Việt",
                                        "formula": "[Định ngữ dài] + 的 + [Danh từ trung tâm]  →  Dịch Danh từ trung tâm TRƯỚC, rồi dịch ngược phần trước 的!",
                                        "explanation_vi": "VD: '我昨天在书店买的那本关于中国历史的书' → 'Quyển sách về lịch sử Trung Quốc mà hôm qua tôi mua ở hiệu sách'.",
                                    },
                                    {
                                        "rule_name": "2. Bắt tín hiệu câu chủ đề trong Đọc hiểu Suy luận",
                                        "formula": "Chú ý sau các từ chuyển ngoặt: 但是 / 然而 / 其实 / 事实上 / 总之 / 可见 → Ý chính của tác giả nằm ngay phía sau!",
                                        "explanation_vi": "Tránh chọn đáp án lặp lại đúng chữ ở câu đầu nhưng lại bị câu sau chứa '但是/其实' bác bỏ.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 24: Đọc Suy luận & Dịch thuật HSK 3.0",
                    "exercise_instr": "Hoàn thành 4 câu thực hành để sẵn sàng bước vào Kiểm tra Tốt nghiệp Sơ cấp HSK 3.0!",
                    "questions": [
                        {
                            "skill_tag": "zh_translation_hsk30",
                            "question": "Dịch chuẩn tự nhiên nhất cụm định ngữ dài '他在中国留学时认识的那位教授':",
                            "options": [
                                "Vị giáo sư mà anh ấy quen khi du học ở Trung Quốc",
                                "Anh ấy du học ở Trung Quốc quen vị giáo sư đó",
                                "Khi du học Trung Quốc vị giáo sư quen anh ấy",
                                "Vị giáo sư của anh ấy đang du học Trung Quốc",
                            ],
                            "correct_answer": "Vị giáo sư mà anh ấy quen khi du học ở Trung Quốc",
                            "explanation_vi": "Dịch danh từ trung tâm '那位教授' lên trước, sau đó dịch phần định ngữ '他在中国留学时认识'.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Đọc đoạn: '很多人以为成功靠的是运气，其实，背后默默的坚持才是关键。' Ý chính tác giả nhấn mạnh là gì?",
                            "options": [
                                "Sự kiên trì bền bỉ phía sau mới là yếu tố then chốt của thành công",
                                "Thành công hoàn toàn dựa vào may mắn",
                                "Không ai nên cố gắng làm việc",
                                "May mắn quan trọng hơn sự kiên trì",
                            ],
                            "correct_answer": "Sự kiên trì bền bỉ phía sau mới là yếu tố then chốt của thành công",
                            "explanation_vi": "Từ chuyển ngoặt '其实' (thực ra) dẫn thẳng vào quan điểm cốt lõi của tác giả.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_translation_hsk30",
                            "question": "Dịch sang tiếng Trung câu 'Mặc dù công việc này rất vất vả, nhưng tôi đã học được rất nhiều kinh nghiệm':",
                            "options": [
                                "虽然这份工作很辛苦，但是我学到了很多经验。",
                                "虽然这份工作很辛苦，所以我学到了很多经历。",
                                "尽管这份工作很辛苦，因此我学到经验。",
                                "因为这份工作很辛苦，但是我学到了很多经验。",
                            ],
                            "correct_answer": "虽然这份工作很辛苦，但是我学到了很多经验。",
                            "explanation_vi": "Cặp nhượng bộ chuẩn 虽然…但是…, kinh nghiệm tích lũy dùng 经验 (không dùng 经历).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Trong câu '与其抱怨环境，不如先改变自己。', thái độ của người nói là gì?",
                            "options": [
                                "Khuyên nên chủ động thay đổi bản thân thay vì than vãn hoàn cảnh",
                                "Đồng ý rằng nên than vãn hoàn cảnh trước",
                                "Cho rằng bản thân không thể thay đổi",
                                "Chê bai môi trường sống hiện tại",
                            ],
                            "correct_answer": "Khuyên nên chủ động thay đổi bản thân thay vì than vãn hoàn cảnh",
                            "explanation_vi": "Cấu trúc '与其 A，不如 B' = 'Thay vì làm A, chi bằng làm B' (nhấn mạnh chọn B).",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b3-u2-l2-hsk30-reading-inference-translation",
                    "title": "Kiểm tra Chặng 8 (Tốt nghiệp Sơ cấp HSK 3.0): Từ dễ nhầm, Suy luận & Dịch thuật",
                    "summary": "Cột mốc lớn kết thúc toàn bộ Giai đoạn Sơ cấp HSK 3.0 (Cấp 1–3 • HSK 4). Đạt >= 80% để tiến lên Giai đoạn Trung cấp HSK 5–6!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 30,
                    "is_gatekeeper": True,
                    "xp_reward": 180,
                    "skill_tags": ["zh_reading_inference", "zh_translation_hsk30", "zh_hsk4_confusables"],
                    "exercise_title": "KIỂM TRA TỐT NGHIỆP SƠ CẤP HSK 3.0 (Chặng 8 • Pass >= 80%)",
                    "exercise_instr": "Hoàn thành bài kiểm tra Chặng 8 (>= 80%) để mở khóa Giai đoạn Trung cấp HSK 5–6 (Chặng 9)!",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 9: HSK3-L4-L6 UNIT 1 (Bài 25–27 + Kiểm tra Chặng 9)
        # ======================================================================
        {
            "level_code": "HSK3-L4-L6",
            "course_slug": "zh-hsk3-band4-6-unit-1-hsk56-synonyms-bingju",
            "course_title": "Chặng 9 (HSK 5–6): Từ Cận nghĩa, Văn phong Báo chí & Lỗi 病句 Cơ bản",
            "course_desc": "Bước vào Giai đoạn Trung cấp HSK 3.0 (Cấp 4–6): phân biệt sắc thái từ cận nghĩa HSK 5, văn viết báo chí 书面语 và nhận diện 病句 cơ bản.",
            "course_order": 1,
            "estimated_minutes": 100,
            "lessons": [
                {
                    "slug": "zh-hsk3-b4-6-u1-l1-synonyms-and-chengyu",
                    "title": "Bài 25: Phân biệt Từ Cận Nghĩa HSK 5 & Ứng dụng Thành Ngữ 4 Chữ (成语)",
                    "summary": "Nắm rõ sắc thái sử dụng giữa các cặp từ cận nghĩa HSK 5 kinh điển (偶尔/偶然, 体现/表现, 从而/于是) và ứng dụng thành ngữ chuẩn ngữ cảnh.",
                    "lesson_type": "vocabulary",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 110,
                    "skill_tags": ["zh_hsk5_synonyms", "zh_chengyu_usage"],
                },
                {
                    "slug": "zh-hsk3-b4-6-u1-l2-journalism-formal-written-style",
                    "title": "Bài 26: Đọc Báo chí, Công nghệ & Cấu trúc Văn viết 书面语 (以 / 由 / 对…而言)",
                    "summary": "Chuyển đổi từ khẩu ngữ sang văn viết học thuật/báo chí HSK 5–6 với các khung cấu trúc 以…为…, 由…负责, 对…而言 và 不仅如此.",
                    "lesson_type": "reading",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 110,
                    "skill_tags": ["zh_hsk5_synonyms", "zh_reading_inference"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "4 Khung Cấu trúc Văn viết (书面语) xuất hiện liên tục trong HSK 5–6",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. 以 A 为 B (Lấy A làm B) & 对…而言 (Đối với… mà nói)",
                                        "formula": "以用户需求为核心 (Lấy nhu cầu người dùng làm cốt lõi) • 对年轻人而言，持续学习至关重要",
                                        "explanation_vi": "Thay vì nói khẩu ngữ '对年轻人来说', văn báo chí HSK 5–6 rất ưa dùng '对…而言'.",
                                    },
                                    {
                                        "rule_name": "2. 由 + Chủ thể + Động từ (Do ai đảm nhiệm / phụ trách)",
                                        "formula": "本次项目由市场部全权负责 (Dự án lần này do phòng Marketing toàn quyền phụ trách)",
                                        "explanation_vi": "由 nhấn mạnh đơn vị/cá nhân chịu trách nhiệm thực hiện, sắc thái trang trọng hơn 被 rất nhiều.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 26: Văn phong Báo chí & 书面语 HSK 5–6",
                    "exercise_instr": "Chọn khung cấu trúc văn viết chuẩn mực cho các câu báo chí và học thuật.",
                    "questions": [
                        {
                            "skill_tag": "zh_hsk5_synonyms",
                            "question": "Điền khung cấu trúc văn viết chuẩn: '这家科技公司一直___创新___发展动力。 (Luôn lấy đổi mới làm động lực phát triển)'",
                            "options": ["以 / 为", "由 / 为", "对 / 而", "把 / 做"],
                            "correct_answer": "以 / 为",
                            "explanation_vi": "Khung cố định văn viết: 以 A 为 B (lấy A làm B).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk5_synonyms",
                            "question": "Điền giới từ trang trọng: '此次国际会议___北京和上海两地共同主办。 (Do Bắc Kinh và Thượng Hải đồng tổ chức)'",
                            "options": ["由", "被", "从", "离"],
                            "correct_answer": "由",
                            "explanation_vi": "由 + Đơn vị + 主办/负责 diễn đạt 'do ai đảm nhiệm/tổ chức'.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Cụm văn viết '对人工智能的发展而言' tương đương với cách nói khẩu ngữ nào?",
                            "options": [
                                "对人工智能的发展来说",
                                "因为人工智能的发展",
                                "虽然人工智能发展了",
                                "把人工智能发展起来",
                            ],
                            "correct_answer": "对人工智能的发展来说",
                            "explanation_vi": "对…而言 là phiên bản trang trọng của 对…来说 (đối với… mà nói).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_hsk5_synonyms",
                            "question": "Trong câu báo chí '新能源汽车不仅环保，___使用成本更低。', từ nối văn viết nào tự nhiên nhất?",
                            "options": ["而且", "可是", "否则", "于是"],
                            "correct_answer": "而且",
                            "explanation_vi": "不仅…而且… diễn đạt quan hệ tăng tiến trong văn nghị luận/báo chí.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b4-6-u1-l3-bingju-foundations",
                    "title": "Bài 27: Chẩn đoán Lỗi câu sai 病句 Cơ bản (Thiếu chủ ngữ & Phối hợp sai 搭配不当)",
                    "summary": "Luyện mắt nhìn nhanh 2 dạng lỗi chiếm hơn 50% đề HSK 6 Đọc Phần 1 (病句): cặp giới từ làm mất chủ ngữ (通过…使…) và phối hợp động–tân ngữ sai.",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 115,
                    "skill_tags": ["zh_hsk6_bingju"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "2 Công thức Bắt lỗi 病句 Nhanh trong 5 Giây (HSK 6)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Bẫy Mất Chủ ngữ (缺主语): 通过/由于/随着… + 使/让/令…",
                                        "formula": "SAI: 通过这次学习，使我提高了水平。 → ĐÚNG: 这次学习使我提高了水平。(hoặc bỏ 使)",
                                        "explanation_vi": "Hễ thấy đầu câu có 通过/经过/由于/在…下 mà giữa câu lại có 使/让/令, 95% đó là câu SAI thiếu chủ ngữ!",
                                    },
                                    {
                                        "rule_name": "2. Bẫy Phối hợp Động–Tân ngữ sai (搭配不当)",
                                        "formula": "SAI: 提高态度 / 培养习惯 / 看到声音 → ĐÚNG: 端正态度 / 养成习惯 / 听到声音",
                                        "explanation_vi": "Đọc kỹ cặp Động từ + Danh từ trung tâm cuối cụm (đặc biệt khi một động từ điều khiển 2 tân ngữ nối bằng 和/与!).",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 27: Bắt lỗi 病句 Cơ bản HSK 6",
                    "exercise_instr": "Phát hiện nhanh câu bị lỗi 病句 hoặc sửa câu cho chuẩn xác.",
                    "questions": [
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Tìm câu BỊ LỖI 病句 (thiếu chủ ngữ) trong 4 câu sau:",
                            "options": [
                                "经过大家的共同努力，使这项工程提前完成了。",
                                "大家的共同努力使这项工程提前完成了。",
                                "经过大家的共同努力，这项工程提前完成了。",
                                "这项工程在大家的共同努力下提前完成了。",
                            ],
                            "correct_answer": "经过大家的共同努力，使这项工程提前完成了。",
                            "explanation_vi": "Dùng đồng thời '经过…' và '使…' làm mất chủ ngữ của cả câu.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Câu '这次活动不仅丰富了同学们的知识，而且提高了大家的写作水平。' có đúng phối hợp từ không?",
                            "options": [
                                "ĐÚNG hoàn toàn (丰富+知识 và 提高+水平 đều chuẩn)",
                                "SAI vì 丰富 không đi với 知识",
                                "SAI vì 提高 không đi với 水平",
                                "SAI vì thiếu chủ ngữ",
                            ],
                            "correct_answer": "ĐÚNG hoàn toàn (丰富+知识 và 提高+水平 đều chuẩn)",
                            "explanation_vi": "丰富知识 (làm phong phú kiến thức) và 提高水平 (nâng cao trình độ) là hai cặp phối hợp chuẩn mực.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Tìm câu BỊ LỖI phối hợp động–tân ngữ (搭配不当):",
                            "options": [
                                "我们必须改善学习效率和工作方法。",
                                "我们必须提高学习效率，改进工作方法。",
                                "通过阅读，我们可以开阔眼界。",
                                "他从小就养成了独立思考的好习惯。",
                            ],
                            "correct_answer": "我们必须改善学习效率和工作方法。",
                            "explanation_vi": "'改善' (cải thiện điều kiện/cuộc sống) không phối hợp với '效率' (hiệu suất → 提高效率) hay '方法' (phương pháp → 改进方法).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Tìm câu BỊ LỖI thừa từ phủ định (否定不当):",
                            "options": [
                                "为了防止此类事故不再发生，公司加强了安全检查。",
                                "为了防止此类事故再次发生，公司加强了安全检查。",
                                "谁也不能否认科学技术带来的巨大便利。",
                                "切忌在图书馆内大声喧哗。",
                            ],
                            "correct_answer": "为了防止此类事故不再发生，公司加强了安全检查。",
                            "explanation_vi": "Động từ '防止' (phòng tránh) bản thân đã mang nghĩa phủ định; thêm '不再' thành phủ định kép sai nghĩa (tránh không xảy ra = muốn xảy ra!).",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b4-6-u1-l2-hsk6-bingju-mastery",
                    "title": "Kiểm tra Chặng 9: Từ cận nghĩa HSK 5, Văn viết & Chẩn đoán 病句",
                    "summary": "Bài kiểm tra định kỳ sau Bài 25–27. Đạt >= 80% để hoàn tất Chặng 9 và mở khóa Chặng 10 (Thành ngữ 4 chữ & 病句 nâng cao)!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 25,
                    "is_gatekeeper": True,
                    "xp_reward": 170,
                    "skill_tags": ["zh_hsk6_bingju", "zh_hsk5_synonyms"],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 9: Cận nghĩa & 病句 HSK 5–6 (Pass >= 80%)",
                    "exercise_instr": "Hoàn thành bài kiểm tra Chặng 9 (>= 80%) để mở khóa Chặng 10.",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 10: HSK3-L4-L6 UNIT 2 (Bài 28–30 + Kiểm tra Chặng 10 — Tốt nghiệp Trung cấp HSK 5–6)
        # ======================================================================
        {
            "level_code": "HSK3-L4-L6",
            "course_slug": "zh-hsk3-band4-6-unit-2-idioms-advanced-bingju",
            "course_title": "Chặng 10 (HSK 5–6): Thành ngữ 4 chữ, Tóm tắt 400 chữ & Tốt nghiệp Trung cấp",
            "course_desc": "Hoàn thiện giai đoạn Trung cấp HSK 3.0 (Cấp 4–6): thành ngữ 成语 khen/chê, kỹ thuật viết tóm tắt HSK 6 (缩写) và 病句 chuyên sâu.",
            "course_order": 2,
            "estimated_minutes": 100,
            "lessons": [
                {
                    "slug": "zh-hsk3-b4-6-u2-l1-chengyu-nuance-and-register",
                    "title": "Bài 28: Kho Thành Ngữ 4 Chữ (成语) Trọng điểm HSK 5–6 & Sắc thái Khen/Chê",
                    "summary": "Phân biệt sắc thái khen (褒义), chê (贬义) và tránh bẫy lặp nghĩa khi dùng thành ngữ trong đọc–viết HSK 5–6.",
                    "lesson_type": "vocabulary",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 120,
                    "skill_tags": ["zh_chengyu_usage", "zh_hsk5_synonyms"],
                },
                {
                    "slug": "zh-hsk3-b4-6-u2-l2-hsk6-summary-writing-400",
                    "title": "Bài 29: Kỹ thuật Tóm tắt Bài đọc 1000 → 400 chữ (缩写) & HSKK Trung cấp",
                    "summary": "Chiến thuật 10 phút đọc ghi nhớ 6 yếu tố cốt lõi (5W1H), lược bỏ hội thoại rườm rà và viết lại mạch lạc trong 35 phút của bài thi Viết HSK 6.",
                    "lesson_type": "writing",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 120,
                    "skill_tags": ["zh_reading_inference", "zh_hsk5_synonyms"],
                    "skill_focus": "writing",
                    "contents": [
                        {
                            "title": "Chiến thuật 4 Bước Phá đảo Bài Viết Tóm tắt HSK 6 (缩写)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Nguyên tắc Vàng trong 10 phút đọc đề (KHÔNG được ghi chép)",
                                        "formula": "Nhớ khung 6 yếu tố: Nhân vật chính (谁) • Bối cảnh (何时何地) • Khởi nguồn mâu thuẫn (起因) • Diễn biến chính (经过) • Bước ngoặt/Cao trào (转折) • Kết cục & Thông điệp (结果)",
                                        "explanation_vi": "Tuyệt đối KHÔNG thêm bình luận cá nhân ('我认为…'), luôn giữ ngôi kể thứ 3 khách quan giống nguyên tác!",
                                    },
                                    {
                                        "rule_name": "2. Kỹ thuật nén hội thoại trực tiếp → lời kể gián tiếp",
                                        "formula": "Nguyên tác 80 chữ đối thoại dài → Nén thành 1 câu: '他婉拒了对方的邀请，并解释了自己坚持创业的原因。'",
                                        "explanation_vi": "Biến các đoạn tả cảnh, hội thoại qua lại thành câu trần thuật súc tích giúp độ dài rơi chuẩn vào vùng đẹp 380–420 chữ Hán.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 29: Chiến thuật Tóm tắt HSK 6 (缩写)",
                    "exercise_instr": "Kiểm tra các quy tắc chấm điểm và kỹ thuật nén văn bản HSK 6.",
                    "questions": [
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Lỗi nào sau đây bị trừ điểm NẶNG nhất trong bài Viết tóm tắt HSK 6 (缩写)?",
                            "options": [
                                "Viết thêm nhận xét, quan điểm cá nhân ('我觉得这个故事很有道理…') thay vì tóm tắt khách quan",
                                "Đặt tiêu đề ngắn gọn phản ánh đúng nội dung truyện",
                                "Chuyển lời thoại trực tiếp thành lời kể gián tiếp",
                                "Chia bài tóm tắt thành 3–4 đoạn rõ ràng theo diễn biến",
                            ],
                            "correct_answer": "Viết thêm nhận xét, quan điểm cá nhân ('我觉得这个故事很有道理…') thay vì tóm tắt khách quan",
                            "explanation_vi": "HSK 6 缩写 là bài tóm tắt khách quan, nghiêm cấm thêm bình luận chủ quan hoặc thay đổi nội dung gốc.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Độ dài mục tiêu lý tưởng nhất cho bài Viết tóm tắt HSK 6 là bao nhiêu chữ Hán?",
                            "options": ["Khoảng 400 chữ Hán (từ 380–430 chữ)", "150 chữ Hán", "800 chữ Hán", "80 chữ Hán"],
                            "correct_answer": "Khoảng 400 chữ Hán (từ 380–430 chữ)",
                            "explanation_vi": "Yêu cầu chính thức của HSK 6 缩写 là tóm tắt bài đọc ~1000 chữ xuống khoảng 400 chữ Hán.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_hsk5_synonyms",
                            "question": "Câu chuyển ý nào phù hợp nhất để kết nối bước ngoặt câu chuyện trong văn tóm tắt?",
                            "options": [
                                "出乎意料的是，这件事竟然彻底改变了他的命运。",
                                "我觉得这件事超级好玩儿，你们说对不对？",
                                "下面我给大家讲一个非常好听的故事。",
                                "以上是我个人的全部看法和建议。",
                            ],
                            "correct_answer": "出乎意料的是，这件事竟然彻底改变了他的命运。",
                            "explanation_vi": "Văn phong khách quan, mạch lạc, giữ đúng ngôi thứ 3 kể chuyện.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_reading_inference",
                            "question": "Trong 10 phút đọc văn bản gốc của HSK 6, điều gì nên ưu tiên nhớ TRƯỚC TIÊN?",
                            "options": [
                                "Tên nhân vật chính, mạch sự kiện nhân–quả và kết cục câu chuyện",
                                "Học thuộc lòng từng dấu phẩy của đoạn 1",
                                "Đếm chính xác bài gốc có bao nhiêu câu",
                                "Ghi nhớ các tính từ miêu tả thời tiết phụ",
                            ],
                            "correct_answer": "Tên nhân vật chính, mạch sự kiện nhân–quả và kết cục câu chuyện",
                            "explanation_vi": "Nắm chắc xương sống nhân vật + nguyên nhân + bước ngoặt + kết quả đảm bảo không bỏ sót ý chính nào.",
                            "mistake_type": "vocabulary",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b4-6-u2-l3-bingju-advanced-traps",
                    "title": "Bài 30: Bẫy 病句 Nâng cao HSK 6 (句式杂糅 Trộn cấu trúc & 两面对一面)",
                    "summary": "Nhận diện hai loại bẫy 病句 khó nhất ở HSK 6: trộn 2 mẫu câu làm một (句式杂糅) và mất cân xứng 2 mặt–1 mặt (能否 / 是否 đối với vế đơn).",
                    "lesson_type": "grammar",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 125,
                    "skill_tags": ["zh_hsk6_bingju"],
                    "skill_focus": "grammar",
                    "contents": [
                        {
                            "title": "2 Dạng Bẫy 病句 Cao cấp HSK 6 Cần Thuộc Lòng",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Trộn cấu trúc (句式杂糅) — 3 cặp trộn hay ra đề nhất",
                                        "formula": "SAI: 原因是…造成的 (trộn 原因是… & 是由…造成的) • SAI: 本着…为原则 (trộn 本着…原则 & 以…为原则) • SAI: 深受…所欢迎",
                                        "explanation_vi": "Chỉ chọn ĐÚNG MỘT khung cấu trúc, không ghép đầu khung này vào đuôi khung kia!",
                                    },
                                    {
                                        "rule_name": "2. Mất cân xứng Hai mặt – Một mặt (两面对一面)",
                                        "formula": "SAI: 能否坚持锻炼，是身体健康的关键。(2 mặt '能否' vs 1 mặt '健康') → ĐÚNG: 坚持锻炼是身体健康的关键 (hoặc 能否…决定着能否…)",
                                        "explanation_vi": "Hễ thấy từ 2 mặt (能否, 是否, 好坏, 胜败, 高低), lập tức kiểm tra vế còn lại có tương ứng 2 mặt hay không!",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 30: Phá bẫy 句式杂糅 & 两面对一面",
                    "exercise_instr": "Phát hiện chính xác lỗi câu sai nâng cao HSK 6 trước khi vào Kiểm tra Tốt nghiệp Trung cấp!",
                    "questions": [
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Tìm câu BỊ LỖI trộn cấu trúc (句式杂糅):",
                            "options": [
                                "这次事故发生的原因主要是由于司机疲劳驾驶造成的。",
                                "这次事故主要是由于司机疲劳驾驶造成的。",
                                "这次事故发生的主要原因是司机疲劳驾驶。",
                                "司机疲劳驾驶是造成这次事故的主要原因。",
                            ],
                            "correct_answer": "这次事故发生的原因主要是由于司机疲劳驾驶造成的。",
                            "explanation_vi": "Trộn 2 cấu trúc '原因是…' và '是由于…造成的'.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Tìm câu BỊ LỖI mất cân xứng hai mặt – một mặt (两面对一面):",
                            "options": [
                                "是否具备团队合作精神，是项目取得成功的重要条件。",
                                "具备团队合作精神，是项目取得成功的重要条件。",
                                "是否具备团队合作精神，直接影响着项目能否取得成功。",
                                "良好的团队合作能够显著提高项目成功率。",
                            ],
                            "correct_answer": "是否具备团队合作精神，是项目取得成功的重要条件。",
                            "explanation_vi": "Vế đầu có 2 mặt '是否' nhưng vế sau chỉ có 1 mặt tích cực '取得成功'.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Sửa câu sai '这款产品深受广大消费者的欢迎所喜爱' thành câu chuẩn:",
                            "options": [
                                "这款产品深受广大消费者的欢迎。",
                                "这款产品深受广大消费者所欢迎。",
                                "这款产品为广大消费者深受喜爱。",
                                "这款产品把广大消费者深受喜爱。",
                            ],
                            "correct_answer": "这款产品深受广大消费者的欢迎。",
                            "explanation_vi": "Hoặc dùng '深受…的欢迎', hoặc '为…所欢迎', không trộn cả 深受 và 所.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_hsk6_bingju",
                            "question": "Câu nào sau đây ĐÚNG ngữ pháp 100%?",
                            "options": [
                                "我们以诚实守信为原则，赢得了客户的长期信任。",
                                "我们本着诚实守信为原则，赢得了客户的信任。",
                                "学习成绩的好坏，完全取决于刻苦努力。",
                                "据调查显示表明，电子阅读正日益普及。",
                            ],
                            "correct_answer": "我们以诚实守信为原则，赢得了客户的长期信任。",
                            "explanation_vi": "Khung chuẩn '以…为原则'; các câu kia lần lượt dính 句式杂糅 (本着…为原则, 据…显示表明) và 两面对一面 (好坏 vs 刻苦努力).",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b4-6-u2-l2-advanced-bingju-structures",
                    "title": "Kiểm tra Chặng 10 (Tốt nghiệp Trung cấp HSK 5–6): Thành ngữ & 病句 Chuyên sâu",
                    "summary": "Cột mốc lớn kết thúc Giai đoạn Trung cấp HSK 3.0 (Cấp 4–6). Đạt >= 80% để mở khóa Đỉnh cao HSK 7–9!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 30,
                    "is_gatekeeper": True,
                    "xp_reward": 200,
                    "skill_tags": ["zh_hsk6_bingju", "zh_chengyu_usage"],
                    "exercise_title": "KIỂM TRA TỐT NGHIỆP TRUNG CẤP HSK 5–6 (Chặng 10 • Pass >= 80%)",
                    "exercise_instr": "Hoàn thành bài kiểm tra Chặng 10 (>= 80%) để mở khóa Giai đoạn Cao cấp HSK 7–9 (Chặng 11)!",
                },
            ],
        },
        # ======================================================================
        # CHẶNG 11: HSK3-L7-L9 UNIT 1 (Bài 31–33 + Kiểm tra Chặng 11)
        # ======================================================================
        {
            "level_code": "HSK3-L7-L9",
            "course_slug": "zh-hsk3-band7-9-unit-1-academic-bct-interpretation",
            "course_title": "Chặng 11 (HSK 7–9): Học thuật, Hư từ Văn ngôn hiện đại & Biện luận HSKK Cao cấp",
            "course_desc": "Giai đoạn Cao cấp HSK 3.0 (Cấp 7–9): tư duy lập luận học thuật, hư từ văn ngôn trong báo chí và kỹ năng trình bày biện luận 2,5 phút.",
            "course_order": 1,
            "estimated_minutes": 105,
            "lessons": [
                {
                    "slug": "zh-hsk3-b7-9-u1-l1-academic-bct-hskk-advanced",
                    "title": "Bài 31: Văn phong Học thuật, Lập luận Xã hội & Biện luận HSKK Cao cấp 2,5 phút",
                    "summary": "Xây dựng cấu trúc bài biện luận thuyết phục (Luận điểm → Dẫn chứng đa chiều → Phản biện → Đúc kết) và dùng từ vựng học thuật HSK 7–9.",
                    "lesson_type": "speaking",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 130,
                    "skill_tags": ["zh_academic_discourse", "zh_hskk_advanced"],
                    "exercise_title": "Luyện tập Bài 31: Tư duy Học thuật & Biện luận HSK 7–9",
                    "exercise_instr": "Hoàn thành bài tập củng cố để chuyển sang Bài 32.",
                },
                {
                    "slug": "zh-hsk3-b7-9-u1-l2-classical-chinese-in-modern-news",
                    "title": "Bài 32: Hư từ Văn ngôn trong Báo chí hiện đại (之 / 其 / 以 / 所 / 而)",
                    "summary": "Đọc thông hiểu thạo báo chí, xã luận và tài liệu chuyên ngành HSK 7–9 nhờ nắm chắc 5 hư từ văn ngôn rút gọn phổ biến nhất.",
                    "lesson_type": "reading",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 130,
                    "skill_tags": ["zh_academic_discourse", "zh_reading_inference"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "5 Hư từ Văn ngôn xuất hiện mọi nơi trong HSK 7–9",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. 之 (≈ 的 / đại từ thay thế) & 其 (≈ 他的 / 它的 / 其中的)",
                                        "formula": "换言之 (Nói cách khác) • 除此之外 (Ngoài điều đó ra) • 尤其 (Đặc biệt là) • 各抒己见，各取其长",
                                        "explanation_vi": "Hiểu 之 và 其 giúp giải mã ngay 70% cấu trúc cô đọng trong đề đọc báo chí HSK 7–9.",
                                    },
                                    {
                                        "rule_name": "2. 所 + Động từ (danh từ hóa hành động) & 而 (nối đẳng lập / chuyển ngoặt)",
                                        "formula": "众所周知 (Mọi người đều biết) • 所取得的成就 (những thành tựu đạt được) • 简而言之 (Nói ngắn gọn) • 华而不实 (Hào nhoáng nhưng thiếu thực chất)",
                                        "explanation_vi": "Trong thành ngữ và văn học thuật, 而 có thể mang nghĩa 'mà/và' hoặc 'nhưng' tùy hai vế đồng chiều hay tương phản.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 32: Hư từ Văn ngôn hiện đại (HSK 7–9)",
                    "exercise_instr": "Chọn cách hiểu và ứng dụng chuẩn của 之, 其, 所, 而.",
                    "questions": [
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Cụm văn ngôn '换言之 (huàn yán zhī)' trong bài bình luận mang nghĩa gì?",
                            "options": [
                                "Nói cách khác (= 换句话说)",
                                "Tóm lại một câu",
                                "Trái lại hoàn toàn",
                                "Theo thống kê mới nhất",
                            ],
                            "correct_answer": "Nói cách khác (= 换句话说)",
                            "explanation_vi": "换 (đổi) + 言 (lời) + 之 (nó) = Nói cách khác.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Trong cụm '华而不实 (bên ngoài hào nhoáng nhưng thiếu thực chất)', chữ '而' biểu thị quan hệ gì?",
                            "options": ["Chuyển ngoặt / tương phản (nhưng)", "Nhân quả (vì vậy)", "Giả thiết (nếu như)", "Điều kiện (chỉ cần)"],
                            "correct_answer": "Chuyển ngoặt / tương phản (nhưng)",
                            "explanation_vi": "华 (hoa mỹ) tương phản với 不实 (không thực chất) → 而 mang nghĩa 'nhưng'.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Chữ '其' trong câu '这项政策有利有弊，我们应客观分析其长远影响。' thay thế cho cụm nào?",
                            "options": ["这项政策的 (của chính sách này)", "我们的 (của chúng tôi)", "过去的 (của quá khứ)", "其他人的 (của người khác)"],
                            "correct_answer": "这项政策的 (của chính sách này)",
                            "explanation_vi": "其 đóng vai trò đại từ sở hữu quy chiếu về chủ đề vừa nêu ở vế trước (这项政策).",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Điền hư từ tạo cụm danh từ chuẩn văn viết: '这份报告总结了团队过去一年___取得的突破性进展。'",
                            "options": ["所", "被", "把", "将"],
                            "correct_answer": "所",
                            "explanation_vi": "所 + Động từ + 的 + Danh từ (所取得的进展 = những tiến triển đã đạt được).",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b7-9-u1-l3-academic-essay-cohesion",
                    "title": "Bài 33: Lập luận Học thuật, Phân tích Biểu đồ & Viết Báo cáo Chuyên đề HSK 7–9",
                    "summary": "Nắm vững bộ từ vựng miêu tả xu hướng số liệu (呈上升趋势 / 显著增长 / 占比) và cấu trúc bài nghị luận học thuật 600 chữ chuẩn HSK 7–9.",
                    "lesson_type": "writing",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 135,
                    "skill_tags": ["zh_academic_discourse", "zh_translation_hsk30"],
                    "skill_focus": "writing",
                    "contents": [
                        {
                            "title": "Khung Viết Phân tích Biểu đồ & Nghị luận Học thuật HSK 7–9",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Bộ động từ mô tả Biểu đồ & Số liệu chuẩn xác",
                                        "formula": "呈上升/下降趋势 (có xu hướng tăng/giảm) • 占比达…% (chiếm tỷ trọng đạt…) • 同比增长 (tăng so với cùng kỳ năm ngoái) • 趋于平稳 (dần ổn định)",
                                        "explanation_vi": "HSK 7–9 Phần Viết 1 yêu cầu mô tả biểu đồ/bảng số liệu khách quan trong ~200 chữ bằng ngôn ngữ thống kê chuẩn.",
                                    },
                                    {
                                        "rule_name": "2. Chuỗi từ liên kết đoạn học thuật",
                                        "formula": "首先 / 诚然 (thừa nhận một mặt) → 然而 / 不可忽视的是 (phản biện sâu) → 综上所述 / 归根结底 (tổng kết nâng tầm)",
                                        "explanation_vi": "Sử dụng '诚然…然而…' (quả thực… tuy nhiên…) cho thấy tư duy phản biện đa chiều cấp độ C2.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 33: Phân tích Biểu đồ & Nghị luận HSK 7–9",
                    "exercise_instr": "Chọn cách diễn đạt học thuật và thống kê chuẩn xác nhất.",
                    "questions": [
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Thuật ngữ kinh tế–thống kê '同比增长 12%' có nghĩa chính xác là gì?",
                            "options": [
                                "Tăng 12% so với cùng kỳ năm ngoái",
                                "Giảm 12% so với tháng trước",
                                "Chiếm tỷ lệ 12% tổng thị trường",
                                "Tăng 12 lần trong 10 năm",
                            ],
                            "correct_answer": "Tăng 12% so với cùng kỳ năm ngoái",
                            "explanation_vi": "同比 (đồng tỷ) = so với cùng kỳ năm trước; 环比 = so với kỳ liền trước (tháng/quý trước).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Cặp từ nối nào thể hiện tư duy nhượng bộ–phản biện sắc bén nhất trong văn nghị luận HSK 7–9?",
                            "options": [
                                "诚然…，然而不可忽视的是…",
                                "然后…，最后还有…",
                                "因为…，而且还…",
                                "一边…，一边…",
                            ],
                            "correct_answer": "诚然…，然而不可忽视的是…",
                            "explanation_vi": "'诚然' thừa nhận khía cạnh hợp lý, tiếp nối bằng '然而不可忽视的是' (tuy nhiên điều không thể bỏ qua là) tạo lập luận rất chặt.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Điền cụm từ chuẩn học thuật: '从图表数据可以看出，近五年在线教育用户规模___。'",
                            "options": ["呈稳步上升趋势", "很上去得快", "变得越来越多很大", "在上面走着"],
                            "correct_answer": "呈稳步上升趋势",
                            "explanation_vi": "呈 + [Trạng thái] + 趋势 là mẫu câu chuẩn mực nhất để mô tả xu hướng biểu đồ.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Cụm mở đầu đoạn kết luận trang trọng nhất cho bài luận 600 chữ HSK 7–9 là:",
                            "options": ["综上所述，", "好啦，不说了，", "我觉得就这样吧，", "差不多就是这些，"],
                            "correct_answer": "综上所述，",
                            "explanation_vi": "综上所述 (Tổng hợp những điều đã trình bày ở trên) là cụm chốt bài học thuật tiêu chuẩn.",
                            "mistake_type": "vocabulary",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b7-9-u1-checkpoint-11",
                    "title": "Kiểm tra Chặng 11: Học thuật HSK 7–9, Hư từ Văn ngôn & Phân tích Số liệu",
                    "summary": "Bài kiểm tra định kỳ sau Bài 31–33. Đạt >= 80% để hoàn tất Chặng 11 và bước vào Chặng cuối cùng — Chặng 12 (Thương mại BCT & Biên Phiên dịch)!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 30,
                    "is_gatekeeper": True,
                    "xp_reward": 220,
                    "skill_tags": ["zh_academic_discourse", "zh_hskk_advanced", "zh_reading_inference"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "Tổng ôn Chặng 11 (HSK 7–9 Học thuật)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "Chuẩn đầu ra Chặng 11",
                                        "formula": "Lập luận phản biện (诚然…然而…) • Hư từ văn ngôn (之/其/所/而) • Mô tả số liệu biểu đồ (同比增长 / 呈…趋势 / 综上所述)",
                                        "explanation_vi": "Hoàn thành >= 80% để mở khóa Chặng 12 — Chặng về đích của toàn bộ lộ trình Tiếng Trung!",
                                    }
                                ]
                            },
                        }
                    ],
                    "exercise_title": "BÀI KIỂM TRA CHẶNG 11: Học thuật & Văn ngôn HSK 7–9 (Pass >= 80%)",
                    "exercise_instr": "Hoàn thành 5 câu kiểm tra tổng hợp Chặng 11 (>= 80%) để mở khóa Chặng 12.",
                    "questions": [
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Câu '综上所述，技术创新固然重要，但制度保障同样不可或缺。' sử dụng cặp nhượng bộ trang trọng nào?",
                            "options": ["固然…，但…", "不仅…，而且…", "既然…，就…", "只要…，就…"],
                            "correct_answer": "固然…，但…",
                            "explanation_vi": "固然…但… (tuy quả thật là… nhưng…) là cặp liên từ nghị luận học thuật đặc trưng cấp độ HSK 7–9.",
                            "mistake_type": "grammar",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Điền hư từ văn ngôn chuẩn vào thành ngữ báo chí: '众所周___，气候变化是全人类共同面临的挑战。'",
                            "options": ["知 (众所周知)", "之", "其", "而"],
                            "correct_answer": "知 (众所周知)",
                            "explanation_vi": "众所周知 (chúng sở chu tri) = mọi người đều biết rõ.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Phân biệt '同比' và '环比' trong báo cáo kinh tế:",
                            "options": [
                                "同比 so với cùng kỳ năm trước • 环比 so với kỳ liền kề ngay trước đó",
                                "Cả hai đều có nghĩa là so với tháng trước",
                                "同比 chỉ giảm • 环比 chỉ tăng",
                                "同比 dùng cho dân số • 环比 dùng cho thời tiết",
                            ],
                            "correct_answer": "同比 so với cùng kỳ năm trước • 环比 so với kỳ liền kề ngay trước đó",
                            "explanation_vi": "同比 (YoY — Year over Year) và 环比 (MoM/QoQ — Period over Period).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Cụm '简而言之' đồng nghĩa với cách diễn đạt nào?",
                            "options": [
                                "简单来说 (Nói ngắn gọn là)",
                                "换句话说 (Nói cách khác)",
                                "与此相反 (Ngược lại với điều này)",
                                "总有一天 (Sẽ có một ngày)",
                            ],
                            "correct_answer": "简单来说 (Nói ngắn gọn là)",
                            "explanation_vi": "简而言之 = 简单来说 (nói tóm gọn lại).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_hskk_advanced",
                            "question": "Khi phản biện trong bài nói HSKK Cao cấp 2,5 phút, cấu trúc nào giúp bài nói đạt điểm mạch lạc cao nhất?",
                            "options": [
                                "Mở bài nêu lập trường rõ → 2 luận điểm kèm ví dụ thực tế → Xét mặt trái/phản biện → Kết luận nâng tầm",
                                "Chỉ liệt kê thật nhiều từ mới không cần ví dụ",
                                "Lặp lại đề bài nhiều lần cho đủ thời gian",
                                "Bỏ qua lập trường để tránh gây tranh cãi",
                            ],
                            "correct_answer": "Mở bài nêu lập trường rõ → 2 luận điểm kèm ví dụ thực tế → Xét mặt trái/phản biện → Kết luận nâng tầm",
                            "explanation_vi": "Cấu trúc 'Tổng – Phân – Phản biện – Tổng' là tiêu chuẩn vàng của HSKK Cao cấp.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
            ],
        },
        # ======================================================================
        # CHẶNG 12: HSK3-L7-L9 UNIT 2 (Bài 34–36 + Kiểm tra Chặng 12 — Chinh phục HSK 7–9)
        # ======================================================================
        {
            "level_code": "HSK3-L7-L9",
            "course_slug": "zh-hsk3-band7-9-unit-2-bct-negotiation-translation",
            "course_title": "Chặng 12 (HSK 7–9): Thương mại BCT, Thời sự Kinh tế & Biên Phiên dịch Đỉnh cao",
            "course_desc": "Chặng về đích: Tiếng Trung thương mại BCT (Email, Hợp đồng, Đàm phán), thời sự kinh tế số và kỹ năng biên phiên dịch Việt–Trung chuyên nghiệp.",
            "course_order": 2,
            "estimated_minutes": 110,
            "lessons": [
                {
                    "slug": "zh-hsk3-b7-9-u2-l1-bct-business-email-negotiation",
                    "title": "Bài 34: Tiếng Trung Thương mại BCT (Email, Báo giá, Hợp đồng & Đàm phán)",
                    "summary": "Làm chủ thuật ngữ và văn phong thư tín thương mại BCT: 贵公司, 报价单, 交货期, 违约金, 互利共赢 và đàm phán điều khoản.",
                    "lesson_type": "writing",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 140,
                    "skill_tags": ["zh_bct_business", "zh_academic_discourse"],
                },
                {
                    "slug": "zh-hsk3-b7-9-u2-l2-economy-tech-current-affairs",
                    "title": "Bài 35: Kinh tế Số, Thương mại Xuyên biên giới & Thời sự Quốc tế",
                    "summary": "Cập nhật hệ thuật ngữ thời sự hiện đại: 跨境电商 (TMĐT xuyên biên giới), 供应链 (chuỗi cung ứng), 人工智能 (AI), 绿色转型 (chuyển đổi xanh).",
                    "lesson_type": "reading",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 140,
                    "skill_tags": ["zh_bct_business", "zh_translation_hsk30"],
                    "skill_focus": "reading",
                    "contents": [
                        {
                            "title": "Thuật ngữ Thời sự Kinh tế – Công nghệ (HSK 7–9 & BCT)",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Nhóm Thương mại & Chuỗi cung ứng",
                                        "formula": "跨境电商 (TMĐT xuyên biên giới) • 供应链韧性 (khả năng chống chịu của chuỗi cung ứng) • 关税优惠 (ưu đãi thuế quan) • 营商环境 (môi trường kinh doanh)",
                                        "explanation_vi": "Đây là nhóm từ cốt lõi trong tin tức kinh tế Trung–Việt và bài đọc hiểu HSK 7–9.",
                                    },
                                    {
                                        "rule_name": "2. Nhóm Công nghệ & Phát triển bền vững",
                                        "formula": "数字化转型 (chuyển đổi số) • 碳中和 (trung hòa carbon) • 可持续发展 (phát triển bền vững) • 知识产权 (quyền sở hữu trí tuệ)",
                                        "explanation_vi": "Ghi nhớ gốc âm Hán–Việt giúp người Việt học nhanh gấp 3 lần nhóm thuật ngữ này (VD: 知识产权 = Tri thức sản quyền → Sở hữu trí tuệ).",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 35: Thuật ngữ Kinh tế Số & Thời sự",
                    "exercise_instr": "Chọn bản dịch và cách dùng thuật ngữ kinh tế–công nghệ chính xác.",
                    "questions": [
                        {
                            "skill_tag": "zh_bct_business",
                            "question": "Thuật ngữ '跨境电商 (kuàjìng diànshāng)' mang nghĩa là gì?",
                            "options": [
                                "Thương mại điện tử xuyên biên giới",
                                "Thanh toán tiền mặt nội địa",
                                "Vận tải đường sắt trong nước",
                                "Quảng cáo truyền hình truyền thống",
                            ],
                            "correct_answer": "Thương mại điện tử xuyên biên giới",
                            "explanation_vi": "跨境 (vượt biên giới) + 电商 (thương mại điện tử).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_bct_business",
                            "question": "Cụm từ '营商环境 (yíngshāng huánjìng)' trong báo cáo kinh tế được dịch sang tiếng Việt chuẩn nhất là:",
                            "options": [
                                "Môi trường kinh doanh",
                                "Cảnh quan du lịch",
                                "Môi trường học đường",
                                "Không gian văn phòng",
                            ],
                            "correct_answer": "Môi trường kinh doanh",
                            "explanation_vi": "优化营商环境 = Tối ưu hóa môi trường kinh doanh.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_translation_hsk30",
                            "question": "Chọn thuật ngữ tiếng Trung đúng cho 'Quyền sở hữu trí tuệ':",
                            "options": ["知识产权", "供应链", "碳中和", "违约金"],
                            "correct_answer": "知识产权",
                            "explanation_vi": "保护知识产权 = Bảo hộ quyền sở hữu trí tuệ.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_bct_business",
                            "question": "Câu '数字化转型有助于企业降本增效。' trong đó '降本增效' nghĩa là gì?",
                            "options": [
                                "Giảm chi phí, tăng hiệu suất (降低成本，提高效率)",
                                "Giảm nhân sự, tăng giờ làm",
                                "Giảm giá bán, tăng hàng tồn kho",
                                "Tăng chi phí đầu tư, giảm doanh thu",
                            ],
                            "correct_answer": "Giảm chi phí, tăng hiệu suất (降低成本，提高效率)",
                            "explanation_vi": "降本 (giảm chi phí) + 增效 (tăng hiệu quả) là từ viết tắt 4 chữ cực phổ biến trong kinh doanh hiện đại.",
                            "mistake_type": "vocabulary",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b7-9-u2-l3-vn-cn-interpretation-techniques",
                    "title": "Bài 36: Kỹ thuật Biên Phiên dịch Việt–Trung Chuyên nghiệp (Tách ý & Chuyển thể)",
                    "summary": "Bài học cuối cùng trước Đỉnh cao: tránh lỗi dịch word-by-word (dịch chết), kỹ năng tách câu dài, giữ sắc thái ngoại giao và xử lý cụm Hán–Việt giả bạn.",
                    "lesson_type": "writing",
                    "estimated_minutes": 25,
                    "is_gatekeeper": False,
                    "xp_reward": 145,
                    "skill_tags": ["zh_translation_hsk30", "zh_academic_discourse"],
                    "skill_focus": "writing",
                    "contents": [
                        {
                            "title": "3 Nguyên tắc Vàng Biên Phiên dịch Việt ↔ Trung Cấp độ Chuyên gia",
                            "content_type": "stroke_order_demo",
                            "body_json": {
                                "rules": [
                                    {
                                        "rule_name": "1. Cẩn trọng 'Từ Hán–Việt giả bạn' (False Friends)",
                                        "formula": "博士 (Tiến sĩ ≠ Bác sĩ) • 便宜 (Rẻ ≠ Tiện nghi) • 放心 (Yên tâm ≠ Phóng tâm) • 厉害 (Lợi hại/Giỏi ≠ Độc ác)",
                                        "explanation_vi": "Người Việt có lợi thế lớn nhờ âm Hán–Việt nhưng phải đặc biệt cảnh giác với nhóm từ dịch chuyển nghĩa giữa hai ngôn ngữ!",
                                    },
                                    {
                                        "rule_name": "2. Kỹ thuật Tách câu dài & Động từ hóa (Tiếng Trung ưa Động từ, Tiếng Việt/Anh ưa Danh từ)",
                                        "formula": "Tiếng Việt: 'Sự phát triển nhanh chóng của AI mang lại sự thay đổi lớn' → Tiếng Trung tự nhiên: '人工智能发展迅速，带来了深刻变革。'",
                                        "explanation_vi": "Tách thành các mệnh đề ngắn theo trục thời gian/nhân quả giúp bản dịch tiếng Trung sắc sảo như người bản xứ.",
                                    },
                                ]
                            },
                        }
                    ],
                    "exercise_title": "Luyện tập Bài 36: Kỹ thuật Biên Phiên dịch Việt–Trung",
                    "exercise_instr": "Hoàn thành 4 câu biên dịch để mở khóa Bài Kiểm Tra Đỉnh Cao Chặng 12!",
                    "questions": [
                        {
                            "skill_tag": "zh_translation_hsk30",
                            "question": "Cặp 'từ Hán–Việt giả bạn' nào sau đây được dịch ĐÚNG nghĩa tiếng Trung hiện đại?",
                            "options": [
                                "博士 = Tiến sĩ • 医生 = Bác sĩ • 方便 = Thuận tiện • 便宜 = Rẻ",
                                "博士 = Bác sĩ • 便宜 = Tiện nghi",
                                "小心 = Nhỏ bé • 放心 = Buông thả",
                                "关心 = Thương tâm • 热闹 = Nóng bức",
                            ],
                            "correct_answer": "博士 = Tiến sĩ • 医生 = Bác sĩ • 方便 = Thuận tiện • 便宜 = Rẻ",
                            "explanation_vi": "博士 là học vị Tiến sĩ (PhD); 便宜 đọc piányi nghĩa là rẻ.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_translation_hsk30",
                            "question": "Bản dịch tiếng Trung nào tự nhiên, đúng văn phong ngoại giao–kinh tế nhất cho câu 'Hai bên đã đạt được nhận thức chung quan trọng về việc tăng cường hợp tác'?",
                            "options": [
                                "双方就加强合作达成了重要共识。",
                                "两边得到了重要的共同认识关于合作。",
                                "两个人说话同意了互相帮助的事情。",
                                "双方把合作加强取得了认识。",
                            ],
                            "correct_answer": "双方就加强合作达成了重要共识。",
                            "explanation_vi": "Khung cố định ngoại giao: 就 + [Vấn đề] + 达成重要共识 (đạt được nhận thức chung quan trọng về...).",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_translation_hsk30",
                            "question": "Dịch sang tiếng Việt câu '越中两国山水相连，经贸合作潜力巨大。':",
                            "options": [
                                "Hai nước Việt–Trung núi liền núi, sông liền sông, tiềm năng hợp tác kinh tế–thương mại vô cùng to lớn.",
                                "Việt Nam và Trung Quốc có rất nhiều núi sông và cùng buôn bán lớn.",
                                "Hai nước có cảnh đẹp nên du lịch phát triển mạnh.",
                                "Hợp tác kinh tế giữa hai nước gặp nhiều thử thách về địa lý.",
                            ],
                            "correct_answer": "Hai nước Việt–Trung núi liền núi, sông liền sông, tiềm năng hợp tác kinh tế–thương mại vô cùng to lớn.",
                            "explanation_vi": "山水相连 dịch chuẩn ngoại giao Việt–Trung là 'núi liền núi, sông liền sông'; 潜力巨大 = tiềm năng to lớn.",
                            "mistake_type": "vocabulary",
                        },
                        {
                            "skill_tag": "zh_academic_discourse",
                            "question": "Khi phiên dịch nối tiếp (Consecutive Interpreting) một bài phát biểu dài, kỹ năng nào quan trọng nhất?",
                            "options": [
                                "Nắm bắt logic ý chính, ghi ký hiệu nhanh (note-taking) và diễn đạt tự nhiên ở ngôn ngữ đích",
                                "Cố dịch đúng từng từ theo đúng trật tự câu gốc",
                                "Ngắt lời diễn giả sau mỗi 3 chữ",
                                "Chỉ dịch các con số, bỏ qua quan điểm",
                            ],
                            "correct_answer": "Nắm bắt logic ý chính, ghi ký hiệu nhanh (note-taking) và diễn đạt tự nhiên ở ngôn ngữ đích",
                            "explanation_vi": "Phiên dịch chuyên nghiệp dịch theo tầng ý nghĩa và cấu trúc logic (meaning-based), không dịch cơ học theo từ.",
                            "mistake_type": "grammar",
                        },
                    ],
                },
                {
                    "slug": "zh-hsk3-b7-9-u2-l2-advanced-translation-and-current-affairs",
                    "title": "Kiểm tra Chặng 12 (Đỉnh cao HSK 7–9): Tổng kiểm tra BCT, Thời sự & Biên Phiên dịch",
                    "summary": "Bài kiểm tra chốt hạ đỉnh cao của toàn bộ Lộ trình Tiếng Trung (48 bài • 12 Chặng). Đạt >= 80% để hoàn tất 100% hành trình!",
                    "lesson_type": "unit_assessment",
                    "estimated_minutes": 30,
                    "is_gatekeeper": True,
                    "xp_reward": 250,
                    "skill_tags": ["zh_bct_business", "zh_translation_hsk30", "zh_academic_discourse"],
                    "exercise_title": "BÀI KIỂM TRA ĐỈNH CAO CHẶNG 12: HSK 7–9 & BCT (Pass >= 80%)",
                    "exercise_instr": "Chinh phục bài kiểm tra cuối cùng của Lộ trình Tiếng Trung LinguaAI!",
                },
            ],
        },
    ]


async def ensure_chinese_structured_roadmap(db: AsyncSession) -> int:
    """
    Idempotently organize the Chinese roadmap into 12 uniform Units (Chặng 1 -> Chặng 12),
    each strictly structured as 3 Lessons + 1 Milestone Checkpoint Test (48 lessons total, 12 checkpoints).
    Safely preserves existing lesson IDs and learner progress across both SQLite and PostgreSQL.
    """
    zh_path = (
        await db.execute(
            select(LearningPath).where(LearningPath.language_code == "zh")
        )
    ).scalars().first()
    if not zh_path:
        return 0

    # Fast startup check: if already synced to 48 lessons & 12 checkpoints with latest marker, return quickly
    total_zh_lessons = (
        await db.execute(
            select(func.count(Lesson.id))
            .join(Course, Lesson.course_id == Course.id)
            .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
            .where(ProficiencyLevel.learning_path_id == zh_path.id)
        )
    ).scalar_one()
    total_zh_gatekeepers = (
        await db.execute(
            select(func.count(Lesson.id))
            .join(Course, Lesson.course_id == Course.id)
            .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
            .where(
                ProficiencyLevel.learning_path_id == zh_path.id,
                Lesson.is_gatekeeper.is_(True),
            )
        )
    ).scalar_one()
    marker_exists = (
        await db.execute(
            select(Lesson.id).where(Lesson.slug == "zh-hsk3-b7-9-u1-checkpoint-11")
        )
    ).scalar_one_or_none()

    if total_zh_lessons == 48 and total_zh_gatekeepers == 12 and marker_exists is not None:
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

    # Update LearningPath metadata to include open-source curriculum references & cadence info
    meta = dict(zh_path.metadata_json or {})
    meta["roadmap_cadence"] = {
        "lessons_per_checkpoint": 3,
        "total_units": 12,
        "total_lessons": 48,
        "regular_lessons": 36,
        "checkpoints": 12,
        "sources": [
            "HSK Standard Course (1–4) Syllabus (joelypoley/hsk_standard_course_vocab)",
            "HSK 3.0 Official 9-Band Curriculum & Grammar Points (krmanik/HSK-3.0)",
            "Complete HSK 2.0 & 3.0 Vocabulary Dataset (drkameleon/complete-hsk-vocabulary)",
            "MakeMeAHanzi Stroke Order & Radicals Dataset + Chinese Grammar Wiki",
        ],
    }
    zh_path.metadata_json = meta

    # Step 1: Temporarily shift order_index of all existing Chinese lessons to avoid unique constraint collisions
    existing_zh_lessons = (
        await db.execute(
            select(Lesson)
            .join(Course, Lesson.course_id == Course.id)
            .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
            .where(ProficiencyLevel.learning_path_id == zh_path.id)
            .order_by(Lesson.id.asc())
        )
    ).scalars().all()
    for idx, l_obj in enumerate(existing_zh_lessons, start=1):
        l_obj.order_index = 5000 + idx
    await db.flush()

    # Step 2: Upsert all 12 Courses and all 48 Lessons with temporary safe order indices
    blueprint = _build_structured_units_blueprint()
    final_assignments: list[tuple[Lesson, int]] = []
    temp_cursor = 8000

    for unit in blueprint:
        lvl = levels.get(unit["level_code"])
        if not lvl:
            continue
        course = await _upsert_course(
            db=db,
            level_id=lvl.id,
            slug=unit["course_slug"],
            title=unit["course_title"],
            description=unit["course_desc"],
            order_index=unit["course_order"],
            estimated_minutes=unit["estimated_minutes"],
        )
        for pos, lesson_spec in enumerate(unit["lessons"], start=1):
            temp_cursor += 1
            lesson_obj = await _create_or_update_lesson_spec(
                db=db,
                course=course,
                level_id=lvl.id,
                spec=lesson_spec,
                temp_order_index=temp_cursor,
            )
            final_assignments.append((lesson_obj, pos))

    await db.flush()

    # Step 3: Assign final clean order_index (1, 2, 3, 4) in every course
    for lesson_obj, final_pos in final_assignments:
        lesson_obj.order_index = final_pos

    await db.commit()
    logger.info(
        "Structured Chinese Roadmap synced: 12 Units x (3 Lessons + 1 Checkpoint) = %d lessons.",
        len(final_assignments),
    )
    return len(final_assignments)
