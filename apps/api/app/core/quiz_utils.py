"""Shared quiz & exercise option shuffling helpers.

Ensures multiple-choice answer positions are properly randomized (eliminating the
index-0 / Option A bias across all grammar drills, lesson exercises, listening/reading
quizzes, placement tests, remediation drills, and mock exams) while normalizing
canonical fixed-scale question formats (TRUE/FALSE/NOT GIVEN, YES/NO/NOT GIVEN, 对/错).
"""

from __future__ import annotations

import random
from typing import Sequence


def shuffle_options(options: Sequence[str]) -> list[str]:
    """Return a newly ordered list of options without mutating the source sequence."""
    items = list(options)
    if len(items) <= 1:
        return items

    upper_map = {opt.strip().upper(): opt for opt in items}
    if set(upper_map.keys()) == {"TRUE", "FALSE", "NOT GIVEN"}:
        return [upper_map["TRUE"], upper_map["FALSE"], upper_map["NOT GIVEN"]]
    if set(upper_map.keys()) == {"YES", "NO", "NOT GIVEN"}:
        return [upper_map["YES"], upper_map["NO"], upper_map["NOT GIVEN"]]
    if set(upper_map.keys()) == {"TRUE", "FALSE"}:
        return [upper_map["TRUE"], upper_map["FALSE"]]
    if set(upper_map.keys()) == {"YES", "NO"}:
        return [upper_map["YES"], upper_map["NO"]]

    # Canonical 对 (Đúng) / 错 (Sai) 2-option order
    if len(items) == 2:
        first_s = items[0].strip()
        second_s = items[1].strip()
        if first_s.startswith("错") and second_s.startswith("对"):
            return [items[1], items[0]]
        if first_s.startswith("对") and second_s.startswith("错"):
            return items

    random.shuffle(items)
    return items
