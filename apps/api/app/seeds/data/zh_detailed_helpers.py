"""Shared assertion-verified builders for the Detailed HSK Standard Course Roadmap (+60 lessons)."""

from typing import Any


def make_lesson(
    *,
    slug: str,
    title: str,
    summary: str,
    lesson_type: str = "grammar",
    estimated_minutes: int = 18,
    xp_reward: int = 85,
    skill_tags: list[str],
    grammar_title: str,
    grammar_rules: list[dict[str, Any]],
    dialogue_title: str,
    dialogue_lines: list[tuple[str, str, str, str]],
    questions: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a complete textbook-grade Lesson spec with grammar rules, clickable dialogue, and 5 varied exercises."""
    assert len(grammar_rules) >= 1, f"{slug}: needs at least 1 grammar rule"
    assert len(dialogue_lines) >= 3, f"{slug}: needs at least 3 dialogue turns"
    assert len(questions) >= 4, f"{slug}: needs at least 4 questions"

    contents = [
        {
            "title": grammar_title,
            "content_type": "grammar",
            "body_json": {
                "rules": grammar_rules,
            },
        },
        {
            "title": dialogue_title,
            "content_type": "dialogue",
            "body_json": {
                "lines": [
                    {
                        "speaker": spk,
                        "text": txt,
                        "phonetic": py,
                        "vi": vi,
                    }
                    for spk, txt, py, vi in dialogue_lines
                ]
            },
        },
    ]

    return {
        "slug": slug,
        "title": title,
        "summary": summary,
        "lesson_type": lesson_type,
        "estimated_minutes": estimated_minutes,
        "xp_reward": xp_reward,
        "is_gatekeeper": False,
        "skill_tags": skill_tags,
        "skill_focus": lesson_type if lesson_type in ("speaking", "listening", "reading", "writing", "vocabulary") else "grammar",
        "exercise_title": f"Luyện tập chuyên sâu: {title}",
        "exercise_instr": (
            f"Hoàn thành {len(questions)} câu vận dụng (Điền công thức, Sửa lỗi, Nghe hiểu & Xếp câu 连词成句) "
            "— đạt >= 80% để mở khóa bài tiếp theo."
        ),
        "contents": contents,
        "questions": questions,
    }


def rule(
    heading: str,
    formula: str,
    explanation_vi: str,
    examples: list[str],
) -> dict[str, Any]:
    return {
        "heading": heading,
        "formula": formula,
        "explanation_vi": explanation_vi,
        "examples": examples,
    }


def q_fb(
    pattern: str,
    skill_tag: str,
    question: str,
    template: str,
    options: list[str],
    answer: str,
    explanation: str,
) -> dict[str, Any]:
    assert answer in options, f"{pattern}: {answer!r} not in {options!r}"
    return {
        "question_type": "fill_blank",
        "skill_tag": skill_tag,
        "prompt_json": {
            "exercise_subtype": "fill_blank",
            "grammar_pattern": pattern,
            "question": question,
            "sentence_template": template,
            "options": options,
        },
        "answer_schema_json": {
            "correct_answer": answer,
            "explanation_vi": explanation,
            "mistake_type": "grammar",
        },
    }


def q_mc(
    pattern: str,
    skill_tag: str,
    question: str,
    options: list[str],
    answer: str,
    explanation: str,
    *,
    subtype: str = "grammar_usage",
    audio_text: str = "",
) -> dict[str, Any]:
    assert answer in options, f"{pattern}: {answer!r} not in {options!r}"
    pj: dict[str, Any] = {
        "exercise_subtype": subtype,
        "grammar_pattern": pattern,
        "question": question,
        "options": options,
    }
    if audio_text:
        pj["audio_text"] = audio_text
    return {
        "question_type": "multiple_choice",
        "skill_tag": skill_tag,
        "prompt_json": pj,
        "answer_schema_json": {
            "correct_answer": answer,
            "explanation_vi": explanation,
            "mistake_type": "grammar",
        },
    }


def q_ro(
    pattern: str,
    skill_tag: str,
    meaning_vi: str,
    word_bank: list[str],
    correct_chunks: list[str],
    ending_punct: str,
    explanation: str,
    pinyin_hint: str = "",
) -> dict[str, Any]:
    assert sorted(word_bank) == sorted(correct_chunks), (
        f"{pattern}: word_bank {word_bank!r} != correct_chunks {correct_chunks!r}"
    )
    correct_sentence = "".join(correct_chunks)
    pj: dict[str, Any] = {
        "exercise_subtype": "sentence_reorder",
        "grammar_pattern": pattern,
        "question": f"Sắp xếp các mảnh từ thành câu đúng ({meaning_vi}):",
        "word_bank": word_bank,
        "ending_punct": ending_punct,
    }
    if pinyin_hint:
        pj["pinyin_hint"] = pinyin_hint
    return {
        "question_type": "sentence_reorder",
        "skill_tag": skill_tag,
        "prompt_json": pj,
        "answer_schema_json": {
            "correct_answer": correct_sentence,
            "acceptable_answers": [correct_sentence, f"{correct_sentence}{ending_punct}"],
            "explanation_vi": explanation,
            "mistake_type": "word_order",
        },
    }
