from datetime import date, datetime, timezone
import re
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.curriculum import (
    Course,
    Exercise,
    LearningPath,
    Lesson,
    ProficiencyLevel,
)
from app.models.progress import LearningProgress
from app.models.user import Language, User, UserProfile
from app.models.vocabulary import UserVocabulary, Vocabulary
from app.schemas.curriculum import (
    ExercisePublicSchema,
    ExerciseQuestionPublicSchema,
    GrammarExampleItem,
    GrammarListeningExample,
    LessonContentResponse,
    LessonDetailResponse,
    NextCheckpointInfo,
    RoadmapCourseNode,
    RoadmapLessonNode,
    RoadmapLevelNode,
    RoadmapResponse,
    TodayGrammarDrill,
    TodayGrammarFocusSchema,
    TodayGrammarPoint,
    TodayMissionItem,
    TodayStudyPlanSchema,
    UnitStepNode,
)
from app.services.zh_grammar_focus_bank import get_grammar_focus_for_unit


def _is_today_utc(dt: datetime | None) -> bool:
    if dt is None:
        return False
    today_utc = datetime.now(timezone.utc).date()
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).date() == today_utc
    return dt.date() == today_utc


def _short_lesson_label(lesson: Lesson, unit_number: int) -> str:
    if lesson.is_gatekeeper:
        return f"Kiểm tra Chặng {unit_number}"
    m = re.match(r"^(Bài\s+\d+|Lesson\s+[\d.]+)", lesson.title.strip())
    if m:
        return m.group(1)
    return f"Bài {lesson.order_index}"


def _resolve_practice_level_code(language_code: str, level_code: str, course_order: int = 1) -> str:
    if language_code != "zh":
        return level_code
    if level_code == "PINYIN":
        return "HSK2-1"
    if level_code == "HSK3-L1":
        return "HSK2-2" if course_order >= 3 else "HSK2-1"
    if level_code == "HSK3-L2":
        return "HSK2-3"
    if level_code == "HSK3-L3":
        return "HSK2-4"
    if level_code == "HSK3-L4-L6":
        return "HSK2-6" if course_order >= 2 else "HSK2-5"
    if level_code == "HSK3-L7-L9":
        return "HSK3-L7"
    return "HSK2-1"


async def ensure_user_progress_initialized(
    db: AsyncSession, user_id: uuid.UUID, language_code: str
) -> dict[uuid.UUID, LearningProgress]:
    """Ensure every lesson in the language path has a LearningProgress record for the user."""
    existing_rows = (
        await db.execute(
            select(LearningProgress).where(
                LearningProgress.user_id == user_id,
                LearningProgress.language_code == language_code,
            )
        )
    ).scalars().all()
    progress_map: dict[uuid.UUID, LearningProgress] = {p.lesson_id: p for p in existing_rows}

    stmt = (
        select(Lesson, Course, ProficiencyLevel, LearningPath)
        .join(Course, Lesson.course_id == Course.id)
        .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
        .join(LearningPath, ProficiencyLevel.learning_path_id == LearningPath.id)
        .where(LearningPath.language_code == language_code)
        .order_by(
            ProficiencyLevel.order_index.asc(),
            Course.order_index.asc(),
            Lesson.order_index.asc(),
        )
    )
    ordered_lessons = (await db.execute(stmt)).all()
    changed = False
    has_any_unlocked = any(
        p.status in ("unlocked", "in_progress", "completed", "needs_remediation")
        for p in progress_map.values()
    )

    # Map which courses already have a later lesson unlocked (for seamless upgrade of existing users)
    max_unlocked_order_by_course: dict[uuid.UUID, int] = {}
    for lesson, course, _level, _path in ordered_lessons:
        ep = progress_map.get(lesson.id)
        if ep is not None and ep.status != "locked":
            prev_max = max_unlocked_order_by_course.get(course.id, 0)
            if lesson.order_index > prev_max:
                max_unlocked_order_by_course[course.id] = lesson.order_index

    for idx, (lesson, course, level, _path) in enumerate(ordered_lessons):
        if lesson.id not in progress_map:
            course_already_open_past_this = (
                max_unlocked_order_by_course.get(course.id, 0) > lesson.order_index
            )
            initial_status = (
                "unlocked"
                if ((idx == 0 and not has_any_unlocked) or course_already_open_past_this)
                else "locked"
            )
            prog = LearningProgress(
                user_id=user_id,
                language_code=language_code,
                level_id=level.id,
                course_id=course.id,
                lesson_id=lesson.id,
                status=initial_status,
                best_score=0.0,
                attempts_count=0,
                unlocked_at=datetime.now(timezone.utc) if initial_status == "unlocked" else None,
            )
            db.add(prog)
            progress_map[lesson.id] = prog
            changed = True
        else:
            # Keep denormalized course_id/level_id aligned if curriculum was reorganized
            existing_prog = progress_map[lesson.id]
            if existing_prog.course_id != course.id or existing_prog.level_id != level.id:
                existing_prog.course_id = course.id
                existing_prog.level_id = level.id
                changed = True
            # Repair gap if an existing user has a later lesson unlocked in the same course while an earlier newly-added lesson is still locked
            if (
                existing_prog.status == "locked"
                and max_unlocked_order_by_course.get(course.id, 0) > lesson.order_index
            ):
                existing_prog.status = "unlocked"
                existing_prog.unlocked_at = datetime.now(timezone.utc)
                changed = True

    # Safety guard: if there are uncompleted lessons, guarantee at least the earliest uncompleted lesson is unlocked
    uncompleted_rows = [
        (lesson, progress_map.get(lesson.id))
        for lesson, _c, _l, _p in ordered_lessons
        if progress_map.get(lesson.id) is not None
        and progress_map[lesson.id].status != "completed"
    ]
    if uncompleted_rows:
        has_actionable = any(
            p is not None and p.status in ("unlocked", "in_progress", "needs_remediation")
            for _l, p in uncompleted_rows
        )
        if not has_actionable:
            first_prog = uncompleted_rows[0][1]
            if first_prog is not None:
                first_prog.status = "unlocked"
                first_prog.unlocked_at = datetime.now(timezone.utc)
                changed = True

    if changed:
        await db.commit()

    return progress_map


async def unlock_roadmap_level(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str,
    level_code: str | None = None,
) -> dict:
    """Unlock all lessons in a specific HSK/CEFR level (or all levels when level_code='ALL') for self-paced study."""
    progress_map = await ensure_user_progress_initialized(db, user_id, language_code)

    stmt = (
        select(Lesson, ProficiencyLevel)
        .join(Course, Lesson.course_id == Course.id)
        .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
        .join(LearningPath, ProficiencyLevel.learning_path_id == LearningPath.id)
        .where(LearningPath.language_code == language_code)
    )
    if level_code and level_code != "ALL":
        stmt = stmt.where(ProficiencyLevel.code == level_code)

    rows = (await db.execute(stmt)).all()
    unlocked_count = 0
    now = datetime.now(timezone.utc)
    for lesson, _lvl in rows:
        prog = progress_map.get(lesson.id)
        if prog and prog.status == "locked":
            prog.status = "unlocked"
            prog.unlocked_at = now
            unlocked_count += 1

    if unlocked_count > 0:
        await db.commit()

    return {
        "unlocked_count": unlocked_count,
        "level_code": level_code or "ALL",
        "message_vi": (
            f"Đã mở khóa {unlocked_count} bài học ({level_code or 'tất cả các cấp'}) để bạn học chủ động ngay!"
            if unlocked_count > 0
            else f"Các bài học ở mục {level_code or 'này'} đã được mở khóa sẵn."
        ),
    }


async def lock_sequential_roadmap(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str,
) -> dict:
    """Restore disciplined sequential gated mode: keep completed lessons done, keep the next frontier lesson unlocked, and re-lock future unstarted lessons."""
    progress_map = await ensure_user_progress_initialized(db, user_id, language_code)

    stmt = (
        select(Lesson, Course, ProficiencyLevel)
        .join(Course, Lesson.course_id == Course.id)
        .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
        .join(LearningPath, ProficiencyLevel.learning_path_id == LearningPath.id)
        .where(LearningPath.language_code == language_code)
        .order_by(
            ProficiencyLevel.order_index.asc(),
            Course.order_index.asc(),
            Lesson.order_index.asc(),
        )
    )
    ordered = (await db.execute(stmt)).all()

    frontier_assigned = False
    locked_count = 0
    now = datetime.now(timezone.utc)

    for lesson, _course, _lvl in ordered:
        prog = progress_map.get(lesson.id)
        if not prog:
            continue
        if prog.status == "completed":
            continue
        if not frontier_assigned:
            if prog.status == "locked":
                prog.status = "unlocked"
                prog.unlocked_at = now
            frontier_assigned = True
        else:
            if prog.status != "locked":
                prog.status = "locked"
                locked_count += 1

    await db.commit()
    return {
        "locked_count": locked_count,
        "message_vi": (
            f"Đã bật chế độ Lộ trình Tuần tự có khóa kiểm tra ({locked_count} bài phía trước chờ mở khóa theo từng chặng)."
            if locked_count > 0
            else "Lộ trình của bạn hiện đã ở chế độ Tuần tự chuẩn."
        ),
    }


async def build_today_study_plan(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str,
    profile: UserProfile | None = None,
    progress_map: dict[uuid.UUID, LearningProgress] | None = None,
) -> TodayStudyPlanSchema | None:
    """Build Today's Lesson spotlight, current unit milestone track, next checkpoint countdown, and daily missions."""
    if progress_map is None:
        progress_map = await ensure_user_progress_initialized(db, user_id, language_code)

    if profile is None:
        profile = (
            await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
        ).scalar_one_or_none()

    stmt = (
        select(Lesson, Course, ProficiencyLevel, LearningPath)
        .join(Course, Lesson.course_id == Course.id)
        .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
        .join(LearningPath, ProficiencyLevel.learning_path_id == LearningPath.id)
        .where(LearningPath.language_code == language_code)
        .order_by(
            ProficiencyLevel.order_index.asc(),
            Course.order_index.asc(),
            Lesson.order_index.asc(),
        )
    )
    ordered_rows = (await db.execute(stmt)).all()
    if not ordered_rows:
        return None

    # Assign 1-based global unit numbers across all courses in this path
    unit_number_by_course_id: dict[uuid.UUID, int] = {}
    course_lessons_map: dict[uuid.UUID, list[tuple[Lesson, Course, ProficiencyLevel]]] = {}
    for lesson, course, level, _path in ordered_rows:
        if course.id not in unit_number_by_course_id:
            unit_number_by_course_id[course.id] = len(unit_number_by_course_id) + 1
            course_lessons_map[course.id] = []
        course_lessons_map[course.id].append((lesson, course, level))

    total_units = len(unit_number_by_course_id)
    total_lessons = len(ordered_rows)
    completed_lessons = 0
    completed_today_count = 0
    total_checkpoints = 0
    checkpoints_passed = 0
    checkpoint_index_map: dict[uuid.UUID, int] = {}

    primary_idx: int | None = None
    first_uncompleted_idx: int | None = None

    for idx, (lesson, course, level, _path) in enumerate(ordered_rows):
        prog = progress_map.get(lesson.id)
        st = prog.status if prog else "locked"

        if lesson.is_gatekeeper:
            total_checkpoints += 1
            checkpoint_index_map[lesson.id] = total_checkpoints
            if st == "completed":
                checkpoints_passed += 1

        if st == "completed":
            completed_lessons += 1
            if prog and _is_today_utc(prog.completed_at):
                completed_today_count += 1
        else:
            if first_uncompleted_idx is None:
                first_uncompleted_idx = idx
            if primary_idx is None and st in ("needs_remediation", "in_progress", "unlocked"):
                primary_idx = idx

    if primary_idx is None:
        primary_idx = first_uncompleted_idx

    daily_goal_minutes = profile.daily_goal_minutes if profile else 30
    today_studied_minutes = profile.today_studied_minutes if profile else 0
    current_streak_days = profile.current_streak_days if profile else 1
    total_xp = profile.total_xp if profile else 0

    if daily_goal_minutes <= 30:
        daily_lesson_target = 1
    elif daily_goal_minutes <= 60:
        daily_lesson_target = 2
    else:
        daily_lesson_target = 3

    def _to_step_node(
        lesson_obj: Lesson, course_obj: Course, is_target: bool = False
    ) -> UnitStepNode:
        prog = progress_map.get(lesson_obj.id)
        st = prog.status if prog else "locked"
        unit_no = unit_number_by_course_id.get(course_obj.id, 1)
        return UnitStepNode(
            lesson_id=lesson_obj.id,
            slug=lesson_obj.slug,
            title=lesson_obj.title,
            short_label=_short_lesson_label(lesson_obj, unit_no),
            lesson_type=lesson_obj.lesson_type,
            is_gatekeeper=lesson_obj.is_gatekeeper,
            order_index=lesson_obj.order_index,
            estimated_minutes=lesson_obj.estimated_minutes,
            xp_reward=lesson_obj.xp_reward,
            status=st,  # type: ignore[arg-type]
            best_score=round(prog.best_score, 1) if prog else 0.0,
            is_today_target=is_target,
        )

    # Determine active unit & primary lesson
    if primary_idx is not None:
        active_lesson, active_course, active_level, _ = ordered_rows[primary_idx]
        primary_node = _to_step_node(active_lesson, active_course, is_target=True)
    else:
        # All lessons completed!
        active_lesson, active_course, active_level, _ = ordered_rows[-1]
        primary_node = None

    active_unit_number = unit_number_by_course_id.get(active_course.id, 1)
    unit_entries = course_lessons_map.get(active_course.id, [])
    current_unit_steps = [
        _to_step_node(
            l_item,
            c_item,
            is_target=(primary_node is not None and l_item.id == primary_node.lesson_id),
        )
        for l_item, c_item, _lv in unit_entries
    ]
    current_unit_completed = sum(1 for s in current_unit_steps if s.status == "completed")
    current_unit_total = len(current_unit_steps)

    # Build today's queue (up to daily_lesson_target uncompleted lessons starting at primary_idx)
    today_queue: list[UnitStepNode] = []
    upcoming_nodes: list[UnitStepNode] = []
    if primary_idx is not None:
        for idx in range(primary_idx, len(ordered_rows)):
            l_item, c_item, _lv, _p = ordered_rows[idx]
            prog = progress_map.get(l_item.id)
            st = prog.status if prog else "locked"
            if st != "completed":
                is_tgt = l_item.id == primary_node.lesson_id if primary_node else False
                step = _to_step_node(l_item, c_item, is_target=is_tgt)
                if len(today_queue) < daily_lesson_target:
                    today_queue.append(step)
                if len(upcoming_nodes) < 5:
                    upcoming_nodes.append(step)
            if len(upcoming_nodes) >= 5 and len(today_queue) >= daily_lesson_target:
                break

    # Compute Next Checkpoint Countdown
    next_checkpoint: NextCheckpointInfo | None = None
    if primary_idx is not None:
        lessons_before_checkpoint = 0
        for idx in range(primary_idx, len(ordered_rows)):
            l_item, c_item, _lv, _p = ordered_rows[idx]
            prog = progress_map.get(l_item.id)
            st = prog.status if prog else "locked"
            if st == "completed":
                continue
            if l_item.is_gatekeeper:
                cp_num = checkpoint_index_map.get(l_item.id, 1)
                next_checkpoint = NextCheckpointInfo(
                    lesson_id=l_item.id,
                    title=l_item.title,
                    unit_title=c_item.title,
                    checkpoint_number=cp_num,
                    lessons_remaining=lessons_before_checkpoint,
                    is_ready=(lessons_before_checkpoint == 0 and st != "locked"),
                    passing_threshold=l_item.passing_threshold,
                    xp_reward=l_item.xp_reward,
                    estimated_minutes=l_item.estimated_minutes,
                )
                break
            lessons_before_checkpoint += 1

    # Check vocabulary reviewed today for Mission 2
    uv_rows = (
        await db.execute(
            select(UserVocabulary)
            .join(UserVocabulary.vocabulary)
            .where(
                UserVocabulary.user_id == user_id,
                Vocabulary.language_code == language_code,
                UserVocabulary.last_reviewed_at.is_not(None),
            )
        )
    ).scalars().all()
    vocab_reviewed_today = sum(1 for uv in uv_rows if _is_today_utc(uv.last_reviewed_at))

    practice_level = _resolve_practice_level_code(
        language_code, active_level.code, active_course.order_index
    )

    # Build 3 concrete daily missions (Grammar-First Focus!)
    missions: list[TodayMissionItem] = []
    if primary_node is not None:
        is_cp_today = primary_node.is_gatekeeper
        missions.append(
            TodayMissionItem(
                mission_id="daily_lesson",
                title_vi=(
                    f"Chinh phục {primary_node.short_label} (Tổng hợp Ngữ pháp)"
                    if is_cp_today
                    else f"Học Ngữ pháp & Hoàn thành {primary_node.short_label}"
                ),
                subtitle_vi=(
                    f"Đạt >= 80% để mở khóa Chặng {min(total_units, active_unit_number + 1)}!"
                    if is_cp_today
                    else primary_node.title
                ),
                completed=(completed_today_count >= 1),
                xp_reward=primary_node.xp_reward,
                action_href=f"/lesson?id={primary_node.lesson_id}",
                action_label_vi="Làm bài kiểm tra" if is_cp_today else "Vào học ngữ pháp",
                category="checkpoint" if is_cp_today else "lesson",
            )
        )
    else:
        missions.append(
            TodayMissionItem(
                mission_id="daily_lesson",
                title_vi="Hoàn thành toàn bộ lộ trình!",
                subtitle_vi="Bạn đã chinh phục tất cả bài học hiện có. Hãy ôn lại ngữ pháp hoặc luyện đề HSK!",
                completed=True,
                xp_reward=100,
                action_href="/exams",
                action_label_vi="Luyện đề thi thử",
                category="checkpoint",
            )
        )

    vocab_label = practice_level.replace("HSK2-", "HSK ").replace("HSK3-L", "HSK 3.0 Cấp ")
    missions.append(
        TodayMissionItem(
            mission_id="daily_grammar_reorder",
            title_vi=f"Luyện Xếp câu & Cấu trúc Ngữ pháp ({vocab_label})",
            subtitle_vi="Thực hành sắp xếp trật tự câu chuẩn tiếng Trung (连词成句) và áp dụng công thức vừa học.",
            completed=(today_studied_minutes >= daily_goal_minutes),
            xp_reward=45,
            action_href="/writing#sentence-reorder",
            action_label_vi="Luyện xếp câu",
            category="skill",
        )
    )

    if next_checkpoint is not None and next_checkpoint.is_ready:
        missions.append(
            TodayMissionItem(
                mission_id="daily_checkpoint_or_quiz",
                title_vi=f"Sẵn sàng Kiểm tra Chặng {next_checkpoint.checkpoint_number}!",
                subtitle_vi=f"Hoàn thành mốc kiểm tra ngữ pháp & tổng hợp để nhận +{next_checkpoint.xp_reward} XP.",
                completed=False,
                xp_reward=next_checkpoint.xp_reward,
                action_href=f"/lesson?id={next_checkpoint.lesson_id}",
                action_label_vi="Thi Chặng ngay",
                category="checkpoint",
            )
        )
    else:
        missions.append(
            TodayMissionItem(
                mission_id="daily_checkpoint_or_quiz",
                title_vi=f"Điền từ vào câu theo ngữ cảnh ({vocab_label})",
                subtitle_vi=(
                    f"Đã ôn {vocab_reviewed_today} lượt hôm nay — luyện thêm điền từ vào câu hoàn chỉnh để nhớ cấu trúc."
                    if vocab_reviewed_today > 0
                    else f"Luyện bài tập điền từ vào chỗ trống trong câu mẫu ({vocab_label}) để nhớ ngữ pháp sâu hơn."
                ),
                completed=(vocab_reviewed_today >= 5),
                xp_reward=35,
                action_href=f"/vocabulary?tab=quiz&level={practice_level}",
                action_label_vi="Điền câu ngay",
                category="vocab",
            )
        )

    # Build Today's Grammar Focus Deep-Dive Package
    raw_grammar_pack = get_grammar_focus_for_unit(language_code, active_unit_number)
    linked_grammar_id: uuid.UUID | None = primary_node.lesson_id if primary_node else None
    linked_grammar_title: str | None = primary_node.title if primary_node else None
    # Prefer the earliest unlocked grammar lesson if current lesson is unlocked, else primary lesson
    if primary_idx is not None and primary_node and primary_node.lesson_type != "grammar":
        for idx in range(primary_idx, len(ordered_rows)):
            l_item, _c, _lv, _p = ordered_rows[idx]
            p_item = progress_map.get(l_item.id)
            if l_item.lesson_type == "grammar" and p_item and p_item.status != "locked":
                linked_grammar_id = l_item.id
                linked_grammar_title = l_item.title
                break

    grammar_focus = TodayGrammarFocusSchema(
        focus_title_vi=raw_grammar_pack["focus_title_vi"],
        stage_label=raw_grammar_pack["stage_label"],
        tip_vi=raw_grammar_pack.get("tip_vi", ""),
        grammar_points=[
            TodayGrammarPoint(
                id=gp["id"],
                title=gp["title"],
                formula=gp["formula"],
                explanation_vi=gp["explanation_vi"],
                wrong_example=gp.get("wrong_example", ""),
                right_example=gp.get("right_example", ""),
                right_pinyin=gp.get("right_pinyin", ""),
                right_meaning_vi=gp.get("right_meaning_vi", ""),
                examples=[GrammarExampleItem(**ex) for ex in gp.get("examples", [])],
            )
            for gp in raw_grammar_pack.get("grammar_points", [])
        ],
        listening_examples=[
            GrammarListeningExample(**le)
            for le in raw_grammar_pack.get("listening_examples", [])
        ],
        quick_drills=[
            TodayGrammarDrill(**qd) for qd in raw_grammar_pack.get("quick_drills", [])
        ],
        linked_grammar_lesson_id=linked_grammar_id,
        linked_grammar_lesson_title=linked_grammar_title,
    )

    completed_missions_count = sum(1 for m in missions if m.completed)

    # Craft motivational message
    if primary_node is None:
        motivation_msg = (
            f"Bạn đã hoàn thành 100% ({completed_lessons}/{total_lessons} bài) và vượt qua toàn bộ "
            f"{total_checkpoints} Bài Kiểm Tra Chặng!"
        )
    elif next_checkpoint and next_checkpoint.is_ready:
        motivation_msg = (
            f"Bạn đã nắm xong 3 bài của Chặng {active_unit_number}! "
            f"Hôm nay hãy chinh phục Kiểm tra Chặng {next_checkpoint.checkpoint_number} (>= 80%) để mở khóa Chặng mới!"
        )
    elif next_checkpoint:
        motivation_msg = (
            f"Hôm nay tập trung nắm vững {len(grammar_focus.grammar_points)} công thức Ngữ pháp cốt lõi • "
            f"Còn {next_checkpoint.lessons_remaining} bài nữa đến Kiểm tra Chặng {next_checkpoint.checkpoint_number}!"
        )
    else:
        motivation_msg = (
            f"Tiếp tục đà học {current_streak_days} ngày liên tiếp với trọng tâm Ngữ pháp {primary_node.short_label} hôm nay!"
        )

    roadmap_pct = (
        round((completed_lessons / total_lessons) * 100.0, 1) if total_lessons > 0 else 0.0
    )
    day_number = max(1, (completed_lessons // max(1, daily_lesson_target)) + 1)

    return TodayStudyPlanSchema(
        language_code=language_code,
        day_number=day_number,
        daily_lesson_target=daily_lesson_target,
        completed_today_count=completed_today_count,
        daily_goal_minutes=daily_goal_minutes,
        today_studied_minutes=today_studied_minutes,
        current_streak_days=current_streak_days,
        total_xp=total_xp,
        completed_lessons_count=completed_lessons,
        total_lessons_count=total_lessons,
        roadmap_completion_percent=roadmap_pct,
        checkpoints_passed=checkpoints_passed,
        total_checkpoints=total_checkpoints,
        current_stage_code=active_level.code,
        current_stage_title=active_level.title,
        current_unit_number=active_unit_number,
        total_units=total_units,
        current_unit_title=active_course.title,
        current_unit_completed=current_unit_completed,
        current_unit_total=current_unit_total,
        current_unit_steps=current_unit_steps,
        primary_lesson=primary_node,
        today_queue=today_queue,
        upcoming_nodes=upcoming_nodes,
        next_checkpoint=next_checkpoint,
        daily_missions=missions,
        completed_missions_count=completed_missions_count,
        motivation_message_vi=motivation_msg,
        practice_level_code=practice_level,
        grammar_focus=grammar_focus,
    )


async def get_learning_roadmap(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str,
    profile: UserProfile | None = None,
) -> RoadmapResponse:
    """Return full sequential gated roadmap with HSK 3.0 vs HSK 2.0 comparison or CEFR progression plus Today's Plan."""
    language = (
        await db.execute(select(Language).where(Language.code == language_code))
    ).scalar_one_or_none()
    if not language:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ngôn ngữ '{language_code}' không tồn tại.",
        )

    path = (
        await db.execute(
            select(LearningPath)
            .options(
                selectinload(LearningPath.levels)
                .selectinload(ProficiencyLevel.courses)
                .selectinload(Course.lessons)
                .selectinload(Lesson.exercises)
                .selectinload(Exercise.questions)
            )
            .where(LearningPath.language_code == language_code)
            .order_by(LearningPath.created_at.asc())
        )
    ).scalars().first()

    if not path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chưa có lộ trình học cho ngôn ngữ '{language_code}'.",
        )

    progress_map = await ensure_user_progress_initialized(db, user_id, language_code)

    level_nodes: list[RoadmapLevelNode] = []
    global_unit_counter = 0
    for level in sorted(path.levels, key=lambda x: x.order_index):
        course_nodes: list[RoadmapCourseNode] = []
        level_total_lessons = 0
        level_completed_lessons = 0
        level_is_unlocked = False

        for course in sorted(level.courses, key=lambda x: x.order_index):
            global_unit_counter += 1
            lesson_nodes: list[RoadmapLessonNode] = []
            course_completed = 0

            for lesson in sorted(course.lessons, key=lambda x: x.order_index):
                prog = progress_map.get(lesson.id)
                st = prog.status if prog else "locked"
                best_score = prog.best_score if prog else 0.0
                attempts = prog.attempts_count if prog else 0
                q_count = sum(len(ex.questions) for ex in (lesson.exercises or []))

                if st != "locked":
                    level_is_unlocked = True
                if st == "completed":
                    course_completed += 1
                    level_completed_lessons += 1
                level_total_lessons += 1

                lesson_nodes.append(
                    RoadmapLessonNode(
                        id=lesson.id,
                        slug=lesson.slug,
                        title=lesson.title,
                        summary=lesson.summary,
                        lesson_type=lesson.lesson_type,
                        order_index=lesson.order_index,
                        estimated_minutes=lesson.estimated_minutes,
                        passing_threshold=lesson.passing_threshold,
                        is_gatekeeper=lesson.is_gatekeeper,
                        xp_reward=lesson.xp_reward,
                        skill_tags=lesson.skill_tags or [],
                        status=st,  # type: ignore[arg-type]
                        best_score=round(best_score, 1),
                        attempts_count=attempts,
                        question_count=q_count,
                    )
                )

            unit_gp = get_grammar_focus_for_unit(language_code, global_unit_counter)
            g_points = unit_gp.get("grammar_points", [])
            grammar_patterns = [gp["title"] for gp in g_points]
            grammar_formulas = [
                {
                    "title": gp["title"],
                    "formula": gp["formula"],
                    "right_example": gp.get("right_example", ""),
                    "right_meaning_vi": gp.get("right_meaning_vi", ""),
                }
                for gp in g_points
            ]

            course_nodes.append(
                RoadmapCourseNode(
                    id=course.id,
                    slug=course.slug,
                    title=course.title,
                    description=course.description,
                    order_index=course.order_index,
                    is_gatekeeper_required=course.is_gatekeeper_required,
                    estimated_minutes=course.estimated_minutes,
                    completed_lessons=course_completed,
                    total_lessons=len(lesson_nodes),
                    grammar_patterns=grammar_patterns,
                    grammar_formulas=grammar_formulas,
                    lessons=lesson_nodes,
                )
            )

        completion_pct = (
            round((level_completed_lessons / level_total_lessons) * 100.0, 1)
            if level_total_lessons > 0
            else 0.0
        )

        level_nodes.append(
            RoadmapLevelNode(
                id=level.id,
                code=level.code,
                title=level.title,
                subtitle=level.subtitle,
                description=level.description,
                order_index=level.order_index,
                passing_score_percent=level.passing_score_percent,
                cefr_equivalent=level.cefr_equivalent,
                hsk2_equivalent=level.hsk2_equivalent,
                standard_comparison_json=level.standard_comparison_json or {},
                is_unlocked=level_is_unlocked,
                completion_percent=completion_pct,
                courses=course_nodes,
            )
        )

    today_plan = await build_today_study_plan(
        db=db,
        user_id=user_id,
        language_code=language_code,
        profile=profile,
        progress_map=progress_map,
    )

    return RoadmapResponse(
        language_code=language.code,
        language_name=language.name,
        path_id=path.id,
        path_slug=path.slug,
        path_title=path.title,
        path_description=path.description,
        path_type=path.path_type,
        metadata_json=path.metadata_json or {},
        levels=level_nodes,
        today_plan=today_plan,
    )


async def get_lesson_detail(
    db: AsyncSession, user_id: uuid.UUID, lesson_id: uuid.UUID
) -> LessonDetailResponse:
    """Retrieve complete lesson content, roadmap momentum context, curated vocabulary, and exercises."""
    stmt = (
        select(Lesson)
        .options(
            selectinload(Lesson.contents),
            selectinload(Lesson.exercises).selectinload(Exercise.questions),
            selectinload(Lesson.course)
            .selectinload(Course.level)
            .selectinload(ProficiencyLevel.learning_path),
            selectinload(Lesson.course).selectinload(Course.lessons),
        )
        .where(Lesson.id == lesson_id)
    )
    lesson = (await db.execute(stmt)).scalar_one_or_none()
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy bài học này.",
        )

    course = lesson.course
    level = course.level
    path = level.learning_path

    progress_map = await ensure_user_progress_initialized(db, user_id, path.language_code)
    prog = progress_map.get(lesson.id)

    if prog and prog.status == "locked":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Bài học này đang bị khóa theo lộ trình tuần tự (Sequential & Gated Progression). "
                "Bạn cần hoàn thành bài học trước đó và đạt >= 80% tại bài kiểm tra mở khóa."
            ),
        )

    # Compute Roadmap Momentum Context (Unit number, global lesson position, countdown to checkpoint)
    all_path_rows = (
        await db.execute(
            select(Lesson.id, Course.id)
            .join(Course, Lesson.course_id == Course.id)
            .join(ProficiencyLevel, Course.level_id == ProficiencyLevel.id)
            .where(ProficiencyLevel.learning_path_id == path.id)
            .order_by(
                ProficiencyLevel.order_index.asc(),
                Course.order_index.asc(),
                Lesson.order_index.asc(),
            )
        )
    ).all()

    course_order_map: dict[uuid.UUID, int] = {}
    global_lesson_number = 1
    for idx, (l_id, c_id) in enumerate(all_path_rows, start=1):
        if c_id not in course_order_map:
            course_order_map[c_id] = len(course_order_map) + 1
        if l_id == lesson.id:
            global_lesson_number = idx

    unit_number = course_order_map.get(course.id, 1)
    total_units = max(1, len(course_order_map))
    total_roadmap_lessons = max(1, len(all_path_rows))

    sorted_unit_lessons = sorted(course.lessons, key=lambda x: x.order_index)
    unit_steps: list[UnitStepNode] = []
    position_in_unit = 1
    unit_checkpoint_lesson: Lesson | None = None

    for idx, ul in enumerate(sorted_unit_lessons, start=1):
        if ul.id == lesson.id:
            position_in_unit = idx
        if ul.is_gatekeeper:
            unit_checkpoint_lesson = ul
        u_prog = progress_map.get(ul.id)
        u_st = u_prog.status if u_prog else "locked"
        unit_steps.append(
            UnitStepNode(
                lesson_id=ul.id,
                slug=ul.slug,
                title=ul.title,
                short_label=_short_lesson_label(ul, unit_number),
                lesson_type=ul.lesson_type,
                is_gatekeeper=ul.is_gatekeeper,
                order_index=ul.order_index,
                estimated_minutes=ul.estimated_minutes,
                xp_reward=ul.xp_reward,
                status=u_st,  # type: ignore[arg-type]
                best_score=round(u_prog.best_score, 1) if u_prog else 0.0,
                is_today_target=(ul.id == lesson.id),
            )
        )

    lessons_until_checkpoint: int | None = None
    checkpoint_title: str | None = None
    if unit_checkpoint_lesson is not None:
        checkpoint_title = unit_checkpoint_lesson.title
        if lesson.id == unit_checkpoint_lesson.id:
            lessons_until_checkpoint = 0
        else:
            remaining = sum(
                1
                for ul in sorted_unit_lessons
                if ul.order_index > lesson.order_index and not ul.is_gatekeeper
            )
            lessons_until_checkpoint = remaining

    practice_level = _resolve_practice_level_code(
        path.language_code, level.code, course.order_index
    )

    # Smart HSK level-matched vocabulary loading
    lesson_offset = max(0, (max(1, course.order_index) - 1) * 36 + (max(1, lesson.order_index) - 1) * 12)
    vocab_rows: list[Vocabulary] = []

    if path.language_code == "zh" and practice_level.startswith("HSK2-"):
        vocab_rows = list(
            (
                await db.execute(
                    select(Vocabulary)
                    .where(
                        Vocabulary.language_code == "zh",
                        Vocabulary.hsk2_level_tag == practice_level,
                    )
                    .order_by(Vocabulary.created_at.asc(), Vocabulary.term.asc())
                    .offset(lesson_offset % 120)
                    .limit(12)
                )
            )
            .scalars()
            .all()
        )

    if len(vocab_rows) < 8:
        composite_level_map: dict[str, list[str]] = {
            "PINYIN": ["PINYIN", "HSK3-L1"],
            "HSK3-L4-L6": ["HSK3-L4", "HSK3-L5", "HSK3-L6"],
            "HSK3-L7-L9": ["HSK3-L7", "HSK3-L8", "HSK3-L9"],
        }
        target_tags = composite_level_map.get(level.code, [level.code])
        vocab_rows = list(
            (
                await db.execute(
                    select(Vocabulary)
                    .where(
                        Vocabulary.language_code == path.language_code,
                        Vocabulary.level_tag.in_(target_tags),
                    )
                    .order_by(Vocabulary.created_at.asc(), Vocabulary.term.asc())
                    .offset(lesson_offset)
                    .limit(12)
                )
            )
            .scalars()
            .all()
        )

    if len(vocab_rows) < 6 and lesson_offset > 0:
        composite_level_map = {
            "PINYIN": ["PINYIN", "HSK3-L1"],
            "HSK3-L4-L6": ["HSK3-L4", "HSK3-L5", "HSK3-L6"],
            "HSK3-L7-L9": ["HSK3-L7", "HSK3-L8", "HSK3-L9"],
        }
        target_tags = composite_level_map.get(level.code, [level.code])
        vocab_rows = list(
            (
                await db.execute(
                    select(Vocabulary)
                    .where(
                        Vocabulary.language_code == path.language_code,
                        Vocabulary.level_tag.in_(target_tags),
                    )
                    .order_by(Vocabulary.created_at.asc(), Vocabulary.term.asc())
                    .limit(12)
                )
            )
            .scalars()
            .all()
        )

    vocab_items = [
        {
            "id": str(v.id),
            "term": v.term,
            "phonetic": v.phonetic,
            "sino_vietnamese": v.sino_vietnamese,
            "part_of_speech": v.part_of_speech,
            "meaning_vi": v.meaning_vi,
            "meaning_en": v.meaning_en,
            "example_target": v.example_target,
            "example_phonetic": v.example_phonetic,
            "example_vi": v.example_vi,
            "level_tag": v.level_tag,
            "hsk2_level_tag": v.hsk2_level_tag,
            "metadata": v.metadata_json or {},
        }
        for v in vocab_rows
    ]

    exercises_public = [
        ExercisePublicSchema(
            id=ex.id,
            title=ex.title,
            instructions_vi=ex.instructions_vi,
            exercise_type=ex.exercise_type,
            skill_focus=ex.skill_focus,
            time_limit_seconds=ex.time_limit_seconds,
            passing_score=ex.passing_score,
            questions=[
                ExerciseQuestionPublicSchema(
                    id=q.id,
                    order_index=q.order_index,
                    question_type=q.question_type,  # type: ignore[arg-type]
                    skill_tag=q.skill_tag,
                    points=q.points,
                    prompt_json=q.prompt_json,
                )
                for q in sorted(ex.questions, key=lambda item: item.order_index)
            ],
        )
        for ex in lesson.exercises
    ]

    unit_grammar_pack = get_grammar_focus_for_unit(path.language_code, unit_number)
    grammar_spotlight = [
        TodayGrammarPoint(
            id=gp["id"],
            title=gp["title"],
            formula=gp["formula"],
            explanation_vi=gp["explanation_vi"],
            wrong_example=gp.get("wrong_example", ""),
            right_example=gp.get("right_example", ""),
            right_pinyin=gp.get("right_pinyin", ""),
            right_meaning_vi=gp.get("right_meaning_vi", ""),
            examples=[GrammarExampleItem(**ex) for ex in gp.get("examples", [])],
        )
        for gp in unit_grammar_pack.get("grammar_points", [])
    ]
    listening_examples = [
        GrammarListeningExample(**le)
        for le in unit_grammar_pack.get("listening_examples", [])
    ]
    extra_drills = [
        TodayGrammarDrill(**qd) for qd in unit_grammar_pack.get("quick_drills", [])
    ]

    return LessonDetailResponse(
        id=lesson.id,
        slug=lesson.slug,
        title=lesson.title,
        summary=lesson.summary,
        lesson_type=lesson.lesson_type,
        order_index=lesson.order_index,
        estimated_minutes=lesson.estimated_minutes,
        passing_threshold=lesson.passing_threshold,
        is_gatekeeper=lesson.is_gatekeeper,
        xp_reward=lesson.xp_reward,
        skill_tags=lesson.skill_tags or [],
        language_code=path.language_code,
        level_code=level.code,
        level_title=level.title,
        hsk2_equivalent=level.hsk2_equivalent,
        course_title=course.title,
        status=prog.status if prog else "unlocked",
        best_score=round(prog.best_score, 1) if prog else 0.0,
        unit_number=unit_number,
        total_units=total_units,
        position_in_unit=position_in_unit,
        unit_total_lessons=len(sorted_unit_lessons),
        global_lesson_number=global_lesson_number,
        total_roadmap_lessons=total_roadmap_lessons,
        lessons_until_checkpoint=lessons_until_checkpoint,
        checkpoint_title=checkpoint_title,
        unit_steps=unit_steps,
        practice_level_code=practice_level,
        grammar_spotlight=grammar_spotlight,
        listening_examples=listening_examples,
        extra_drills=extra_drills,
        contents=[
            LessonContentResponse.model_validate(c)
            for c in sorted(lesson.contents, key=lambda item: item.order_index)
        ],
        exercises=exercises_public,
        vocabulary_items=vocab_items,
    )
