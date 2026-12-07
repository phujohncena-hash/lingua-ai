from datetime import datetime, timedelta, timezone
import math
import random
import re
import unicodedata
import uuid

from fastapi import HTTPException, status
from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.progress import SkillAssessment
from app.models.user import UserProfile
from app.models.vocabulary import UserVocabulary, Vocabulary, VocabularyReview
from app.schemas.skills import (
    EnrollVocabBatchRequest,
    EnrollVocabBatchResponse,
    FSRSCardSchema,
    FSRSDeckOverviewResponse,
    FSRSIntervalPreview,
    HSKLevelStat,
    RecordVocabPracticeRequest,
    RecordVocabPracticeResponse,
    SubmitFSRSReviewRequest,
    SubmitFSRSReviewResponse,
    VocabPracticeDrillItem,
    VocabPracticeSetResponse,
    VocabPracticeWordItem,
    VocabularyCatalogItem,
    VocabularyCatalogResponse,
)

# Authentic FSRS v4.5 Default Parameters (w0..w16)
FSRS_W = [
    0.4872,
    1.4003,
    3.7145,
    13.8206,
    5.1618,
    1.2298,
    0.8975,
    0.031,
    1.6474,
    0.1367,
    1.0461,
    2.1072,
    0.0793,
    0.3246,
    1.587,
    0.2272,
    2.8755,
]

STATE_LABELS = {
    0: "New (Thẻ mới)",
    1: "Learning (Đang học)",
    2: "Review (Ôn tập định kỳ)",
    3: "Relearning (Học lại do quên)",
}

HSK3_LEVEL_META = [
    ("HSK3-L1", "HSK 3.0 Cấp 1"),
    ("HSK3-L2", "HSK 3.0 Cấp 2"),
    ("HSK3-L3", "HSK 3.0 Cấp 3"),
    ("HSK3-L4", "HSK 3.0 Cấp 4"),
    ("HSK3-L5", "HSK 3.0 Cấp 5"),
    ("HSK3-L6", "HSK 3.0 Cấp 6"),
    ("HSK3-L7", "HSK 3.0 Cấp 7"),
    ("HSK3-L8", "HSK 3.0 Cấp 8"),
    ("HSK3-L9", "HSK 3.0 Cấp 9"),
]

HSK2_LEVEL_META = [
    ("HSK2-1", "HSK 2.0 Cấp 1"),
    ("HSK2-2", "HSK 2.0 Cấp 2"),
    ("HSK2-3", "HSK 2.0 Cấp 3"),
    ("HSK2-4", "HSK 2.0 Cấp 4"),
    ("HSK2-5", "HSK 2.0 Cấp 5"),
    ("HSK2-6", "HSK 2.0 Cấp 6"),
]

THEMATIC_PACK_META = [
    ("chengyu", "Thành ngữ 4 chữ (成语)"),
    ("bct_business", "Thương mại & Công nghệ (BCT)"),
    ("daily_spoken", "Khẩu ngữ & Đời sống"),
    ("travel_cuisine", "Du lịch & Ẩm thực"),
    ("measure_words", "Lượng từ cốt lõi (量词)"),
]


def _clamp(val: float, low: float, high: float) -> float:
    return max(low, min(high, val))


def compute_retrievability(elapsed_days: float, stability: float) -> float:
    """FSRS power-law forgetting curve: R(t, S) = (1 + t / (9 * S)) ^ -1."""
    if stability <= 0:
        return 0.0
    t = max(0.0, elapsed_days)
    r = math.pow(1.0 + t / (9.0 * stability), -1.0)
    return round(_clamp(r * 100.0, 1.0, 100.0), 1)


def compute_next_fsrs_parameters(
    state: int,
    stability: float,
    difficulty: float,
    elapsed_days: int,
    rating: int,
) -> tuple[int, float, float, int]:
    """
    Calculate (new_state, new_stability, new_difficulty, scheduled_days)
    according to FSRS DSR (Difficulty-Stability-Retrievability) equations.
    rating: 1 = Again, 2 = Hard, 3 = Good, 4 = Easy
    """
    if state == 0:
        new_s = FSRS_W[rating - 1]
        new_d = _clamp(FSRS_W[4] - FSRS_W[5] * (rating - 3), 1.0, 10.0)
        if rating == 1:
            return 1, round(new_s, 2), round(new_d, 2), 0
        if rating == 2:
            return 1, round(new_s, 2), round(new_d, 2), 1
        if rating == 3:
            return 2, round(new_s, 2), round(new_d, 2), max(2, round(new_s))
        return 2, round(new_s, 2), round(new_d, 2), max(5, round(new_s))

    delta_d = -FSRS_W[6] * (rating - 3)
    d_prime = difficulty + delta_d * ((10.0 - difficulty) / 9.0)
    new_d = _clamp(FSRS_W[7] * FSRS_W[4] + (1.0 - FSRS_W[7]) * d_prime, 1.0, 10.0)

    r_frac = compute_retrievability(max(1, elapsed_days), stability) / 100.0

    if rating == 1:
        s_forget = (
            FSRS_W[11]
            * math.pow(new_d, -FSRS_W[12])
            * (math.pow(stability + 1.0, FSRS_W[13]) - 1.0)
            * math.exp(FSRS_W[14] * (1.0 - r_frac))
        )
        new_s = _clamp(s_forget, 0.4, stability * 0.7)
        return 3, round(new_s, 2), round(new_d, 2), 0

    hard_penalty = FSRS_W[15] if rating == 2 else 1.0
    easy_bonus = FSRS_W[16] if rating == 4 else 1.0

    growth = (
        1.0
        + math.exp(FSRS_W[8])
        * (11.0 - new_d)
        * math.pow(stability, -FSRS_W[9])
        * (math.exp(FSRS_W[10] * (1.0 - r_frac)) - 1.0)
        * hard_penalty
        * easy_bonus
    )
    new_s = _clamp(stability * growth, 1.0, 3650.0)
    scheduled_days = max(1, int(round(new_s)))
    if rating == 2:
        scheduled_days = max(1, int(round(new_s * 0.6)))
    elif rating == 4:
        scheduled_days = max(scheduled_days + 2, int(round(new_s * 1.3)))

    return 2, round(new_s, 2), round(new_d, 2), scheduled_days


def build_interval_preview(
    state: int, stability: float, difficulty: float, elapsed_days: int
) -> FSRSIntervalPreview:
    _, _, _, d_hard = compute_next_fsrs_parameters(
        state, stability, difficulty, elapsed_days, 2
    )
    _, _, _, d_good = compute_next_fsrs_parameters(
        state, stability, difficulty, elapsed_days, 3
    )
    _, _, _, d_easy = compute_next_fsrs_parameters(
        state, stability, difficulty, elapsed_days, 4
    )
    return FSRSIntervalPreview(
        again_label="< 10 phút",
        hard_label=f"{max(1, d_hard)} ngày",
        good_label=f"{max(2, d_good)} ngày",
        easy_label=f"{max(4, d_easy)} ngày",
    )


async def get_fsrs_deck_overview(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str,
    level: str | None = None,
) -> FSRSDeckOverviewResponse:
    """Return user's active FSRS cards for the language with live DSR memory metrics & interval previews."""
    existing_uvs = (
        await db.execute(
            select(UserVocabulary)
            .options(selectinload(UserVocabulary.vocabulary))
            .join(UserVocabulary.vocabulary)
            .where(
                UserVocabulary.user_id == user_id,
                Vocabulary.language_code == language_code,
            )
        )
    ).scalars().all()

    if not existing_uvs:
        starter_stmt = select(Vocabulary).where(Vocabulary.language_code == language_code)
        if language_code == "zh":
            starter_stmt = starter_stmt.where(
                or_(
                    Vocabulary.level_tag == "PINYIN",
                    Vocabulary.hsk2_level_tag == "HSK2-1",
                    Vocabulary.level_tag == "HSK3-L1",
                )
            ).limit(15)
        starter_vocabs = (await db.execute(starter_stmt)).scalars().all()
        now_init = datetime.now(timezone.utc)
        for v in starter_vocabs:
            db.add(
                UserVocabulary(
                    user_id=user_id,
                    vocabulary_id=v.id,
                    state=0,
                    stability=1.5,
                    difficulty=5.0,
                    reps=0,
                    lapses=0,
                    due_at=now_init,
                    source_type="curriculum",
                )
            )
        if starter_vocabs:
            await db.commit()
            existing_uvs = (
                await db.execute(
                    select(UserVocabulary)
                    .options(selectinload(UserVocabulary.vocabulary))
                    .join(UserVocabulary.vocabulary)
                    .where(
                        UserVocabulary.user_id == user_id,
                        Vocabulary.language_code == language_code,
                    )
                )
            ).scalars().all()

    if level and level != "ALL":
        if level.startswith("HSK2-"):
            existing_uvs = [
                uv for uv in existing_uvs if uv.vocabulary.hsk2_level_tag == level
            ]
        else:
            existing_uvs = [
                uv for uv in existing_uvs if uv.vocabulary.level_tag == level
            ]

    now = datetime.now(timezone.utc)
    cards: list[FSRSCardSchema] = []
    due_now_count = 0
    new_count = 0
    learning_count = 0
    review_count = 0
    retentions: list[float] = []

    sorted_uvs = sorted(existing_uvs, key=lambda item: item.due_at)
    for uv in sorted_uvs:
        v = uv.vocabulary
        due_aware = (
            uv.due_at
            if uv.due_at.tzinfo is not None
            else uv.due_at.replace(tzinfo=timezone.utc)
        )
        is_due = due_aware <= now
        if is_due:
            due_now_count += 1
        if uv.state == 0:
            new_count += 1
        elif uv.state in (1, 3):
            learning_count += 1
        else:
            review_count += 1

        elapsed = max(0, uv.elapsed_days)
        ret = compute_retrievability(elapsed, uv.stability)
        retentions.append(ret)

        if len(cards) < 250:
            cards.append(
                FSRSCardSchema(
                    user_vocabulary_id=uv.id,
                    vocabulary_id=v.id,
                    language_code=language_code,  # type: ignore[arg-type]
                    term=v.term,
                    phonetic=v.phonetic,
                    sino_vietnamese=v.sino_vietnamese,
                    part_of_speech=v.part_of_speech,
                    meaning_vi=v.meaning_vi,
                    meaning_en=v.meaning_en,
                    example_target=v.example_target,
                    example_phonetic=v.example_phonetic,
                    example_vi=v.example_vi,
                    level_tag=v.level_tag,
                    hsk2_level_tag=v.hsk2_level_tag,
                    metadata_json=v.metadata_json or {},
                    state=uv.state,
                    state_label=STATE_LABELS.get(uv.state, "Review"),
                    stability=round(uv.stability, 2),
                    difficulty=round(uv.difficulty, 2),
                    retrievability_percent=ret,
                    reps=uv.reps,
                    lapses=uv.lapses,
                    due_at=due_aware,
                    is_due_now=is_due,
                    interval_preview=build_interval_preview(
                        uv.state, uv.stability, uv.difficulty, elapsed
                    ),
                )
            )

    avg_ret = round(sum(retentions) / len(retentions), 1) if retentions else 92.0
    return FSRSDeckOverviewResponse(
        language_code=language_code,  # type: ignore[arg-type]
        total_cards=len(sorted_uvs),
        due_now_count=due_now_count,
        new_count=new_count,
        learning_count=learning_count,
        review_count=review_count,
        average_retention_percent=avg_ret,
        cards=cards,
    )


async def get_vocabulary_catalog(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str = "zh",
    system: str = "hsk3",
    level: str = "ALL",
    search: str = "",
    pack: str = "ALL",
    only_in_fsrs: bool = False,
    page: int = 1,
    page_size: int = 36,
) -> VocabularyCatalogResponse:
    """Paginated, searchable full HSK 1–9 / HSK 2.0 1–6 vocabulary catalog with per-level FSRS mastery stats."""
    total_catalog_words = (
        await db.execute(
            select(func.count(Vocabulary.id)).where(
                Vocabulary.language_code == language_code
            )
        )
    ).scalar_one()

    uv_rows = (
        await db.execute(
            select(
                UserVocabulary.vocabulary_id,
                UserVocabulary.id,
                UserVocabulary.state,
                UserVocabulary.stability,
                UserVocabulary.reps,
                Vocabulary.level_tag,
                Vocabulary.hsk2_level_tag,
            )
            .join(Vocabulary, UserVocabulary.vocabulary_id == Vocabulary.id)
            .where(
                UserVocabulary.user_id == user_id,
                Vocabulary.language_code == language_code,
            )
        )
    ).all()

    uv_by_vocab: dict[uuid.UUID, tuple[uuid.UUID, int, float]] = {}
    hsk3_enrolled: dict[str, int] = {}
    hsk3_mastered: dict[str, int] = {}
    hsk2_enrolled: dict[str, int] = {}
    hsk2_mastered: dict[str, int] = {}

    for vid, uv_id, st, stab, reps, ltag, h2tag in uv_rows:
        uv_by_vocab[vid] = (uv_id, st, stab)
        norm_l3 = "HSK3-L1" if ltag == "PINYIN" else ltag
        hsk3_enrolled[norm_l3] = hsk3_enrolled.get(norm_l3, 0) + 1
        if reps >= 1 and stab >= 3.0:
            hsk3_mastered[norm_l3] = hsk3_mastered.get(norm_l3, 0) + 1
        if h2tag:
            hsk2_enrolled[h2tag] = hsk2_enrolled.get(h2tag, 0) + 1
            if reps >= 1 and stab >= 3.0:
                hsk2_mastered[h2tag] = hsk2_mastered.get(h2tag, 0) + 1

    hsk3_totals_rows = (
        await db.execute(
            select(Vocabulary.level_tag, func.count(Vocabulary.id))
            .where(Vocabulary.language_code == language_code)
            .group_by(Vocabulary.level_tag)
        )
    ).all()
    hsk3_totals: dict[str, int] = {}
    for tag, cnt in hsk3_totals_rows:
        norm = "HSK3-L1" if tag == "PINYIN" else tag
        hsk3_totals[norm] = hsk3_totals.get(norm, 0) + cnt

    hsk2_totals_rows = (
        await db.execute(
            select(Vocabulary.hsk2_level_tag, func.count(Vocabulary.id))
            .where(
                Vocabulary.language_code == language_code,
                Vocabulary.hsk2_level_tag.is_not(None),
            )
            .group_by(Vocabulary.hsk2_level_tag)
        )
    ).all()
    hsk2_totals = {str(tag): int(cnt) for tag, cnt in hsk2_totals_rows if tag}

    hsk3_stats = [
        HSKLevelStat(
            level_code=code,
            label_vi=lbl,
            total_words=hsk3_totals.get(code, 0),
            enrolled_in_fsrs=hsk3_enrolled.get(code, 0),
            mastered_count=hsk3_mastered.get(code, 0),
        )
        for code, lbl in HSK3_LEVEL_META
    ]
    hsk2_stats = [
        HSKLevelStat(
            level_code=code,
            label_vi=lbl,
            total_words=hsk2_totals.get(code, 0),
            enrolled_in_fsrs=hsk2_enrolled.get(code, 0),
            mastered_count=hsk2_mastered.get(code, 0),
        )
        for code, lbl in HSK2_LEVEL_META
    ]

    thematic_pack_stats: list[HSKLevelStat] = []
    if language_code == "zh":
        pack_rows = (
            await db.execute(
                select(Vocabulary.id, Vocabulary.metadata_json).where(
                    Vocabulary.language_code == "zh",
                    cast(Vocabulary.metadata_json, String).ilike('%"pack"%'),
                )
            )
        ).all()
        pack_totals: dict[str, int] = {}
        pack_enrolled: dict[str, int] = {}
        pack_mastered: dict[str, int] = {}
        uv_reps_by_vocab = {vid: (reps, stab) for vid, _uv_id, _st, stab, reps, _l3, _h2 in uv_rows}
        for vid, mjson in pack_rows:
            pcode = (mjson or {}).get("pack")
            if not pcode:
                continue
            pack_totals[pcode] = pack_totals.get(pcode, 0) + 1
            if vid in uv_by_vocab:
                pack_enrolled[pcode] = pack_enrolled.get(pcode, 0) + 1
                reps_v, stab_v = uv_reps_by_vocab.get(vid, (0, 0.0))
                if reps_v >= 1 and stab_v >= 3.0:
                    pack_mastered[pcode] = pack_mastered.get(pcode, 0) + 1
        thematic_pack_stats = [
            HSKLevelStat(
                level_code=code,
                label_vi=lbl,
                total_words=pack_totals.get(code, 0),
                enrolled_in_fsrs=pack_enrolled.get(code, 0),
                mastered_count=pack_mastered.get(code, 0),
            )
            for code, lbl in THEMATIC_PACK_META
            if pack_totals.get(code, 0) > 0
        ]

    conditions = [Vocabulary.language_code == language_code]
    if pack and pack != "ALL" and language_code == "zh":
        conditions.append(
            cast(Vocabulary.metadata_json, String).ilike(f'%"pack"%"{pack}"%')
        )
    if level and level != "ALL":
        if system == "hsk2" or level.startswith("HSK2-"):
            conditions.append(Vocabulary.hsk2_level_tag == level)
        else:
            if level == "HSK3-L1":
                conditions.append(
                    or_(Vocabulary.level_tag == "HSK3-L1", Vocabulary.level_tag == "PINYIN")
                )
            else:
                conditions.append(Vocabulary.level_tag == level)
    elif system == "hsk2" and language_code == "zh":
        conditions.append(Vocabulary.hsk2_level_tag.is_not(None))

    q_clean = search.strip()
    if q_clean:
        like_pat = f"%{q_clean}%"
        conditions.append(
            or_(
                Vocabulary.term.ilike(like_pat),
                Vocabulary.phonetic.ilike(like_pat),
                Vocabulary.meaning_vi.ilike(like_pat),
                Vocabulary.meaning_en.ilike(like_pat),
                Vocabulary.sino_vietnamese.ilike(like_pat),
            )
        )

    if only_in_fsrs:
        if not uv_by_vocab:
            return VocabularyCatalogResponse(
                language_code=language_code,  # type: ignore[arg-type]
                system=system,  # type: ignore[arg-type]
                active_level=level,
                total_catalog_words=total_catalog_words,
                filtered_count=0,
                enrolled_fsrs_total=0,
                page=1,
                page_size=page_size,
                total_pages=1,
                hsk3_level_stats=hsk3_stats,
                hsk2_level_stats=hsk2_stats,
                thematic_pack_stats=thematic_pack_stats,
                items=[],
            )
        conditions.append(Vocabulary.id.in_(list(uv_by_vocab.keys())))

    filtered_count = (
        await db.execute(select(func.count(Vocabulary.id)).where(*conditions))
    ).scalar_one()

    total_pages = max(1, math.ceil(filtered_count / max(1, page_size)))
    safe_page = max(1, min(page, total_pages))
    offset = (safe_page - 1) * page_size

    rows = (
        await db.execute(
            select(Vocabulary)
            .where(*conditions)
            .order_by(Vocabulary.level_tag.asc(), Vocabulary.term.asc())
            .offset(offset)
            .limit(page_size)
        )
    ).scalars().all()

    items: list[VocabularyCatalogItem] = []
    for v in rows:
        uv_info = uv_by_vocab.get(v.id)
        items.append(
            VocabularyCatalogItem(
                vocabulary_id=v.id,
                language_code=language_code,  # type: ignore[arg-type]
                term=v.term,
                phonetic=v.phonetic,
                sino_vietnamese=v.sino_vietnamese,
                part_of_speech=v.part_of_speech,
                meaning_vi=v.meaning_vi,
                meaning_en=v.meaning_en,
                example_target=v.example_target,
                example_phonetic=v.example_phonetic,
                example_vi=v.example_vi,
                level_tag=v.level_tag,
                hsk2_level_tag=v.hsk2_level_tag,
                metadata_json=v.metadata_json or {},
                in_fsrs=uv_info is not None,
                user_vocabulary_id=uv_info[0] if uv_info else None,
                fsrs_state=uv_info[1] if uv_info else None,
                fsrs_stability=round(uv_info[2], 2) if uv_info else None,
            )
        )

    return VocabularyCatalogResponse(
        language_code=language_code,  # type: ignore[arg-type]
        system=system,  # type: ignore[arg-type]
        active_level=level,
        total_catalog_words=total_catalog_words,
        filtered_count=filtered_count,
        enrolled_fsrs_total=len(uv_by_vocab),
        page=safe_page,
        page_size=page_size,
        total_pages=total_pages,
        hsk3_level_stats=hsk3_stats,
        hsk2_level_stats=hsk2_stats,
        thematic_pack_stats=thematic_pack_stats,
        items=items,
    )


async def enroll_vocabulary_batch(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: EnrollVocabBatchRequest,
) -> EnrollVocabBatchResponse:
    """Enroll specific vocabulary items OR the next N unenrolled words of an HSK level into the user's FSRS deck."""
    existing_ids = set(
        (
            await db.execute(
                select(UserVocabulary.vocabulary_id)
                .join(Vocabulary, UserVocabulary.vocabulary_id == Vocabulary.id)
                .where(
                    UserVocabulary.user_id == user_id,
                    Vocabulary.language_code == payload.language_code,
                )
            )
        )
        .scalars()
        .all()
    )

    candidate_ids: list[uuid.UUID] = []
    already_count = 0

    if payload.vocabulary_ids:
        for vid in payload.vocabulary_ids:
            if vid in existing_ids:
                already_count += 1
            else:
                candidate_ids.append(vid)
    else:
        conditions = [Vocabulary.language_code == payload.language_code]
        if payload.level and payload.level != "ALL":
            if payload.level.startswith("PACK:"):
                pack_name = payload.level.split(":", 1)[1]
                conditions.append(
                    cast(Vocabulary.metadata_json, String).ilike(
                        f'%"pack"%"{pack_name}"%'
                    )
                )
            elif payload.system == "hsk2" or payload.level.startswith("HSK2-"):
                conditions.append(Vocabulary.hsk2_level_tag == payload.level)
            elif payload.level == "HSK3-L1":
                conditions.append(
                    or_(Vocabulary.level_tag == "HSK3-L1", Vocabulary.level_tag == "PINYIN")
                )
            else:
                conditions.append(Vocabulary.level_tag == payload.level)
        if existing_ids:
            conditions.append(Vocabulary.id.not_in(list(existing_ids)))

        candidate_ids = list(
            (
                await db.execute(
                    select(Vocabulary.id)
                    .where(*conditions)
                    .order_by(Vocabulary.level_tag.asc(), Vocabulary.term.asc())
                    .limit(payload.count)
                )
            )
            .scalars()
            .all()
        )

    now = datetime.now(timezone.utc)
    for vid in candidate_ids:
        db.add(
            UserVocabulary(
                user_id=user_id,
                vocabulary_id=vid,
                state=0,
                stability=1.5,
                difficulty=5.0,
                reps=0,
                lapses=0,
                due_at=now,
                source_type="hsk_catalog_batch",
            )
        )

    if candidate_ids:
        await db.commit()

    total_in_fsrs = len(existing_ids) + len(candidate_ids)
    lvl_display = payload.level or "HSK"
    if candidate_ids:
        msg = f"Đã nạp thành công {len(candidate_ids)} từ ({lvl_display}) vào hàng đợi ôn tập FSRS! Tổng thẻ đang ôn: {total_in_fsrs}."
    else:
        msg = f"Toàn bộ từ được chọn ở mục {lvl_display} đã có sẵn trong hàng đợi FSRS của bạn ({total_in_fsrs} thẻ)."

    return EnrollVocabBatchResponse(
        enrolled_count=len(candidate_ids),
        already_enrolled_count=already_count,
        total_in_fsrs=total_in_fsrs,
        status_message_vi=msg,
    )


async def submit_fsrs_card_review(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: SubmitFSRSReviewRequest,
) -> SubmitFSRSReviewResponse:
    """Process an FSRS flashcard review (1: Again, 2: Hard, 3: Good, 4: Easy) and schedule next interval."""
    uv = (
        await db.execute(
            select(UserVocabulary)
            .options(selectinload(UserVocabulary.vocabulary))
            .where(
                UserVocabulary.id == payload.user_vocabulary_id,
                UserVocabulary.user_id == user_id,
            )
        )
    ).scalar_one_or_none()

    if not uv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy thẻ từ vựng FSRS.",
        )

    prev_state = uv.state
    prev_s = uv.stability
    prev_d = uv.difficulty
    now = datetime.now(timezone.utc)

    elapsed = 1
    if uv.last_reviewed_at:
        last_aware = (
            uv.last_reviewed_at
            if uv.last_reviewed_at.tzinfo is not None
            else uv.last_reviewed_at.replace(tzinfo=timezone.utc)
        )
        elapsed = max(1, (now - last_aware).days or 1)

    new_state, new_s, new_d, sched_days = compute_next_fsrs_parameters(
        state=prev_state,
        stability=prev_s,
        difficulty=prev_d,
        elapsed_days=elapsed,
        rating=payload.rating,
    )

    if payload.rating == 1:
        next_due = now + timedelta(minutes=10)
        uv.lapses += 1
        xp = 5
    else:
        next_due = now + timedelta(days=sched_days)
        xp = 15 if payload.rating >= 3 else 10

    uv.state = new_state
    uv.stability = new_s
    uv.difficulty = new_d
    uv.elapsed_days = elapsed
    uv.scheduled_days = sched_days
    uv.reps += 1
    uv.last_reviewed_at = now
    uv.due_at = next_due

    review_log = VocabularyReview(
        user_vocabulary_id=uv.id,
        rating=payload.rating,
        state_before=prev_state,
        stability_before=prev_s,
        difficulty_before=prev_d,
        review_duration_ms=payload.review_duration_ms,
        reviewed_at=now,
    )
    db.add(review_log)

    profile = (
        await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    ).scalar_one_or_none()
    if profile:
        profile.total_xp += xp

    skill = (
        await db.execute(
            select(SkillAssessment).where(
                SkillAssessment.user_id == user_id,
                SkillAssessment.language_code == uv.vocabulary.language_code,
            )
        )
    ).scalar_one_or_none()
    if skill and payload.rating >= 3:
        skill.vocabulary_score = min(100.0, round(skill.vocabulary_score + 0.8, 1))

    await db.commit()

    msg = (
        f"Đã cập nhật FSRS cho '{uv.vocabulary.term}': Stability {prev_s}d → {new_s}d, "
        f"Difficulty {prev_d} → {new_d}. Lịch ôn tiếp theo: "
        + ("sau 10 phút." if sched_days == 0 else f"sau {sched_days} ngày.")
    )

    return SubmitFSRSReviewResponse(
        user_vocabulary_id=uv.id,
        term=uv.vocabulary.term,
        rating=payload.rating,
        previous_state=prev_state,
        new_state=new_state,
        new_state_label=STATE_LABELS.get(new_state, "Review"),
        previous_stability=round(prev_s, 2),
        new_stability=new_s,
        previous_difficulty=round(prev_d, 2),
        new_difficulty=new_d,
        scheduled_days=sched_days,
        next_due_at=next_due,
        xp_awarded=xp,
        scheduler_message_vi=msg,
    )


# ==============================================================================
# 6. RANDOM 20-WORD FLASHCARD & INTERACTIVE FILL-IN-THE-BLANK PRACTICE ENGINE
# ==============================================================================
def _strip_pinyin_tones(text: str) -> str:
    """Convert accented Pinyin (e.g. 'xué xí') into normalized ASCII ('xuexi') for forgiving typing checks."""
    if not text:
        return ""
    # Replace ü with v/u forms cleanly
    normalized = unicodedata.normalize("NFD", text.lower())
    stripped = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", stripped)


def _clean_short_meaning(meaning_vi: str, max_len: int = 72) -> str:
    txt = (meaning_vi or "").strip()
    if len(txt) <= max_len:
        return txt
    parts = re.split(r"[;；]", txt)
    first = parts[0].strip()
    if 4 <= len(first) <= max_len:
        return first
    return txt[: max_len - 1].rstrip() + "…"


_PRACTICE_LEVEL_LABELS: dict[str, str] = {
    "HSK2-1": "HSK 1 (Cơ bản)",
    "HSK2-2": "HSK 2 (Sơ cấp)",
    "HSK2-3": "HSK 3 (Trung sơ)",
    "HSK2-4": "HSK 4 (Trung cấp)",
    "HSK2-5": "HSK 5 (Trung cao)",
    "HSK2-6": "HSK 6 (Cao cấp)",
    "HSK3-L1": "HSK 3.0 Cấp 1",
    "HSK3-L2": "HSK 3.0 Cấp 2",
    "HSK3-L3": "HSK 3.0 Cấp 3",
    "HSK3-L4": "HSK 3.0 Cấp 4",
    "HSK3-L5": "HSK 3.0 Cấp 5",
    "HSK3-L6": "HSK 3.0 Cấp 6",
    "HSK3-L7-L9": "HSK 7–9 (Chuyên sâu)",
    "SAVED": "Sổ từ đã lưu của bạn",
    "ALL": "Ngẫu nhiên tất cả các cấp",
}


async def get_random_vocabulary_practice_set(
    db: AsyncSession,
    user_id: uuid.UUID,
    language_code: str = "zh",
    level: str = "HSK2-1",
    pack: str = "ALL",
    count: int = 20,
    mode: str = "mixed",
) -> VocabPracticeSetResponse:
    """
    Build a fresh random 20-word Flashcard set + interactive Fill-in-the-Blank /
    Multiple-Choice / Typing exercise set directly from the 12,407-word bank.
    """
    if language_code == "zh":
        from app.seeds.import_hsk_vocab import import_complete_hsk_vocabulary

        await import_complete_hsk_vocabulary(db)

    saved_ids = set(
        (
            await db.execute(
                select(UserVocabulary.vocabulary_id)
                .join(Vocabulary, UserVocabulary.vocabulary_id == Vocabulary.id)
                .where(
                    UserVocabulary.user_id == user_id,
                    Vocabulary.language_code == language_code,
                )
            )
        )
        .scalars()
        .all()
    )

    conditions = [Vocabulary.language_code == language_code]
    level_label = _PRACTICE_LEVEL_LABELS.get(level, level)

    if language_code == "zh" and pack and pack != "ALL":
        pack_map = dict(THEMATIC_PACK_META)
        level_label = pack_map.get(pack, pack)
        conditions.append(
            cast(Vocabulary.metadata_json, String).ilike(f'%"pack"%"{pack}"%')
        )
    elif level == "SAVED":
        if saved_ids:
            conditions.append(Vocabulary.id.in_(list(saved_ids)))
        else:
            level_label = "HSK 1 (Cơ bản)" if language_code == "zh" else "Tiếng Anh cốt lõi"
            if language_code == "zh":
                conditions.append(Vocabulary.hsk2_level_tag == "HSK2-1")
    elif language_code == "zh" and level and level != "ALL":
        if level == "HSK3-L7-L9":
            conditions.append(Vocabulary.level_tag.in_(["HSK3-L7", "HSK3-L8", "HSK3-L9"]))
        elif level == "HSK3-L4-L6":
            conditions.append(Vocabulary.level_tag.in_(["HSK3-L4", "HSK3-L5", "HSK3-L6"]))
        elif level.startswith("HSK2-"):
            conditions.append(Vocabulary.hsk2_level_tag == level)
        elif level == "HSK3-L1":
            conditions.append(
                or_(Vocabulary.level_tag == "HSK3-L1", Vocabulary.level_tag == "PINYIN")
            )
        else:
            conditions.append(Vocabulary.level_tag == level)
    elif language_code == "en":
        level_label = "Tiếng Anh thực chiến (CEFR / IELTS / TOEIC)"

    total_pool_size = (
        await db.execute(select(func.count(Vocabulary.id)).where(*conditions))
    ).scalar_one()

    # Fetch a randomized candidate pool (up to 240 rows) directly from DB
    candidate_rows = list(
        (
            await db.execute(
                select(Vocabulary)
                .where(*conditions)
                .order_by(func.random())
                .limit(240)
            )
        )
        .scalars()
        .all()
    )

    # Deduplicate by term & prioritize entries with real example sentences containing term
    seen_terms: set[str] = set()
    unique_candidates: list[Vocabulary] = []
    for row in candidate_rows:
        t = (row.term or "").strip()
        if not t or t in seen_terms:
            continue
        seen_terms.add(t)
        unique_candidates.append(row)

    with_exact_ex = [
        v for v in unique_candidates if v.example_target and v.term in v.example_target
    ]
    without_exact_ex = [
        v for v in unique_candidates if not (v.example_target and v.term in v.example_target)
    ]
    random.shuffle(with_exact_ex)
    random.shuffle(without_exact_ex)
    ordered_pool = with_exact_ex + without_exact_ex
    selected = ordered_pool[: min(count, len(ordered_pool))]

    # Ensure rich distractor pool (at least 30 other words)
    distractor_pool = list(unique_candidates)
    if len(distractor_pool) < 24:
        extra = (
            await db.execute(
                select(Vocabulary)
                .where(Vocabulary.language_code == language_code)
                .order_by(func.random())
                .limit(60)
            )
        ).scalars().all()
        for ex_v in extra:
            if ex_v.term not in seen_terms:
                seen_terms.add(ex_v.term)
                distractor_pool.append(ex_v)

    word_items: list[VocabPracticeWordItem] = []
    for v in selected:
        meta = v.metadata_json or {}
        strokes_val = meta.get("strokes") if isinstance(meta.get("strokes"), int) else None
        trad_val = (
            str(meta.get("traditional"))
            if isinstance(meta.get("traditional"), str) and meta.get("traditional") != v.term
            else None
        )
        word_items.append(
            VocabPracticeWordItem(
                vocabulary_id=v.id,
                language_code=v.language_code,  # type: ignore[arg-type]
                term=v.term,
                phonetic=v.phonetic,
                sino_vietnamese=v.sino_vietnamese,
                part_of_speech=v.part_of_speech,
                meaning_vi=v.meaning_vi,
                meaning_en=v.meaning_en,
                example_target=v.example_target,
                example_phonetic=v.example_phonetic,
                example_vi=v.example_vi,
                level_tag=v.level_tag,
                hsk2_level_tag=v.hsk2_level_tag,
                strokes=strokes_val,
                traditional=trad_val,
                in_saved=v.id in saved_ids,
            )
        )

    # Generate interactive drills matching real classroom exercises:
    # Fill-in-the-blank in real sentences, Meaning MC, Hanzi MC, and Listening/Typing
    drills: list[VocabPracticeDrillItem] = []
    mixed_cycle = [
        "fill_blank",
        "meaning_mc",
        "fill_blank",
        "hanzi_mc",
        "typing",
        "fill_blank",
        "meaning_mc",
        "fill_blank",
    ]

    for idx, v in enumerate(selected):
        has_sentence_blank = bool(v.example_target and v.term in v.example_target)
        if mode == "fill_blank":
            dtype = "fill_blank" if has_sentence_blank else "hanzi_mc"
        elif mode in ("meaning_mc", "hanzi_mc", "typing"):
            dtype = mode
        else:
            cand_type = mixed_cycle[idx % len(mixed_cycle)]
            dtype = (
                "hanzi_mc"
                if (cand_type == "fill_blank" and not has_sentence_blank)
                else cand_type
            )

        other_words = [d for d in distractor_pool if d.term != v.term]
        random.shuffle(other_words)

        short_meaning = _clean_short_meaning(v.meaning_vi)
        clean_ex_vi = (v.example_vi or "").replace("[EN] ", "").strip()
        ascii_pinyin = _strip_pinyin_tones(v.phonetic)
        accept_list = list(
            dict.fromkeys(
                [
                    x
                    for x in [
                        v.term.strip(),
                        v.phonetic.strip().lower(),
                        ascii_pinyin,
                    ]
                    if x
                ]
            )
        )

        if dtype == "fill_blank":
            blanked = v.example_target.replace(v.term, " _____ ", 1)
            wrong_terms: list[str] = []
            for d in other_words:
                if d.term != v.term and d.term not in wrong_terms:
                    wrong_terms.append(d.term)
                if len(wrong_terms) == 3:
                    break
            opts = [v.term, *wrong_terms]
            random.shuffle(opts)
            hint_parts = []
            if clean_ex_vi:
                hint_parts.append(f"Nghĩa câu: {clean_ex_vi}")
            hint_parts.append(f"Gợi ý từ cần điền: {short_meaning}")
            drills.append(
                VocabPracticeDrillItem(
                    drill_id=f"fill_{idx}_{v.id.hex[:6]}",
                    vocabulary_id=v.id,
                    drill_type="fill_blank",
                    prompt_label_vi="Điền từ thích hợp vào chỗ trống trong câu",
                    prompt_main=blanked,
                    prompt_sub=clean_ex_vi or f"Nghĩa từ cần điền: {short_meaning}",
                    audio_text=v.example_target,
                    hint_vi=" • ".join(hint_parts),
                    full_sentence=v.example_target,
                    full_sentence_phonetic=v.example_phonetic,
                    full_sentence_vi=clean_ex_vi,
                    options=opts,
                    correct_answer=v.term,
                    acceptable_answers=accept_list,
                    term=v.term,
                    phonetic=v.phonetic,
                    sino_vietnamese=v.sino_vietnamese,
                    meaning_vi=v.meaning_vi,
                    explanation_vi=(
                        f"Đáp án là '{v.term}' ({v.phonetic}"
                        + (f" — Hán-Việt: {v.sino_vietnamese}" if v.sino_vietnamese else "")
                        + f"): {short_meaning}. Câu hoàn chỉnh: {v.example_target}"
                    ),
                )
            )
        elif dtype == "meaning_mc":
            wrong_meanings: list[str] = []
            for d in other_words:
                m = _clean_short_meaning(d.meaning_vi)
                if m and m.lower() != short_meaning.lower() and m not in wrong_meanings:
                    wrong_meanings.append(m)
                if len(wrong_meanings) == 3:
                    break
            opts = [short_meaning, *wrong_meanings]
            random.shuffle(opts)
            drills.append(
                VocabPracticeDrillItem(
                    drill_id=f"mean_{idx}_{v.id.hex[:6]}",
                    vocabulary_id=v.id,
                    drill_type="meaning_mc",
                    prompt_label_vi="Chọn nghĩa tiếng Việt đúng của từ sau",
                    prompt_main=v.term,
                    prompt_sub=v.phonetic,
                    audio_text=v.term,
                    hint_vi=(
                        f"Âm Hán-Việt: {v.sino_vietnamese}"
                        if v.sino_vietnamese
                        else f"Từ loại: {v.part_of_speech}"
                    ),
                    full_sentence=v.example_target or None,
                    full_sentence_phonetic=v.example_phonetic or None,
                    full_sentence_vi=clean_ex_vi or None,
                    options=opts,
                    correct_answer=short_meaning,
                    acceptable_answers=[short_meaning],
                    term=v.term,
                    phonetic=v.phonetic,
                    sino_vietnamese=v.sino_vietnamese,
                    meaning_vi=v.meaning_vi,
                    explanation_vi=(
                        f"'{v.term}' ({v.phonetic}"
                        + (f" • {v.sino_vietnamese}" if v.sino_vietnamese else "")
                        + f") nghĩa là: {v.meaning_vi}."
                    ),
                )
            )
        elif dtype == "hanzi_mc":
            wrong_terms = []
            for d in other_words:
                if d.term != v.term and d.term not in wrong_terms:
                    wrong_terms.append(d.term)
                if len(wrong_terms) == 3:
                    break
            opts = [v.term, *wrong_terms]
            random.shuffle(opts)
            drills.append(
                VocabPracticeDrillItem(
                    drill_id=f"hanzi_{idx}_{v.id.hex[:6]}",
                    vocabulary_id=v.id,
                    drill_type="hanzi_mc",
                    prompt_label_vi="Chọn đúng chữ Hán tương ứng với nghĩa tiếng Việt",
                    prompt_main=short_meaning,
                    prompt_sub=(
                        f"Hán-Việt: {v.sino_vietnamese}" if v.sino_vietnamese else v.part_of_speech
                    ),
                    audio_text=v.term,
                    hint_vi=f"Phát âm: {v.phonetic}",
                    full_sentence=v.example_target or None,
                    full_sentence_phonetic=v.example_phonetic or None,
                    full_sentence_vi=clean_ex_vi or None,
                    options=opts,
                    correct_answer=v.term,
                    acceptable_answers=accept_list,
                    term=v.term,
                    phonetic=v.phonetic,
                    sino_vietnamese=v.sino_vietnamese,
                    meaning_vi=v.meaning_vi,
                    explanation_vi=(
                        f"Nghĩa '{short_meaning}' viết là '{v.term}' ({v.phonetic})."
                    ),
                )
            )
        else:  # typing (Nghe & gõ Chữ Hán hoặc Pinyin)
            prompt_text = short_meaning
            if has_sentence_blank:
                prompt_text = v.example_target.replace(v.term, " _____ ", 1)
            drills.append(
                VocabPracticeDrillItem(
                    drill_id=f"type_{idx}_{v.id.hex[:6]}",
                    vocabulary_id=v.id,
                    drill_type="typing",
                    prompt_label_vi=(
                        "Nghe & gõ từ cần điền (Chữ Hán hoặc Pinyin không dấu đều được)"
                        if has_sentence_blank
                        else "Nghe phát âm & gõ Chữ Hán hoặc Pinyin"
                    ),
                    prompt_main=prompt_text,
                    prompt_sub=f"Nghĩa từ: {short_meaning}" + (f" • Hán-Việt: {v.sino_vietnamese}" if v.sino_vietnamese else ""),
                    audio_text=v.term,
                    hint_vi=f"Chữ đầu Pinyin: {ascii_pinyin[:2]}... ({len(v.term)} chữ Hán)" if ascii_pinyin else f"{len(v.term)} ký tự",
                    full_sentence=v.example_target or None,
                    full_sentence_phonetic=v.example_phonetic or None,
                    full_sentence_vi=clean_ex_vi or None,
                    options=[],
                    correct_answer=v.term,
                    acceptable_answers=accept_list,
                    term=v.term,
                    phonetic=v.phonetic,
                    sino_vietnamese=v.sino_vietnamese,
                    meaning_vi=v.meaning_vi,
                    explanation_vi=(
                        f"Đáp án chuẩn: '{v.term}' (Pinyin: {v.phonetic}) — {v.meaning_vi}."
                    ),
                )
            )

    return VocabPracticeSetResponse(
        language_code=language_code,  # type: ignore[arg-type]
        level_label=level_label,
        total_pool_size=int(total_pool_size),
        words=word_items,
        drills=drills,
    )


async def record_vocabulary_practice_result(
    db: AsyncSession,
    user_id: uuid.UUID,
    payload: RecordVocabPracticeRequest,
) -> RecordVocabPracticeResponse:
    """Silently sync flashcard / quiz / matching practice results into UserVocabulary & XP."""
    now = datetime.now(timezone.utc)
    if not payload.items:
        total_saved = (
            await db.execute(
                select(func.count(UserVocabulary.id))
                .join(Vocabulary, UserVocabulary.vocabulary_id == Vocabulary.id)
                .where(
                    UserVocabulary.user_id == user_id,
                    Vocabulary.language_code == payload.language_code,
                )
            )
        ).scalar_one()
        return RecordVocabPracticeResponse(
            saved_count=0,
            known_count=0,
            xp_awarded=0,
            total_saved_words=int(total_saved),
            message_vi="Chưa có từ nào cần lưu.",
        )

    vids = list({it.vocabulary_id for it in payload.items})
    existing_uvs = {
        uv.vocabulary_id: uv
        for uv in (
            await db.execute(
                select(UserVocabulary).where(
                    UserVocabulary.user_id == user_id,
                    UserVocabulary.vocabulary_id.in_(vids),
                )
            )
        )
        .scalars()
        .all()
    }

    saved_count = 0
    known_count = 0
    for it in payload.items:
        if it.known:
            known_count += 1
        uv = existing_uvs.get(it.vocabulary_id)
        if uv is None:
            uv = UserVocabulary(
                user_id=user_id,
                vocabulary_id=it.vocabulary_id,
                state=2 if it.known else 1,
                stability=3.0 if it.known else 0.8,
                difficulty=4.5 if it.known else 6.0,
                elapsed_days=0,
                scheduled_days=3 if it.known else 0,
                reps=1 if it.known else 0,
                lapses=0 if it.known else 1,
                due_at=now + timedelta(days=3) if it.known else now,
                last_reviewed_at=now,
                source_type=payload.session_type,
            )
            db.add(uv)
            existing_uvs[it.vocabulary_id] = uv
            saved_count += 1
        else:
            uv.last_reviewed_at = now
            if it.known:
                uv.reps += 1
                uv.state = 2
                uv.stability = min(180.0, round(max(1.5, uv.stability * 1.6), 2))
                uv.scheduled_days = max(1, int(round(uv.stability)))
                uv.due_at = now + timedelta(days=uv.scheduled_days)
            else:
                uv.lapses += 1
                uv.state = 3
                uv.stability = max(0.5, round(uv.stability * 0.5, 2))
                uv.scheduled_days = 0
                uv.due_at = now
            saved_count += 1

    xp = min(60, known_count * 2 + (10 if payload.session_type == "quiz" and known_count >= 5 else 0))
    if xp > 0:
        profile = (
            await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
        ).scalar_one_or_none()
        if profile:
            profile.total_xp += xp
            profile.today_studied_minutes = min(300, profile.today_studied_minutes + 2)

        skill = (
            await db.execute(
                select(SkillAssessment).where(
                    SkillAssessment.user_id == user_id,
                    SkillAssessment.language_code == payload.language_code,
                )
            )
        ).scalar_one_or_none()
        if skill and known_count > 0:
            skill.vocabulary_score = min(100.0, round(skill.vocabulary_score + 0.5, 1))

    await db.commit()

    total_saved = (
        await db.execute(
            select(func.count(UserVocabulary.id))
            .join(Vocabulary, UserVocabulary.vocabulary_id == Vocabulary.id)
            .where(
                UserVocabulary.user_id == user_id,
                Vocabulary.language_code == payload.language_code,
            )
        )
    ).scalar_one()

    return RecordVocabPracticeResponse(
        saved_count=saved_count,
        known_count=known_count,
        xp_awarded=xp,
        total_saved_words=int(total_saved),
        message_vi=f"Đã lưu tiến độ {saved_count} từ ({known_count} từ đã thuộc, +{xp} XP).",
    )
