import json
import logging
from pathlib import Path
import sys
import uuid

from sqlalchemy import func, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import utc_now
from app.models.vocabulary import Vocabulary

logger = logging.getLogger(__name__)

def _resolve_hsk_data_file() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bundled = Path(sys._MEIPASS) / "app" / "seeds" / "data" / "hsk_all_levels_vi.json"
        if bundled.exists():
            return bundled
    return Path(__file__).resolve().parent / "data" / "hsk_all_levels_vi.json"


HSK_DATA_FILE = _resolve_hsk_data_file()


async def import_complete_hsk_vocabulary(db: AsyncSession) -> int:
    """
    Idempotently bulk-import all 12,275 official HSK 2.0 (1–6) & HSK 3.0 (1–9)
    vocabulary entries with Vietnamese meanings, examples & Sino-Vietnamese readings.
    Returns the number of newly inserted rows.
    """
    if not HSK_DATA_FILE.exists():
        logger.warning("HSK dataset not found at %s; skipping bulk import.", HSK_DATA_FILE)
        return 0

    zh_count = (
        await db.execute(
            select(func.count(Vocabulary.id)).where(Vocabulary.language_code == "zh")
        )
    ).scalar_one()
    if zh_count >= 10000:
        return 0

    existing_terms = set(
        (
            await db.execute(
                select(Vocabulary.term).where(Vocabulary.language_code == "zh")
            )
        )
        .scalars()
        .all()
    )

    raw_items: list[dict] = json.loads(HSK_DATA_FILE.read_text(encoding="utf-8"))
    now = utc_now()
    rows_to_insert: list[dict] = []

    for item in raw_items:
        term = str(item.get("term") or "").strip()
        if not term or term in existing_terms:
            continue
        existing_terms.add(term)
        rows_to_insert.append(
            {
                "id": uuid.uuid4(),
                "language_code": "zh",
                "term": term[:150],
                "phonetic": str(item.get("phonetic") or "")[:150],
                "sino_vietnamese": (
                    str(item["sino_vietnamese"])[:150]
                    if item.get("sino_vietnamese")
                    else None
                ),
                "part_of_speech": str(item.get("part_of_speech") or "Từ vựng")[:50],
                "meaning_vi": str(item.get("meaning_vi") or term),
                "meaning_en": str(item.get("meaning_en") or ""),
                "example_target": str(item.get("example_target") or ""),
                "example_phonetic": str(item.get("example_phonetic") or ""),
                "example_vi": str(item.get("example_vi") or ""),
                "audio_url": None,
                "level_tag": str(item.get("level_tag") or "HSK3-L1")[:40],
                "hsk2_level_tag": (
                    str(item["hsk2_level_tag"])[:40]
                    if item.get("hsk2_level_tag")
                    else None
                ),
                "metadata_json": item.get("metadata_json") or {},
                "created_at": now,
                "updated_at": now,
            }
        )

    if not rows_to_insert:
        return 0

    batch_size = 500
    for idx in range(0, len(rows_to_insert), batch_size):
        batch = rows_to_insert[idx : idx + batch_size]
        await db.execute(insert(Vocabulary), batch)
        if (idx // batch_size + 1) % 4 == 0:
            await db.commit()

    await db.commit()
    logger.info(
        "Bulk-imported %d official HSK 2.0/3.0 vocabulary items into database.",
        len(rows_to_insert),
    )
    return len(rows_to_insert)
