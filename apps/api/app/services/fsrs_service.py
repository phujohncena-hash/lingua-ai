from datetime import datetime, timedelta, timezone
import math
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
    SubmitFSRSReviewRequest,
    SubmitFSRSReviewResponse,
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
