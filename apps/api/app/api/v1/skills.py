from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.skills import (
    EnrollVocabBatchRequest,
    EnrollVocabBatchResponse,
    EvaluateHanziStrokeRequest,
    EvaluateHanziStrokeResponse,
    FSRSDeckOverviewResponse,
    ListeningTrackItem,
    ReadingPassageItem,
    RecordVocabPracticeRequest,
    RecordVocabPracticeResponse,
    SubmitFSRSReviewRequest,
    SubmitFSRSReviewResponse,
    SubmitListeningExerciseRequest,
    SubmitListeningExerciseResponse,
    SubmitReadingQuizRequest,
    SubmitReadingQuizResponse,
    SubmitWritingEvaluationRequest,
    SubmitWritingEvaluationResponse,
    VocabPracticeSetResponse,
    VocabularyCatalogResponse,
    VocabularyCollectionsResponse,
)
from app.services.fsrs_service import (
    enroll_vocabulary_batch,
    get_fsrs_deck_overview,
    get_random_vocabulary_practice_set,
    get_vocabulary_catalog,
    get_vocabulary_collections,
    record_vocabulary_practice_result,
    submit_fsrs_card_review,
)
from app.services.skills_service import (
    evaluate_hanzi_stroke_practice,
    evaluate_writing_submission,
    get_writing_catalog,
    list_listening_tracks,
    list_reading_passages,
    submit_listening_exercise,
    submit_reading_quiz,
)

router = APIRouter()


@router.get("/listening/tracks", response_model=list[ListeningTrackItem])
async def get_listening_tracks_endpoint(
    lang: str = Query(default="en", pattern="^(en|zh)$"),
    _current_user: User = Depends(get_current_user),
) -> list[ListeningTrackItem]:
    """List Smart Listening Lab tracks with sentence timestamps, dictation blanks & tone/phoneme quizzes."""
    return list_listening_tracks(language_code=lang)


@router.post("/listening/submit", response_model=SubmitListeningExerciseResponse)
async def submit_listening_endpoint(
    payload: SubmitListeningExerciseRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubmitListeningExerciseResponse:
    """Submit dictation & listening quiz answers and receive AI Acoustic Decoding Diagnostics."""
    return await submit_listening_exercise(
        db=db, user_id=current_user.id, payload=payload
    )


@router.get("/reading/passages", response_model=list[ReadingPassageItem])
async def get_reading_passages_endpoint(
    lang: str = Query(default="en", pattern="^(en|zh)$"),
    _current_user: User = Depends(get_current_user),
) -> list[ReadingPassageItem]:
    """List Interactive Reading passages with Chinese Word Segmentation and contextual lexicon popups."""
    return list_reading_passages(language_code=lang)


@router.post("/reading/submit", response_model=SubmitReadingQuizResponse)
async def submit_reading_quiz_endpoint(
    payload: SubmitReadingQuizRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubmitReadingQuizResponse:
    """Submit Reading Comprehension answers and receive evidence quote explanations."""
    return await submit_reading_quiz(db=db, user_id=current_user.id, payload=payload)


@router.get("/writing/catalog")
async def get_writing_catalog_endpoint(
    lang: str = Query(default="en", pattern="^(en|zh)$"),
    _current_user: User = Depends(get_current_user),
) -> dict:
    """List AI Writing prompts (IELTS/TOEIC/HSK), Sentence Reordering challenges & Hanzi Stroke specs."""
    return get_writing_catalog(language_code=lang)


@router.post("/writing/evaluate", response_model=SubmitWritingEvaluationResponse)
async def evaluate_writing_endpoint(
    payload: SubmitWritingEvaluationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubmitWritingEvaluationResponse:
    """Grade student essay with 4-criteria rubrics, inline grammar/lexical corrections & upgraded rewrite."""
    return await evaluate_writing_submission(
        db=db, user_id=current_user.id, payload=payload
    )


@router.post("/writing/hanzi-stroke", response_model=EvaluateHanziStrokeResponse)
async def evaluate_hanzi_stroke_endpoint(
    payload: EvaluateHanziStrokeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> EvaluateHanziStrokeResponse:
    """Evaluate Chinese Hanzi stroke order practice and persist stroke order diagnostics."""
    return await evaluate_hanzi_stroke_practice(
        db=db, user_id=current_user.id, payload=payload
    )


@router.get("/fsrs/deck", response_model=FSRSDeckOverviewResponse)
async def get_fsrs_deck_endpoint(
    lang: str = Query(default="en", pattern="^(en|zh)$"),
    level: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FSRSDeckOverviewResponse:
    """Get user's FSRS v4.5 Spaced Repetition vocabulary deck with live DSR metrics and interval previews."""
    return await get_fsrs_deck_overview(
        db=db, user_id=current_user.id, language_code=lang, level=level
    )


@router.post("/fsrs/review", response_model=SubmitFSRSReviewResponse)
async def submit_fsrs_review_endpoint(
    payload: SubmitFSRSReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubmitFSRSReviewResponse:
    """Submit an FSRS flashcard rating (1=Again, 2=Hard, 3=Good, 4=Easy) and compute next schedule."""
    return await submit_fsrs_card_review(
        db=db, user_id=current_user.id, payload=payload
    )


@router.get("/vocabulary/collections", response_model=VocabularyCollectionsResponse)
async def get_vocabulary_collections_endpoint(
    lang: str = Query(default="zh", pattern="^(en|zh)$"),
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> VocabularyCollectionsResponse:
    """List thematic topics, curated packs, Pinyin A-Z letters, 23 Pinyin initials, and 20 core Hanzi radicals with live counts."""
    return await get_vocabulary_collections(db=db, language_code=lang)


@router.get("/vocabulary/catalog", response_model=VocabularyCatalogResponse)
async def get_vocabulary_catalog_endpoint(
    lang: str = Query(default="zh", pattern="^(en|zh)$"),
    system: str = Query(default="hsk3", pattern="^(hsk3|hsk2)$"),
    level: str = Query(default="ALL"),
    search: str = Query(default=""),
    pack: str = Query(default="ALL"),
    topic: str = Query(default="ALL"),
    pinyin_initial: str = Query(default="ALL"),
    radical: str = Query(default="ALL"),
    only_in_fsrs: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=36, ge=10, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> VocabularyCatalogResponse:
    """Browse, search and filter the complete imported HSK 1–9 / HSK 2.0 1–6, topic, Pinyin & radical vocabulary bank."""
    return await get_vocabulary_catalog(
        db=db,
        user_id=current_user.id,
        language_code=lang,
        system=system,
        level=level,
        search=search,
        pack=pack,
        topic=topic,
        pinyin_initial=pinyin_initial,
        radical=radical,
        only_in_fsrs=only_in_fsrs,
        page=page,
        page_size=page_size,
    )


@router.post("/vocabulary/enroll-batch", response_model=EnrollVocabBatchResponse)
async def enroll_vocabulary_batch_endpoint(
    payload: EnrollVocabBatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> EnrollVocabBatchResponse:
    """Enroll selected words or the next N words of any HSK level, topic, Pinyin initial or radical into the user's FSRS deck."""
    return await enroll_vocabulary_batch(
        db=db, user_id=current_user.id, payload=payload
    )


@router.get("/vocabulary/practice-set", response_model=VocabPracticeSetResponse)
async def get_vocab_practice_set_endpoint(
    lang: str = Query(default="zh", pattern="^(en|zh)$"),
    level: str = Query(default="HSK2-1"),
    pack: str = Query(default="ALL"),
    topic: str = Query(default="ALL"),
    pinyin_initial: str = Query(default="ALL"),
    radical: str = Query(default="ALL"),
    sort_order: str = Query(default="random", pattern="^(random|level_asc|pinyin_asc)$"),
    offset: int = Query(default=0, ge=0),
    count: int = Query(default=20, ge=5, le=40),
    mode: str = Query(
        default="mixed", pattern="^(mixed|fill_blank|meaning_mc|hanzi_mc|typing)$"
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> VocabPracticeSetResponse:
    """Generate a study set of Flashcards, Listening Drills, Writing Specs & Quizzes filtered by HSK level, topic, Pinyin, or radical."""
    return await get_random_vocabulary_practice_set(
        db=db,
        user_id=current_user.id,
        language_code=lang,
        level=level,
        pack=pack,
        topic=topic,
        pinyin_initial=pinyin_initial,
        radical=radical,
        sort_order=sort_order,
        offset=offset,
        count=count,
        mode=mode,
    )


@router.post("/vocabulary/practice-record", response_model=RecordVocabPracticeResponse)
async def record_vocab_practice_endpoint(
    payload: RecordVocabPracticeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecordVocabPracticeResponse:
    """Save flashcard / quiz / matching progress directly into the user's spaced-repetition bank & award XP."""
    return await record_vocabulary_practice_result(
        db=db, user_id=current_user.id, payload=payload
    )
