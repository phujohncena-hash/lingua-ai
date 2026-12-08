from datetime import datetime, timezone
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.quiz_utils import shuffle_options
from app.models.exam import ExamAttempt, ExamModule, MockTest
from app.models.progress import LearningMistake, SkillAssessment
from app.models.user import UserProfile
from app.schemas.exams import (
    ExamAttemptHistoryItem,
    ExamCenterOverviewResponse,
    ExamQuestionFeedbackItem,
    ExamQuestionItem,
    ExamSectionItem,
    HSKStandardComparisonRow,
    MockTestSpec,
    SubmitMockTestRequest,
    SubmitMockTestResponse,
)
from app.services.exam_bank_data import CANONICAL_EXAMS

# ==============================================================================
# 1. OFFICIAL HSK 3.0 (3 STAGES - 9 BANDS) VS. HSK 2.0 (6 LEVELS) MAPPING TABLE
# ==============================================================================
HSK_CROSS_REFERENCE_TABLE: list[HSKStandardComparisonRow] = [
    HSKStandardComparisonRow(
        hsk3_stage="Sơ cấp (初等 • Elementary)",
        hsk3_band="HSK 3.0 Cấp 1 (Band 1)",
        hsk2_equivalent="HSK 2.0 Cấp 1–2",
        hskk_speaking="HSKK Sơ cấp (Chuẩn bị)",
        hsk3_syllables=269,
        hsk3_hanzi_chars=300,
        hsk3_vocab_words=500,
        hsk2_vocab_words="150 từ (HSK 1) – 300 từ (HSK 2)",
        key_differences_vi="HSK 3.0 Cấp 1 tăng lên 500 từ (gấp hơn 3 lần HSK 2.0 Cấp 1), yêu cầu nhận diện 300 chữ Hán và nắm vững biến điệu Thanh 3, 一, 不.",
    ),
    HSKStandardComparisonRow(
        hsk3_stage="Sơ cấp (初等 • Elementary)",
        hsk3_band="HSK 3.0 Cấp 2 (Band 2)",
        hsk2_equivalent="HSK 2.0 Cấp 2–3",
        hskk_speaking="HSKK Sơ cấp",
        hsk3_syllables=468,
        hsk3_hanzi_chars=600,
        hsk3_vocab_words=1272,
        hsk2_vocab_words="300 từ (HSK 2) – 600 từ (HSK 3)",
        key_differences_vi="Đưa các cấu trúc quan trọng như câu chữ 把 (bǎ), câu chữ 被 (bèi) và liên từ 虽然……但是…… vào ngay giai đoạn Sơ cấp.",
    ),
    HSKStandardComparisonRow(
        hsk3_stage="Sơ cấp (初等 • Elementary)",
        hsk3_band="HSK 3.0 Cấp 3 (Band 3)",
        hsk2_equivalent="HSK 2.0 Cấp 3–4",
        hskk_speaking="HSKK Sơ cấp (Đạt chuẩn bắt buộc)",
        hsk3_syllables=608,
        hsk3_hanzi_chars=900,
        hsk3_vocab_words=2245,
        hsk2_vocab_words="600 từ (HSK 3) – 1200 từ (HSK 4)",
        key_differences_vi="Yêu cầu viết tay 300 chữ Hán cơ bản đúng thứ tự nét (Stroke Order) và bắt đầu kiểm tra kỹ năng Dịch thuật sơ cấp.",
    ),
    HSKStandardComparisonRow(
        hsk3_stage="Trung cấp (中等 • Intermediate)",
        hsk3_band="HSK 3.0 Cấp 4–6 (Bands 4–6)",
        hsk2_equivalent="HSK 2.0 Cấp 4–5–6",
        hskk_speaking="HSKK Trung cấp",
        hsk3_syllables=908,
        hsk3_hanzi_chars=1800,
        hsk3_vocab_words=5456,
        hsk2_vocab_words="1200 từ (HSK 4) – 2500 (HSK 5) – 5000 (HSK 6)",
        key_differences_vi="Bổ sung từ vựng công nghệ/đời sống hiện đại (人工智能, 流利度, 移动支付) và kiểm tra đủ 5 kỹ năng: Nghe, Nói, Đọc, Viết, Dịch (Translation).",
    ),
    HSKStandardComparisonRow(
        hsk3_stage="Cao cấp (高等 • Advanced)",
        hsk3_band="HSK 3.0 Cấp 7–9 (Bands 7–9)",
        hsk2_equivalent="Vượt khung HSK 2.0 Cấp 6 (Chuyên sâu Học thuật & Biên phiên dịch)",
        hskk_speaking="HSKK Cao cấp",
        hsk3_syllables=1110,
        hsk3_hanzi_chars=3000,
        hsk3_vocab_words=11092,
        hsk2_vocab_words="5000 từ (Mức trần của HSK 2.0 Cấp 6)",
        key_differences_vi="Dành cho nghiên cứu sinh, chuyên gia và biên phiên dịch cao cấp; một đề thi chung phân loại ra Cấp 7, 8 hoặc 9 dựa trên tổng điểm 5 kỹ năng.",
    ),
]


async def ensure_exams_seeded(db: AsyncSession) -> None:
    """Idempotently seed and synchronize canonical ExamModule & MockTest rows."""
    existing_modules = {
        m.code: m
        for m in (
            await db.execute(select(ExamModule).options(selectinload(ExamModule.mock_tests)))
        )
        .scalars()
        .all()
    }
    changed = False
    for spec in CANONICAL_EXAMS:
        code = spec["code"]
        total_q = sum(len(s["questions"]) for s in spec["sections"])
        rubric_payload = {
            "score_scale_label": spec["score_scale_label"],
            "hsk_standard_badge": spec.get("hsk_standard_badge"),
            "reference_source": spec.get("reference_source"),
            "exam_category": spec.get("exam_category"),
        }

        if code not in existing_modules:
            mod = ExamModule(
                language_code=spec["language_code"],
                exam_system=spec["exam_system"],
                code=code,
                title=spec["title"],
                description=spec["subtitle_vi"],
                scoring_rubric_json=rubric_payload,
            )
            db.add(mod)
            await db.flush()
            mt = MockTest(
                exam_module_id=mod.id,
                title=spec["title"],
                duration_minutes=spec["duration_minutes"],
                total_questions=total_q,
                sections_json=spec["sections"],
            )
            db.add(mt)
            changed = True
        else:
            mod = existing_modules[code]
            if (
                mod.title != spec["title"]
                or mod.description != spec["subtitle_vi"]
                or mod.exam_system != spec["exam_system"]
                or (mod.scoring_rubric_json or {}) != rubric_payload
            ):
                mod.title = spec["title"]
                mod.description = spec["subtitle_vi"]
                mod.exam_system = spec["exam_system"]
                mod.scoring_rubric_json = rubric_payload
                changed = True

            if not mod.mock_tests:
                db.add(
                    MockTest(
                        exam_module_id=mod.id,
                        title=spec["title"],
                        duration_minutes=spec["duration_minutes"],
                        total_questions=total_q,
                        sections_json=spec["sections"],
                    )
                )
                changed = True
            else:
                mt = mod.mock_tests[0]
                if (
                    mt.total_questions != total_q
                    or mt.title != spec["title"]
                    or mt.duration_minutes != spec["duration_minutes"]
                    or mt.sections_json != spec["sections"]
                ):
                    mt.title = spec["title"]
                    mt.duration_minutes = spec["duration_minutes"]
                    mt.total_questions = total_q
                    mt.sections_json = spec["sections"]
                    changed = True

    if changed:
        await db.commit()


async def get_exam_center_overview(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str,
) -> ExamCenterOverviewResponse:
    await ensure_exams_seeded(db)

    canonical_order = {e["code"]: idx for idx, e in enumerate(CANONICAL_EXAMS)}
    canonical_codes = set(canonical_order.keys())
    stmt = (
        select(MockTest)
        .options(selectinload(MockTest.exam_module))
        .join(MockTest.exam_module)
        .where(
            ExamModule.language_code == language_code,
            ExamModule.code.in_(canonical_codes),
        )
    )
    mock_rows = list((await db.execute(stmt)).scalars().all())
    mock_rows.sort(key=lambda mt: canonical_order.get(mt.exam_module.code, 999))

    mock_specs: list[MockTestSpec] = []
    for mt in mock_rows:
        mod = mt.exam_module
        rubric = mod.scoring_rubric_json or {}
        sections = [
            ExamSectionItem(
                **{
                    **s,
                    "questions": [
                        {
                            **q,
                            "options": shuffle_options(q.get("options", [])),
                        }
                        for q in s.get("questions", [])
                    ],
                }
            )
            for s in (mt.sections_json or [])
        ]
        mock_specs.append(
            MockTestSpec(
                mock_test_id=mt.id,
                exam_code=mod.code,
                exam_system=mod.exam_system,
                language_code=mod.language_code,  # type: ignore[arg-type]
                title=mt.title,
                subtitle_vi=mod.description,
                duration_minutes=mt.duration_minutes,
                total_questions=mt.total_questions,
                score_scale_label=str(
                    rubric.get("score_scale_label", "Standard Scale")
                ),
                hsk_standard_badge=rubric.get("hsk_standard_badge"),
                reference_source=rubric.get("reference_source"),
                exam_category=rubric.get("exam_category"),
                sections=sections,
            )
        )

    att_stmt = (
        select(ExamAttempt, MockTest, ExamModule)
        .join(MockTest, ExamAttempt.mock_test_id == MockTest.id)
        .join(ExamModule, MockTest.exam_module_id == ExamModule.id)
        .where(
            ExamAttempt.user_id == user_id,
            ExamModule.language_code == language_code,
        )
        .order_by(ExamAttempt.created_at.desc())
        .limit(8)
    )
    att_rows = (await db.execute(att_stmt)).all()
    history = [
        ExamAttemptHistoryItem(
            attempt_id=att.id,
            mock_test_id=mt.id,
            test_title=mt.title,
            exam_system=mod.exam_system,
            raw_score_percent=round(att.raw_score, 1),
            converted_score_display=att.converted_score_display,
            duration_seconds=att.duration_seconds,
            created_at=att.created_at,
        )
        for att, mt, mod in att_rows
    ]

    if language_code == "en":
        systems_summary = [
            {
                "system": "ETS TOEIC 2024–2025 (Parts 1–7 & Grammar Intensive)",
                "scale": "10 – 990 (LR) & 0 – 200 (SW)",
                "highlights_vi": "Đầy đủ Part 1–4 Listening, Part 5–6 Ngữ pháp & Chèn câu, Part 7 Đọc đoạn đơn/kép chuẩn ETS & Hacker TOEIC.",
            },
            {
                "system": "Cambridge IELTS 18–19 & Raymond Murphy Grammar in Use",
                "scale": "Band 1.0 – 9.0 (Overall & Grammar Range)",
                "highlights_vi": "Đầy đủ Listening Sec 1–4, Reading TFNG / YNNG / Matching Headings / Summary & Chuyên đề ngữ pháp Band 7.5–8.5.",
            },
            {
                "system": "Oxford Practical English Usage & BBC Learning English",
                "scale": "CEFR A2 – C1 Spoken Reflex",
                "highlights_vi": "Phrasal Verbs, từ dễ nhầm, phát âm đuôi -ed, trọng âm từ và giao tiếp lịch sự tự nhiên.",
            },
        ]
    else:
        systems_summary = [
            {
                "system": "HSK 3.0 Chuẩn Mới (GF0025-2021 • 9 Cấp độ)",
                "scale": "300 / 300 (5 Kỹ năng: Nghe, Nói, Đọc, Viết chữ Hán, Dịch thuật)",
                "highlights_vi": "Sơ cấp (Cấp 1–3), Trung cấp (Cấp 4–6), Cao cấp (Cấp 7–9); tích hợp Dịch thuật và quy chuẩn bút thuận Chữ Hán.",
            },
            {
                "system": "HSK 2.0 & HSK 4 / 5–6 (Hanban/CTI & HSK Standard Course)",
                "scale": "300 / 300 điểm (Đạt >= 180 điểm)",
                "highlights_vi": "Bao trọn dạng Đúng/Sai, Sắp xếp đoạn văn ABC, Sắp xếp câu 连词成句, Thành ngữ 成语 và Tìm câu sai ngữ pháp HSK 6 (病句).",
            },
            {
                "system": "HSKK Chuẩn Bị Thi Nói (Sơ – Trung – Cao cấp)",
                "scale": "100 / 100 điểm (Đạt >= 60 điểm)",
                "highlights_vi": "Chuyên sâu Biến điệu Thanh 3 / 一 / 不, sửa lỗi khẩu ngữ hay mắc của người Việt và bố cục bài nói 2 phút.",
            },
        ]

    return ExamCenterOverviewResponse(
        language_code=language_code,  # type: ignore[arg-type]
        exam_systems_summary=systems_summary,
        hsk_cross_reference_table=HSK_CROSS_REFERENCE_TABLE,
        mock_tests=mock_specs,
        recent_attempts=history,
    )


def _convert_exam_score(exam_code: str, raw_pct: float) -> str:
    if "TOEIC" in exam_code:
        total_990 = max(10, min(990, int(round((raw_pct / 100.0) * 990 / 5.0) * 5)))
        l_part = min(495, int(round(total_990 * 0.51 / 5.0) * 5))
        r_part = max(5, total_990 - l_part)
        return f"TOEIC {total_990}/990 (Listening {l_part} + Reading {r_part})"
    if "IELTS" in exam_code:
        if raw_pct >= 95:
            band = "8.5"
        elif raw_pct >= 85:
            band = "8.0"
        elif raw_pct >= 72:
            band = "7.0"
        elif raw_pct >= 55:
            band = "6.5"
        elif raw_pct >= 40:
            band = "6.0"
        else:
            band = "5.5"
        return f"IELTS Overall Band {band} / 9.0"
    if "OXFORD" in exam_code or "CEFR" in exam_code:
        if raw_pct >= 88:
            cefr = "CEFR C1 (Advanced)"
        elif raw_pct >= 72:
            cefr = "CEFR B2 (Upper-Intermediate)"
        elif raw_pct >= 50:
            cefr = "CEFR B1 (Intermediate)"
        else:
            cefr = "CEFR A2 (Pre-Intermediate)"
        return f"{cefr} — {raw_pct}%"
    if "HSKK" in exam_code:
        pts_100 = int(round(raw_pct))
        status_lbl = "ĐẠT CHUẨN HSKK" if pts_100 >= 60 else "CẦN ÔN THÊM (< 60)"
        return f"HSKK: {pts_100}/100 điểm ({status_lbl})"
    if exam_code.startswith("HSK1_") or exam_code.startswith("HSK2_"):
        lvl_label = "HSK 1" if exam_code.startswith("HSK1_") else "HSK 2"
        pts_200 = int(round((raw_pct / 100.0) * 200))
        status_lbl = f"ĐẠT CHUẨN {lvl_label}" if pts_200 >= 120 else "CHƯA ĐẠT (< 120)"
        return f"{lvl_label}: {pts_200}/200 điểm ({status_lbl})"
    if "HSK30_BAND7_9" in exam_code or "BCT" in exam_code:
        pts = int(round((raw_pct / 100.0) * 300))
        if pts >= 255:
            band_lbl = "ĐẠT CHUẨN HSK 3.0 CẤP 9 / BCT B+"
        elif pts >= 220:
            band_lbl = "ĐẠT CHUẨN HSK 3.0 CẤP 8 / BCT B"
        elif pts >= 180:
            band_lbl = "ĐẠT CHUẨN HSK 3.0 CẤP 7 / BCT A"
        else:
            band_lbl = "CHƯA ĐẠT (< 180)"
        return f"HSK 3.0 Band 7–9 & BCT: {pts}/300 điểm ({band_lbl})"
    if exam_code.startswith("HSK30_GRAD_BAND"):
        band_num = exam_code.replace("HSK30_GRAD_BAND", "").split("_")[0]
        pts = int(round((raw_pct / 100.0) * 300))
        status_lbl = (
            f"ĐẠT TỐT NGHIỆP HSK 3.0 CẤP {band_num}"
            if pts >= 180
            else "CHƯA ĐẠT (< 180 • Ôn lại phần sai)"
        )
        return f"HSK 3.0 Cấp {band_num}: {pts}/300 điểm ({status_lbl})"
    if "HSK30" in exam_code:
        pts = int(round((raw_pct / 100.0) * 300))
        status_lbl = "ĐẠT CHUẨN HSK 3.0" if pts >= 180 else "CHƯA ĐẠT (< 180)"
        return f"HSK 3.0: {pts}/300 điểm ({status_lbl})"
    if exam_code.startswith("HSK3_"):
        pts = int(round((raw_pct / 100.0) * 300))
        status_lbl = "ĐẠT CHUẨN HSK 3" if pts >= 180 else "CHƯA ĐẠT (< 180)"
        return f"HSK 3: {pts}/300 điểm ({status_lbl})"
    if "HSK5_6" in exam_code:
        pts = int(round((raw_pct / 100.0) * 300))
        status_lbl = "ĐẠT CHUẨN HSK 5–6" if pts >= 180 else "CHƯA ĐẠT (< 180)"
        return f"HSK 5–6: {pts}/300 điểm ({status_lbl})"
    if exam_code.startswith("HSK5_"):
        pts = int(round((raw_pct / 100.0) * 300))
        status_lbl = "ĐẠT CHUẨN HSK 5" if pts >= 180 else "CHƯA ĐẠT (< 180)"
        return f"HSK 5: {pts}/300 điểm ({status_lbl})"
    if "HSK4" in exam_code:
        pts = int(round((raw_pct / 100.0) * 300))
        status_lbl = "ĐẠT CHUẨN HSK 4" if pts >= 180 else "CHƯA ĐẠT (< 180)"
        return f"HSK 4: {pts}/300 điểm ({status_lbl})"
    pts = int(round((raw_pct / 100.0) * 300))
    status_lbl = "ĐẠT CHUẨN HSK 2.0" if pts >= 180 else "CHƯA ĐẠT (< 180)"
    return f"HSK 2.0: {pts}/300 điểm ({status_lbl})"


async def submit_mock_test_attempt(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: SubmitMockTestRequest,
) -> SubmitMockTestResponse:
    await ensure_exams_seeded(db)

    mt = (
        await db.execute(
            select(MockTest)
            .options(selectinload(MockTest.exam_module))
            .where(MockTest.id == payload.mock_test_id)
        )
    ).scalar_one_or_none()

    if not mt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy đề thi thử (Mock Test).",
        )

    mod = mt.exam_module
    feedbacks: list[ExamQuestionFeedbackItem] = []
    section_breakdown: dict[str, str] = {}
    weak_tags: list[str] = []
    total_q = 0
    total_correct = 0

    for sec in mt.sections_json or []:
        sec_title = sec["title"]
        sec_q_list = sec.get("questions", [])
        sec_correct = 0
        for q_raw in sec_q_list:
            q = ExamQuestionItem(**q_raw)
            total_q += 1
            ans = payload.answers.get(q.question_id, "").strip()
            is_ok = ans == q.correct_answer.strip()
            if is_ok:
                total_correct += 1
                sec_correct += 1
            else:
                weak_tags.append(q.skill_tag)
                existing = (
                    await db.execute(
                        select(LearningMistake).where(
                            LearningMistake.user_id == user_id,
                            LearningMistake.language_code == mod.language_code,
                            LearningMistake.category_tag == q.skill_tag,
                        )
                    )
                ).scalars().first()
                if existing:
                    existing.frequency += 1
                    existing.incorrect_input = ans or "(Bỏ trống trong bài thi thử)"
                    existing.correct_suggestion = q.correct_answer
                    existing.explanation_vi = q.explanation_vi
                    existing.priority = "high"
                    existing.last_occurred_at = datetime.now(timezone.utc)
                else:
                    db.add(
                        LearningMistake(
                            user_id=user_id,
                            language_code=mod.language_code,
                            mistake_type="grammar",
                            category_tag=q.skill_tag,
                            incorrect_input=ans or "(Bỏ trống trong bài thi thử)",
                            correct_suggestion=q.correct_answer,
                            explanation_vi=q.explanation_vi,
                            context_source=mod.code,
                            frequency=1,
                            mastery_score=0.2,
                            priority="high",
                        )
                    )

            feedbacks.append(
                ExamQuestionFeedbackItem(
                    question_id=q.question_id,
                    part_or_section=q.part_or_section,
                    question_type=q.question_type,
                    prompt=q.prompt,
                    user_answer=ans or "(Chưa chọn)",
                    correct_answer=q.correct_answer,
                    is_correct=is_ok,
                    skill_tag=q.skill_tag,
                    explanation_vi=q.explanation_vi,
                    source_reference=q.source_reference,
                    grammar_formula_vi=q.grammar_formula_vi,
                    distractor_analysis_vi=q.distractor_analysis_vi,
                    exam_tip_vi=q.exam_tip_vi,
                )
            )

        sec_pct = round((sec_correct / max(1, len(sec_q_list))) * 100.0, 1)
        section_breakdown[sec_title] = f"{sec_correct}/{len(sec_q_list)} câu đúng ({sec_pct}%)"

    raw_pct = round((total_correct / max(1, total_q)) * 100.0, 1)
    converted_display = _convert_exam_score(mod.code, raw_pct)
    unique_weak = list(dict.fromkeys(weak_tags))

    diag_vi = (
        f"Bạn hoàn thành đề thi '{mt.title}' với mức điểm quy đổi: {converted_display} ({total_correct}/{total_q} câu đúng). "
        + (
            f"Các chuyên đề cần ôn thêm ({', '.join(unique_weak)}) đã được lưu vào Sổ cái lỗi sai để AI tạo bài luyện bù."
            if unique_weak
            else "Tuyệt vời! Bạn đạt điểm tuyệt đối ở tất cả các câu hỏi của đề thi."
        )
    )

    attempt = ExamAttempt(
        user_id=user_id,
        mock_test_id=mt.id,
        raw_score=raw_pct,
        converted_score_display=converted_display,
        duration_seconds=payload.duration_seconds,
        rubric_feedback_json={
            "section_breakdown": section_breakdown,
            "weak_skill_tags": unique_weak,
            "ai_diagnostic_summary_vi": diag_vi,
        },
    )
    db.add(attempt)

    xp = 100 if raw_pct >= 85 else (80 if raw_pct >= 70 else 45)
    profile = (
        await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    ).scalar_one_or_none()
    if profile:
        profile.total_xp += xp

    skill = (
        await db.execute(
            select(SkillAssessment).where(
                SkillAssessment.user_id == user_id,
                SkillAssessment.language_code == mod.language_code,
            )
        )
    ).scalar_one_or_none()
    if skill and raw_pct >= 70:
        skill.listening_score = min(100.0, round(skill.listening_score + 1.8, 1))
        skill.reading_score = min(100.0, round(skill.reading_score + 2.0, 1))
        skill.grammar_score = min(100.0, round(skill.grammar_score + 1.8, 1))

    await db.commit()
    await db.refresh(attempt)

    return SubmitMockTestResponse(
        attempt_id=attempt.id,
        mock_test_id=mt.id,
        test_title=mt.title,
        exam_system=mod.exam_system,
        raw_score_percent=raw_pct,
        converted_score_display=converted_display,
        section_breakdown=section_breakdown,
        ai_diagnostic_summary_vi=diag_vi,
        weak_skill_tags=unique_weak,
        xp_awarded=xp,
        question_feedbacks=feedbacks,
    )
