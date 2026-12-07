import gzip
import json
import logging
from pathlib import Path
import sys
import uuid

from sqlalchemy import func, insert, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import utc_now
from app.models.vocabulary import Vocabulary

logger = logging.getLogger(__name__)


def _resolve_seeds_data_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bundled = Path(sys._MEIPASS) / "app" / "seeds" / "data"
        if bundled.is_dir():
            return bundled
    return Path(__file__).resolve().parent / "data"


SEEDS_DATA_DIR = _resolve_seeds_data_dir()


def _resolve_dataset_file(base_name: str) -> Path | None:
    """Prefer gzip-compressed .json.gz (4x lighter for Git/Cloud) with fallback to .json."""
    gz_path = SEEDS_DATA_DIR / f"{base_name}.gz"
    if gz_path.exists():
        return gz_path
    plain_path = SEEDS_DATA_DIR / base_name
    if plain_path.exists():
        return plain_path
    return None


def _read_json_list(path: Path) -> list[dict]:
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    return json.loads(path.read_text(encoding="utf-8"))


def _load_merged_zh_dataset() -> list[dict]:
    """Load base HSK 1–9 dataset merged with curated Chengyu/BCT/Spoken/Measure Word packs."""
    by_term: dict[str, dict] = {}
    ordered_terms: list[str] = []

    hsk_file = _resolve_dataset_file("hsk_all_levels_vi.json")
    if hsk_file is not None:
        raw_base = _read_json_list(hsk_file)
        for item in raw_base:
            term = str(item.get("term") or "").strip()
            if not term or term in by_term:
                continue
            by_term[term] = item
            ordered_terms.append(term)

    packs_file = _resolve_dataset_file("zh_enriched_packs_vi.json")
    if packs_file is not None:
        raw_packs = _read_json_list(packs_file)
        for p_item in raw_packs:
            term = str(p_item.get("term") or "").strip()
            if not term:
                continue
            if term in by_term:
                base = by_term[term]
                base_meta = dict(base.get("metadata_json") or {})
                pack_meta = dict(p_item.get("metadata_json") or {})
                base_meta.update(pack_meta)
                base["metadata_json"] = base_meta
                if p_item.get("sino_vietnamese"):
                    base["sino_vietnamese"] = p_item["sino_vietnamese"]
                if p_item.get("example_target") and (
                    not base.get("example_target")
                    or str(base.get("example_vi") or "").startswith("[EN]")
                ):
                    base["example_target"] = p_item["example_target"]
                    base["example_phonetic"] = p_item.get("example_phonetic") or ""
                    base["example_vi"] = p_item.get("example_vi") or ""
            else:
                by_term[term] = p_item
                ordered_terms.append(term)

    return [by_term[t] for t in ordered_terms]


async def import_complete_hsk_vocabulary(db: AsyncSession) -> int:
    """
    Idempotently bulk-import & enrich all 12,400+ official HSK 2.0 (1–6), HSK 3.0 (1–9),
    and curated Chengyu / BCT / Spoken / Measure Word vocabulary entries with
    Pinyin-disambiguated Sino-Vietnamese readings, MakeMeAHanzi stroke metadata & examples.
    Uses chunked bulk INSERT / UPDATE optimized for remote Neon PostgreSQL latency.
    """
    if _resolve_dataset_file("hsk_all_levels_vi.json") is None:
        logger.warning("HSK dataset not found in %s; skipping bulk import.", SEEDS_DATA_DIR)
        return 0

    # Fast startup check: if DB already has all words + Hán-Việt + enriched pack marker, skip heavy scan
    zh_count = (
        await db.execute(
            select(func.count(Vocabulary.id)).where(Vocabulary.language_code == "zh")
        )
    ).scalar_one()
    missing_sv_count = (
        await db.execute(
            select(func.count(Vocabulary.id)).where(
                Vocabulary.language_code == "zh",
                or_(Vocabulary.sino_vietnamese.is_(None), Vocabulary.sino_vietnamese == ""),
            )
        )
    ).scalar_one()
    pack_marker = (
        await db.execute(
            select(Vocabulary.id).where(
                Vocabulary.language_code == "zh",
                Vocabulary.term == "跨境电商",
            )
        )
    ).scalar_one_or_none()
    if zh_count >= 12350 and missing_sv_count == 0 and pack_marker is not None:
        return 0

    merged_items = _load_merged_zh_dataset()
    existing_rows = (
        await db.execute(
            select(
                Vocabulary.id,
                Vocabulary.term,
                Vocabulary.sino_vietnamese,
                Vocabulary.example_target,
                Vocabulary.example_phonetic,
                Vocabulary.example_vi,
                Vocabulary.metadata_json,
            ).where(Vocabulary.language_code == "zh")
        )
    ).all()
    existing_by_term = {row.term: row for row in existing_rows}

    now = utc_now()
    rows_to_insert: list[dict] = []
    rows_to_update: list[dict] = []

    for item in merged_items:
        term = str(item.get("term") or "").strip()
        if not term:
            continue

        if term in existing_by_term:
            cur = existing_by_term[term]
            if cur is None:
                continue

            cur_sv = cur.sino_vietnamese
            cur_ex = cur.example_target or ""
            cur_ex_py = cur.example_phonetic or ""
            cur_ex_vi = cur.example_vi or ""
            cur_meta = dict(cur.metadata_json or {})
            row_changed = False

            new_sv = (
                str(item["sino_vietnamese"])[:250]
                if item.get("sino_vietnamese")
                else None
            )
            if new_sv and not (cur_sv or "").strip():
                cur_sv = new_sv
                row_changed = True

            new_ex = str(item.get("example_target") or "")
            new_ex_py = str(item.get("example_phonetic") or "")
            new_ex_vi = str(item.get("example_vi") or "")
            if new_ex and (
                not cur_ex.strip()
                or (
                    cur_ex_vi.startswith("[EN]")
                    and new_ex_vi
                    and not new_ex_vi.startswith("[EN]")
                )
            ):
                cur_ex = new_ex
                cur_ex_py = new_ex_py
                cur_ex_vi = new_ex_vi
                row_changed = True

            new_meta = item.get("metadata_json") or {}
            for k, val in new_meta.items():
                if k not in cur_meta or (k in ("pack", "topic") and cur_meta.get(k) != val):
                    cur_meta[k] = val
                    row_changed = True

            if row_changed:
                rows_to_update.append(
                    {
                        "id": cur.id,
                        "sino_vietnamese": cur_sv,
                        "example_target": cur_ex,
                        "example_phonetic": cur_ex_py,
                        "example_vi": cur_ex_vi,
                        "metadata_json": cur_meta,
                        "updated_at": now,
                    }
                )
            continue

        existing_by_term[term] = None  # type: ignore[assignment]
        rows_to_insert.append(
            {
                "id": uuid.uuid4(),
                "language_code": "zh",
                "term": term[:250],
                "phonetic": str(item.get("phonetic") or "")[:250],
                "sino_vietnamese": (
                    str(item["sino_vietnamese"])[:250]
                    if item.get("sino_vietnamese")
                    else None
                ),
                "part_of_speech": str(item.get("part_of_speech") or "Từ vựng")[:120],
                "meaning_vi": str(item.get("meaning_vi") or term),
                "meaning_en": str(item.get("meaning_en") or ""),
                "example_target": str(item.get("example_target") or ""),
                "example_phonetic": str(item.get("example_phonetic") or ""),
                "example_vi": str(item.get("example_vi") or ""),
                "audio_url": None,
                "level_tag": str(item.get("level_tag") or "HSK3-L1")[:80],
                "hsk2_level_tag": (
                    str(item["hsk2_level_tag"])[:80]
                    if item.get("hsk2_level_tag")
                    else None
                ),
                "metadata_json": item.get("metadata_json") or {},
                "created_at": now,
                "updated_at": now,
            }
        )

    batch_size = 500
    for idx in range(0, len(rows_to_insert), batch_size):
        batch = rows_to_insert[idx : idx + batch_size]
        await db.execute(insert(Vocabulary), batch)
        if (idx // batch_size + 1) % 2 == 0:
            await db.commit()

    for idx in range(0, len(rows_to_update), batch_size):
        batch = rows_to_update[idx : idx + batch_size]
        await db.execute(update(Vocabulary), batch)
        if (idx // batch_size + 1) % 2 == 0:
            await db.commit()

    if rows_to_insert or rows_to_update:
        await db.commit()
        logger.info(
            "Vocabulary sync complete: inserted=%d new terms, enriched=%d existing HSK entries.",
            len(rows_to_insert),
            len(rows_to_update),
        )

    return len(rows_to_insert) + len(rows_to_update)
