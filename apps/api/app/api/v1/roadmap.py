from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.factory import AIProviderFactory
from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.quiz_utils import shuffle_options
from app.models.progress import LearningMistake
from app.models.user import User
from app.schemas.curriculum import RoadmapResponse, TodayStudyPlanSchema
from app.schemas.progress import (
    GenerateRemedialRequest,
    GenerateRemedialResponse,
    RemedialDrillItem,
)
from pydantic import BaseModel
from app.services.roadmap_service import (
    build_today_study_plan,
    get_learning_roadmap,
    lock_sequential_roadmap,
    unlock_roadmap_level,
)

router = APIRouter(prefix="/roadmap", tags=["Learning Roadmap & Adaptive AI"])


@router.get("", response_model=RoadmapResponse)
async def get_roadmap_endpoint(
    lang: str | None = Query(default=None, pattern="^(en|zh)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> RoadmapResponse:
    """Get sequential & gated learning roadmap for English (CEFR) or Chinese (Pinyin + HSK 3.0 vs HSK 2.0)."""
    target_lang = lang or current_user.profile.active_language_code
    return await get_learning_roadmap(
        db=db,
        user_id=current_user.id,
        language_code=target_lang,
        profile=current_user.profile,
    )


@router.get("/today-plan", response_model=TodayStudyPlanSchema | None)
async def get_today_study_plan_endpoint(
    lang: str | None = Query(default=None, pattern="^(en|zh)$"),
    unit: int | None = Query(default=None, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodayStudyPlanSchema | None:
    """Return today's guided lesson, unit milestone stepper, checkpoint countdown, and daily missions."""
    target_lang = lang or current_user.profile.active_language_code
    return await build_today_study_plan(
        db=db,
        user_id=current_user.id,
        language_code=target_lang,
        profile=current_user.profile,
        selected_unit_number=unit,
    )


class LockSequentialRequest(BaseModel):
    language_code: str = "zh"


@router.post("/lock-sequential")
async def lock_sequential_roadmap_endpoint(
    payload: LockSequentialRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Restore sequential checkpoint-gated progression while preserving all completed lessons."""
    return await lock_sequential_roadmap(
        db=db,
        user_id=current_user.id,
        language_code=payload.language_code,
    )


class UnlockLevelRequest(BaseModel):
    language_code: str = "zh"
    level_code: str = "ALL"


@router.post("/unlock-level")
async def unlock_roadmap_level_endpoint(
    payload: UnlockLevelRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Unlock all lessons in a target HSK/CEFR level (or ALL) for learners who already have prior proficiency."""
    return await unlock_roadmap_level(
        db=db,
        user_id=current_user.id,
        language_code=payload.language_code,
        level_code=payload.level_code,
    )


@router.post("/generate-remedial", response_model=GenerateRemedialResponse)
async def generate_remedial_endpoint(
    payload: GenerateRemedialRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GenerateRemedialResponse:
    """Generate targeted AI remedial exercises and preview the Active Memory Injection prompt."""
    llm = AIProviderFactory.get_llm_provider()
    remedial_data = await llm.generate_remedial_drills(
        language_code=payload.language_code,
        failed_skill_tags=payload.skill_tags,
        mistake_examples=payload.recent_mistake_examples,
    )

    mistakes_rows = (
        await db.execute(
            select(LearningMistake)
            .where(
                LearningMistake.user_id == current_user.id,
                LearningMistake.language_code == payload.language_code,
            )
            .order_by(LearningMistake.frequency.desc())
            .limit(5)
        )
    ).scalars().all()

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
    system_prompt = await llm.build_active_memory_system_prompt(
        language_code=payload.language_code,
        mode="daily_scenario",
        target_level="A1-A2" if payload.language_code == "en" else "HSK 3.0 Band 1",
        high_priority_mistakes=mistakes_dicts,
    )

    return GenerateRemedialResponse(
        language_code=payload.language_code,
        generated_by_provider=llm.provider_name,
        coach_message_vi=remedial_data["coach_message_vi"],
        drills=[
            RemedialDrillItem.model_validate(
                {**d, "options": shuffle_options(d.get("options", []))}
            )
            for d in remedial_data.get("drills", [])
        ],
        injected_memory_preview={
            "high_priority_mistakes_count": len(mistakes_dicts),
            "system_prompt_injected": system_prompt,
        },
    )
