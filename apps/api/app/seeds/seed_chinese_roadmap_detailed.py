"""
Idempotent Detailed HSK Standard Course Roadmap Seeder (12 Units / 108 Lessons).
Expands each of the 12 Chinese Units from 4 steps (3 lessons + 1 checkpoint = 48 total)
into a rich, textbook-aligned HSK Standard Course progression (+60 new comprehensive lessons,
+300 exercises -> 96 specialized lessons + 12 Unit Gatekeeper Checkpoints = 108 total).

100% SAFE FOR LIVE NEON POSTGRESQL UPGRADES:
- Preserves ALL existing 48 Lesson UUIDs, slugs, exercises, and user LearningProgress/ExerciseAttempt rows.
- Uses a two-phase order_index shift (+7000 -> flush -> 1..N) to avoid PostgreSQL unique constraint collisions
  on (course_id, order_index).
- Keeps each Course's existing anchor lessons at positions 1..3, appends the detailed textbook lessons at 4..(N-1),
  and always places the Unit Gatekeeper Checkpoint at the final position N.
- Idempotent fast-path check ensures zero overhead on subsequent startups.
"""

import logging
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.curriculum import (
    Course,
    Exercise,
    ExerciseQuestion,
    LearningPath,
    Lesson,
    LessonContent,
    ProficiencyLevel,
)
from app.seeds.data.zh_detailed_lessons_part1 import ZH_DETAILED_LESSONS_PART1
from app.seeds.data.zh_detailed_lessons_part2 import PART2_LESSONS_BY_COURSE
from app.seeds.data.zh_detailed_lessons_part3 import PART3_LESSONS_BY_COURSE

logger = logging.getLogger(__name__)

DETAILED_MARKER_SLUG = "zh-hsk7-9-bct-l6-pro-translation"
EXPECTED_TOTAL_ZH_LESSONS = 108
EXPECTED_TOTAL_ZH_CHECKPOINTS = 12


def get_all_detailed_zh_lessons_by_course() -> dict[str, list[dict[str, Any]]]:
    merged: dict[str, list[dict[str, Any]]] = {}
    for part in (ZH_DETAILED_LESSONS_PART1, PART2_LESSONS_BY_COURSE, PART3_LESSONS_BY_COURSE):
        for course_slug, specs in part.items():
            merged.setdefault(course_slug, []).extend(specs)
    return merged


async def ensure_chinese_detailed_roadmap(db: AsyncSession) -> int:
    """
    Idempotently expand the 12-Unit Chinese Roadmap from 48 to 108 lessons
    (96 textbook lessons + 12 Unit Gatekeeper Checkpoints).
    Returns the number of newly inserted Lesson rows.
    """
    zh_path = (
        await db.execute(select(LearningPath).where(LearningPath.language_code == "zh"))
    ).scalars().first()
    if not zh_path:
        return 0

    total_zh_lessons = (
        await db.execute(
            select(func.count(Lesson.id))
            .join(Course, Lesson.course_id == Course.id)
            .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
            .where(ProficiencyLevel.learning_path_id == zh_path.id)
        )
    ).scalar_one()

    marker_exists = (
        await db.execute(select(Lesson.id).where(Lesson.slug == DETAILED_MARKER_SLUG))
    ).scalar_one_or_none()

    if total_zh_lessons >= EXPECTED_TOTAL_ZH_LESSONS and marker_exists is not None:
        return 0

    detailed_by_course = get_all_detailed_zh_lessons_by_course()
    courses = (
        await db.execute(
            select(Course)
            .options(selectinload(Course.lessons))
            .where(Course.slug.in_(list(detailed_by_course.keys())))
        )
    ).scalars().all()
    course_by_slug = {c.slug: c for c in courses}

    inserted_lessons = 0
    reordered_courses = 0

    for course_slug, detailed_specs in detailed_by_course.items():
        course = course_by_slug.get(course_slug)
        if not course:
            logger.warning("Detailed ZH roadmap: course slug %r not found, skipping.", course_slug)
            continue

        existing_lessons = list(course.lessons)
        existing_by_slug = {l.slug: l for l in existing_lessons}
        detailed_slug_set = {spec["slug"] for spec in detailed_specs}

        anchor_regular = sorted(
            [l for l in existing_lessons if not l.is_gatekeeper and l.slug not in detailed_slug_set],
            key=lambda x: x.order_index,
        )
        gatekeepers = sorted(
            [l for l in existing_lessons if l.is_gatekeeper],
            key=lambda x: x.order_index,
        )

        missing_specs = [s for s in detailed_specs if s["slug"] not in existing_by_slug]

        # Check whether lesson ordering already places anchor_regular -> detailed -> gatekeepers cleanly
        expected_slug_order = (
            [l.slug for l in anchor_regular]
            + [s["slug"] for s in detailed_specs]
            + [g.slug for g in gatekeepers]
        )
        current_slug_order = [l.slug for l in sorted(existing_lessons, key=lambda x: x.order_index)]
        current_orders = [l.order_index for l in sorted(existing_lessons, key=lambda x: x.order_index)]
        desired_orders = list(range(1, len(expected_slug_order) + 1))

        if not missing_specs and current_slug_order == expected_slug_order and current_orders == desired_orders:
            continue

        # Phase 1: Temporarily park all existing lessons in this course at safe high order_index
        # to eliminate any PostgreSQL (course_id, order_index) unique constraint collision.
        for temp_idx, lesson in enumerate(existing_lessons, start=7000):
            lesson.order_index = temp_idx
        await db.flush()

        # Phase 2: Assign final order 1..N (existing anchor lessons -> new detailed lessons -> gatekeeper checkpoints)
        final_lessons: list[Lesson] = []
        cursor = 1

        for anchor in anchor_regular:
            anchor.order_index = cursor
            final_lessons.append(anchor)
            cursor += 1

        for spec in detailed_specs:
            existing_detail = existing_by_slug.get(spec["slug"])
            if existing_detail is not None:
                existing_detail.order_index = cursor
                final_lessons.append(existing_detail)
                cursor += 1
                continue

            new_lesson = Lesson(
                course_id=course.id,
                slug=spec["slug"],
                title=spec["title"],
                summary=spec["summary"],
                lesson_type=spec["lesson_type"],
                order_index=cursor,
                estimated_minutes=spec["estimated_minutes"],
                passing_threshold=80,
                is_gatekeeper=bool(spec.get("is_gatekeeper", False)),
                xp_reward=spec["xp_reward"],
                skill_tags=spec["skill_tags"],
            )
            db.add(new_lesson)
            await db.flush()

            for c_idx, content_spec in enumerate(spec["contents"], start=1):
                db.add(
                    LessonContent(
                        lesson_id=new_lesson.id,
                        order_index=c_idx,
                        title=content_spec["title"],
                        content_type=content_spec["content_type"],
                        body_json=content_spec["body_json"],
                    )
                )

            exercise = Exercise(
                lesson_id=new_lesson.id,
                title=spec["exercise_title"],
                instructions_vi=spec["exercise_instr"],
                exercise_type="practice",
                skill_focus=spec["skill_focus"],
                passing_score=80.0,
            )
            db.add(exercise)
            await db.flush()

            questions = spec["questions"]
            per_q_points = round(100.0 / max(1, len(questions)), 1)
            for q_idx, q_spec in enumerate(questions, start=1):
                db.add(
                    ExerciseQuestion(
                        exercise_id=exercise.id,
                        order_index=q_idx,
                        question_type=q_spec["question_type"],
                        skill_tag=q_spec["skill_tag"],
                        points=per_q_points,
                        prompt_json=q_spec["prompt_json"],
                        answer_schema_json=q_spec["answer_schema_json"],
                    )
                )

            final_lessons.append(new_lesson)
            inserted_lessons += 1
            cursor += 1

        for gk in gatekeepers:
            gk.order_index = cursor
            # Refresh outdated hardcoded counts inside checkpoint summaries if present
            if "48 bài • 12 Chặng" in (gk.summary or ""):
                gk.summary = gk.summary.replace("48 bài • 12 Chặng", "108 bài • 12 Chặng")
            if "sau 3 bài nhập môn (Bài 1–3)" in (gk.summary or ""):
                gk.summary = gk.summary.replace(
                    "sau 3 bài nhập môn (Bài 1–3)", "sau toàn bộ 6 bài nhập môn Chặng 1"
                )
            final_lessons.append(gk)
            cursor += 1

        course.estimated_minutes = sum(l.estimated_minutes for l in final_lessons)
        reordered_courses += 1
        await db.flush()

    # Refresh LearningPath cadence metadata to reflect the 108-lesson detailed textbook roadmap
    meta = dict(zh_path.metadata_json or {})
    cadence = dict(meta.get("roadmap_cadence") or {})
    cadence.update(
        {
            "total_units": 12,
            "total_lessons": EXPECTED_TOTAL_ZH_LESSONS,
            "regular_lessons": EXPECTED_TOTAL_ZH_LESSONS - EXPECTED_TOTAL_ZH_CHECKPOINTS,
            "checkpoints": EXPECTED_TOTAL_ZH_CHECKPOINTS,
            "detailed_hsk_edition": True,
            "cadence_description_vi": (
                "12 Chặng chi tiết chuẩn Giáo trình Chuẩn HSK (96 bài chuyên đề + 12 Bài Kiểm Tra Chặng = 108 bài)"
            ),
        }
    )
    meta["roadmap_cadence"] = cadence
    zh_path.metadata_json = meta

    await db.commit()
    logger.info(
        "Detailed ZH roadmap synced: inserted %d new textbook lessons across %d units (total = %d).",
        inserted_lessons,
        reordered_courses,
        EXPECTED_TOTAL_ZH_LESSONS,
    )
    return inserted_lessons
