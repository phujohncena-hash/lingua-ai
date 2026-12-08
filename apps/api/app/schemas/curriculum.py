from typing import Any, Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field


# --- Strict Pydantic v2 Polymorphic JSONB Schemas for Lesson Content ---
class VocabSpotlightItem(BaseModel):
    term: str
    phonetic: str  # IPA for English, Pinyin with tone marks for Chinese
    sino_vietnamese: str | None = None
    part_of_speech: str
    meaning_vi: str
    meaning_en: str
    example_target: str
    example_phonetic: str | None = None
    example_vi: str
    stroke_order_guide: list[str] | None = None
    tone_note: str | None = None
    hsk3_band: str | None = None
    hsk2_level: str | None = None


class LessonContentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_index: int
    title: str
    content_type: str
    body_json: dict[str, Any]


class ExerciseQuestionPublicSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_index: int
    question_type: Literal[
        "multiple_choice",
        "fill_blank",
        "sentence_reorder",
        "tone_discrimination",
        "pinyin_matching",
        "hanzi_stroke",
        "pronunciation_read_aloud",
        "short_writing",
    ]
    skill_tag: str
    points: float
    prompt_json: dict[str, Any]


class ExercisePublicSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    instructions_vi: str
    exercise_type: str
    skill_focus: str
    time_limit_seconds: int | None = None
    passing_score: float
    questions: list[ExerciseQuestionPublicSchema]


class RoadmapLessonNode(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    summary: str
    lesson_type: str
    order_index: int
    estimated_minutes: int
    passing_threshold: int
    is_gatekeeper: bool
    xp_reward: int
    skill_tags: list[str]
    status: Literal["locked", "unlocked", "in_progress", "completed", "needs_remediation"] = "locked"
    best_score: float = 0.0
    attempts_count: int = 0
    question_count: int = 0


class RoadmapCourseNode(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    description: str
    order_index: int
    is_gatekeeper_required: bool
    estimated_minutes: int
    completed_lessons: int
    total_lessons: int
    grammar_patterns: list[str] = Field(default_factory=list)
    grammar_formulas: list[dict[str, str]] = Field(default_factory=list)
    lessons: list[RoadmapLessonNode]


class RoadmapLevelNode(BaseModel):
    id: uuid.UUID
    code: str
    title: str
    subtitle: str
    description: str
    order_index: int
    passing_score_percent: int
    cefr_equivalent: str | None = None
    hsk2_equivalent: str | None = None
    standard_comparison_json: dict[str, Any] = Field(default_factory=dict)
    is_unlocked: bool
    completion_percent: float
    courses: list[RoadmapCourseNode]


class UnitStepNode(BaseModel):
    lesson_id: uuid.UUID
    slug: str
    title: str
    short_label: str
    lesson_type: str
    is_gatekeeper: bool
    order_index: int
    estimated_minutes: int
    xp_reward: int
    status: Literal["locked", "unlocked", "in_progress", "completed", "needs_remediation"] = "locked"
    best_score: float = 0.0
    is_today_target: bool = False


class NextCheckpointInfo(BaseModel):
    lesson_id: uuid.UUID
    title: str
    unit_title: str
    checkpoint_number: int
    lessons_remaining: int
    is_ready: bool
    passing_threshold: int
    xp_reward: int
    estimated_minutes: int


class TodayMissionItem(BaseModel):
    mission_id: str
    title_vi: str
    subtitle_vi: str
    completed: bool
    xp_reward: int
    action_href: str
    action_label_vi: str
    category: Literal["lesson", "checkpoint", "vocab", "skill"] = "lesson"


class GrammarExampleItem(BaseModel):
    hanzi: str
    pinyin: str = ""
    meaning_vi: str = ""


class TodayGrammarPoint(BaseModel):
    id: str
    title: str
    formula: str
    explanation_vi: str
    wrong_example: str = ""
    right_example: str = ""
    right_pinyin: str = ""
    right_meaning_vi: str = ""
    examples: list[GrammarExampleItem] = Field(default_factory=list)


class GrammarListeningExample(BaseModel):
    speaker: str
    hanzi: str
    pinyin: str = ""
    meaning_vi: str = ""
    grammar_note_vi: str = ""


class TodayGrammarDrill(BaseModel):
    drill_id: str
    pattern_tag: str
    audio_text: str = ""
    question: str
    options: list[str] = Field(default_factory=list)
    correct_answer: str
    explanation_vi: str


class TodayGrammarFocusSchema(BaseModel):
    focus_title_vi: str
    stage_label: str
    tip_vi: str = ""
    grammar_points: list[TodayGrammarPoint] = Field(default_factory=list)
    listening_examples: list[GrammarListeningExample] = Field(default_factory=list)
    quick_drills: list[TodayGrammarDrill] = Field(default_factory=list)
    linked_grammar_lesson_id: uuid.UUID | None = None
    linked_grammar_lesson_title: str | None = None


class UnitOverviewItem(BaseModel):
    unit_number: int
    course_id: uuid.UUID
    title: str
    short_title: str
    stage_code: str
    hsk_tag: str
    completed_lessons: int
    total_lessons: int
    status: Literal["completed", "in_progress", "unlocked", "locked"] = "locked"
    is_current_active: bool = False
    first_lesson_id: uuid.UUID | None = None
    next_lesson_id: uuid.UUID | None = None


class TodayStudyPlanSchema(BaseModel):
    language_code: str
    day_number: int
    daily_lesson_target: int
    completed_today_count: int
    daily_goal_minutes: int
    today_studied_minutes: int
    current_streak_days: int
    total_xp: int
    completed_lessons_count: int
    total_lessons_count: int
    roadmap_completion_percent: float
    checkpoints_passed: int
    total_checkpoints: int
    current_stage_code: str
    current_stage_title: str
    current_unit_number: int
    active_unit_number: int = 1
    is_viewing_other_unit: bool = False
    total_units: int
    current_unit_title: str
    current_unit_completed: int
    current_unit_total: int
    current_unit_steps: list[UnitStepNode] = Field(default_factory=list)
    all_units: list[UnitOverviewItem] = Field(default_factory=list)
    primary_lesson: UnitStepNode | None = None
    today_queue: list[UnitStepNode] = Field(default_factory=list)
    upcoming_nodes: list[UnitStepNode] = Field(default_factory=list)
    next_checkpoint: NextCheckpointInfo | None = None
    daily_missions: list[TodayMissionItem] = Field(default_factory=list)
    completed_missions_count: int = 0
    motivation_message_vi: str = ""
    practice_level_code: str = "HSK2-1"
    grammar_focus: TodayGrammarFocusSchema | None = None


class RoadmapResponse(BaseModel):
    language_code: str
    language_name: str
    path_id: uuid.UUID
    path_slug: str
    path_title: str
    path_description: str
    path_type: str
    metadata_json: dict[str, Any]
    levels: list[RoadmapLevelNode]
    today_plan: TodayStudyPlanSchema | None = None


class LessonDetailResponse(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    summary: str
    lesson_type: str
    order_index: int
    estimated_minutes: int
    passing_threshold: int
    is_gatekeeper: bool
    xp_reward: int
    skill_tags: list[str]
    language_code: str
    level_code: str
    level_title: str
    hsk2_equivalent: str | None = None
    course_title: str
    status: str
    best_score: float
    unit_number: int = 1
    total_units: int = 1
    position_in_unit: int = 1
    unit_total_lessons: int = 1
    global_lesson_number: int = 1
    total_roadmap_lessons: int = 1
    lessons_until_checkpoint: int | None = None
    checkpoint_title: str | None = None
    unit_steps: list[UnitStepNode] = Field(default_factory=list)
    practice_level_code: str = "HSK2-1"
    grammar_spotlight: list[TodayGrammarPoint] = Field(default_factory=list)
    listening_examples: list[GrammarListeningExample] = Field(default_factory=list)
    extra_drills: list[TodayGrammarDrill] = Field(default_factory=list)
    contents: list[LessonContentResponse]
    exercises: list[ExercisePublicSchema]
    vocabulary_items: list[dict[str, Any]]
