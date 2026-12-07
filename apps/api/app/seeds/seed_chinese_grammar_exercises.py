"""
Idempotent Grammar-Structure Exercise Expansion Seeder for all 48 Chinese Roadmap Lessons.
Safely appends +4 grammar-structure exercises (fill_blank, sentence_reorder, error_fix, grammar_usage)
to every Chinese roadmap lesson's primary Exercise, preserving all existing ExerciseQuestion IDs
and ExerciseAttempt records (100% safe for Neon PostgreSQL live upgrades).
"""

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.curriculum import Exercise, ExerciseQuestion, Lesson
from app.seeds.data.zh_roadmap_grammar_ex_part1 import ZH_ROADMAP_GRAMMAR_EX_PART1
from app.seeds.data.zh_roadmap_grammar_ex_part2 import ZH_ROADMAP_GRAMMAR_EX_PART2

logger = logging.getLogger(__name__)


def get_all_zh_grammar_exercise_expansions() -> dict[str, list[dict[str, Any]]]:
    merged: dict[str, list[dict[str, Any]]] = {}
    merged.update(ZH_ROADMAP_GRAMMAR_EX_PART1)
    merged.update(ZH_ROADMAP_GRAMMAR_EX_PART2)
    return merged


async def ensure_chinese_grammar_exercises_expanded(db: AsyncSession) -> int:
    """
    Idempotently append expanded grammar-structure questions to all 48 Chinese roadmap lessons.
    Returns the number of newly inserted ExerciseQuestion rows.
    """
    expansions = get_all_zh_grammar_exercise_expansions()
    slugs = list(expansions.keys())

    lessons = (
        await db.execute(
            select(Lesson)
            .options(selectinload(Lesson.exercises).selectinload(Exercise.questions))
            .where(Lesson.slug.in_(slugs))
        )
    ).scalars().all()

    lesson_by_slug = {l.slug: l for l in lessons}
    inserted_total = 0
    touched_lessons = 0

    for slug, extra_qs in expansions.items():
        lesson = lesson_by_slug.get(slug)
        if not lesson:
            logger.warning("Grammar exercise expansion: lesson slug %r not found", slug)
            continue

        exercise = sorted(lesson.exercises, key=lambda e: str(e.id))[0] if lesson.exercises else None
        if not exercise:
            exercise = Exercise(
                lesson_id=lesson.id,
                title=f"Luyện tập ngữ pháp: {lesson.title}",
                instructions_vi="Đạt từ 80% trở lên để hoàn thành và mở khóa bước tiếp theo trên lộ trình.",
                exercise_type="unit_gatekeeper" if lesson.is_gatekeeper else "practice",
                skill_focus="grammar",
                passing_score=80.0,
            )
            db.add(exercise)
            await db.flush()
            existing_questions: list[ExerciseQuestion] = []
        else:
            existing_questions = list(exercise.questions)

        existing_keys = {
            q.prompt_json.get("expansion_key")
            for q in existing_questions
            if isinstance(q.prompt_json, dict) and q.prompt_json.get("expansion_key")
        }
        max_order = max((q.order_index for q in existing_questions), default=0)

        newly_added: list[ExerciseQuestion] = []
        for q_spec in extra_qs:
            exp_key = q_spec["prompt_json"]["expansion_key"]
            if exp_key in existing_keys:
                continue
            max_order += 1
            new_q = ExerciseQuestion(
                exercise_id=exercise.id,
                order_index=max_order,
                question_type=q_spec["question_type"],
                skill_tag=q_spec["skill_tag"],
                points=10.0,
                prompt_json=q_spec["prompt_json"],
                answer_schema_json=q_spec["answer_schema_json"],
            )
            db.add(new_q)
            newly_added.append(new_q)
            inserted_total += 1

        if newly_added:
            touched_lessons += 1
            all_qs = [*existing_questions, *newly_added]
            total_q = len(all_qs)
            base_pts = round(100.0 / total_q, 2)
            running = 0.0
            for idx, q_obj in enumerate(all_qs):
                if idx == total_q - 1:
                    q_obj.points = round(100.0 - running, 2)
                else:
                    q_obj.points = base_pts
                    running += base_pts

            if lesson.is_gatekeeper:
                exercise.instructions_vi = (
                    f"Bài Kiểm Tra Chặng ({total_q} câu tổng hợp cấu trúc ngữ pháp, điền công thức, xếp câu 连词成句 & sửa lỗi) "
                    "— đạt >= 80% để nhận huy hiệu và mở khóa Chặng tiếp theo!"
                )
            else:
                exercise.instructions_vi = (
                    f"Hoàn thành {total_q} câu luyện tập (gồm Điền công thức ngữ pháp, Xếp câu 连词成句, Sửa lỗi sai & Nghe) "
                    "— đạt >= 80% để mở khóa bước tiếp theo trên lộ trình."
                )

    if inserted_total > 0:
        await db.commit()
        logger.info(
            "Expanded Chinese roadmap grammar exercises: +%d new questions across %d lessons.",
            inserted_total,
            touched_lessons,
        )
    return inserted_total
