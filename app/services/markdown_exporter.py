from pathlib import Path
import re

from app.services.section_renderer import (
    render_callout,
    render_section,
)


QUESTION_TYPE_ORDER = [
    "mcq",
    "true_false",
    "fill_blank",
    "short_answer",
]

QUESTION_TYPE_LABELS = {
    "mcq": "Multiple Choice Questions",
    "true_false": "True or False",
    "fill_blank": "Fill in the Blanks",
    "short_answer": "Short Answer Questions",
}

OPTION_LABELS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

ANSWER_PREAMBLE_RE = re.compile(
    r"^Here is .*answer.*$",
    re.IGNORECASE,
)


def _clean_text(
    value,
    fallback: str = "",
) -> str:

    text = (
        str(value).strip()
        if value is not None
        else ""
    )

    return text or fallback


def _clean_answer_text(
    answer,
) -> str:

    answer_text = _clean_text(
        answer,
        "No answer available.",
    )

    cleaned_lines = []

    for line in answer_text.splitlines():

        stripped_line = line.strip()

        if ANSWER_PREAMBLE_RE.match(
            stripped_line
        ):
            continue

        for prefix in (
            "**Answer:**",
            "Answer:",
        ):

            if stripped_line.startswith(prefix):

                stripped_line = (
                    stripped_line[len(prefix):]
                    .strip()
                )

                break

        cleaned_lines.append(
            stripped_line
        )

    cleaned_answer = "\n".join(
        cleaned_lines
    ).strip()

    return (
        cleaned_answer
        or "No answer available."
    )


def _append_answer(
    lines: list[str],
    answer,
) -> None:

    answer_text = _clean_answer_text(
        answer
    )

    answer_lines = (
        answer_text.splitlines()
        or ["No answer available."]
    )

    lines.append("")

    lines.append(
        f"> **Answer:** {answer_lines[0]}"
    )

    for line in answer_lines[1:]:

        if line.strip():

            lines.append(
                f"> {line}"
            )

        else:

            lines.append(">")


    lines.append("")


def _append_page_break(
    lines: list[str],
) -> None:

    lines.append("")
    lines.append("---")
    lines.append("")


def _append_cover_page(
    lines: list[str],
    chapter,
) -> None:

    lines.append(
        f"# {chapter.title}"
    )

    lines.append("")

    lines.append(
        "> ### Simplified Learning Edition"
    )

    lines.append(">")

    lines.append(
        f"> **Subject:** {chapter.subject}"
    )

    lines.append(
        f"> **Grade:** {chapter.grade}"
    )

    lines.append(">")

    lines.append(
        "> Created for easier reading and revision."
    )

    lines.append("")


def _append_learning_objectives(
    lines: list[str],
    chapter,
) -> None:

    if not (
        chapter.learning_objectives
    ):
        return

    _append_page_break(lines)

    lines.append(
        "## Learning Objectives"
    )

    lines.append("")

    for objective in (
        chapter.learning_objectives
    ):

        lines.append(
            f"- {objective}"
        )

    lines.append("")


def _append_simplified_chapter(
    lines: list[str],
    chapter,
) -> None:

    _append_page_break(lines)

    lines.append(
        "## Simplified Chapter"
    )

    lines.append("")

    for section in chapter.sections:

        if (
            hasattr(
                section,
                "section_type",
            )
            and section.section_type
            != "content"
        ):
            continue

        rendered_section = (
            render_section(
                section,
                heading_level=3,
            )
        )

        lines.append(
            rendered_section
        )

        lines.append("")


def _collect_chapter_takeaways(
    chapter,
    max_items: int = 5,
) -> list[str]:

    takeaways = []

    seen = set()

    for section in chapter.sections:

        for point in (
            section.summary
        ):

            cleaned_point = (
                _clean_text(point)
                .lstrip("-")
                .strip()
            )

            marker = (
                cleaned_point.lower()
            )

            if (
                cleaned_point
                and marker not in seen
            ):

                seen.add(marker)

                takeaways.append(
                    cleaned_point
                )

            if (
                len(takeaways)
                >= max_items
            ):
                return takeaways

    for objective in (
        chapter.learning_objectives
    ):

        cleaned_objective = (
            _clean_text(objective)
        )

        marker = (
            cleaned_objective.lower()
        )

        if (
            cleaned_objective
            and marker not in seen
        ):

            seen.add(marker)

            takeaways.append(
                cleaned_objective
            )

        if (
            len(takeaways)
            >= max_items
        ):
            break

    return takeaways


def _append_chapter_at_a_glance(
    lines: list[str],
    chapter,
) -> None:

    takeaways = (
        _collect_chapter_takeaways(
            chapter
        )
    )

    if not takeaways:
        return

    _append_page_break(lines)

    lines.append(
        "## Chapter at a Glance"
    )

    lines.append("")

    for takeaway in takeaways:

        lines.append(
            f"- {takeaway}"
        )

    lines.append("")


def _append_ncert_questions(
    lines: list[str],
    ncert_questions: list[dict],
) -> None:

    _append_page_break(lines)

    lines.append(
        "## NCERT Questions and Answers"
    )

    lines.append("")

    if not ncert_questions:

        lines.append(
            "No NCERT questions available."
        )

        return

    for index, item in enumerate(
        ncert_questions,
        start=1,
    ):

        lines.append(
            f"### Question {index}"
        )

        lines.append("")

        lines.append(
            _clean_text(
                item.get(
                    "question"
                )
            )
        )

        _append_answer(
            lines,
            item.get("answer"),
        )


def _group_generated_questions(
    generated_questions: list[dict],
) -> dict[str, list[dict]]:

    grouped_questions = {}

    for question in (
        generated_questions
    ):

        question_type = (
            _clean_text(
                question.get("type"),
                "other",
            )
        )

        grouped_questions.setdefault(
            question_type,
            [],
        ).append(question)

    return grouped_questions


def _ordered_question_types(
    grouped_questions: dict[
        str,
        list[dict],
    ],
) -> list[str]:

    ordered_types = [
        question_type
        for question_type
        in QUESTION_TYPE_ORDER
        if question_type
        in grouped_questions
    ]

    extra_types = sorted(
        question_type
        for question_type
        in grouped_questions
        if question_type
        not in QUESTION_TYPE_ORDER
    )

    return (
        ordered_types
        + extra_types
    )


def _append_options(
    lines: list[str],
    options: list,
) -> None:

    for index, option in enumerate(
        options
    ):

        option_label = (
            OPTION_LABELS[index]
            if index
            < len(OPTION_LABELS)
            else str(index + 1)
        )

        lines.append(
            (
                f"- **{option_label}.** "
                f"{_clean_text(option)}"
            )
        )

    lines.append("")


def _append_generated_questions(
    lines: list[str],
    generated_questions: list[dict],
) -> None:

    _append_page_break(lines)

    lines.append(
        "## Additional Practice Questions"
    )

    lines.append("")

    if not generated_questions:

        lines.append(
            "No generated questions available."
        )

        return

    grouped_questions = (
        _group_generated_questions(
            generated_questions
        )
    )

    for question_type in (
        _ordered_question_types(
            grouped_questions
        )
    ):

        lines.append(
            (
                "## "
                f"{QUESTION_TYPE_LABELS.get(question_type, question_type.replace('_', ' ').title())}"
            )
        )

        lines.append("")

        for index, question in enumerate(
            grouped_questions[
                question_type
            ],
            start=1,
        ):

            lines.append(
                (
                    f"### {index}. "
                    f"{_clean_text(question.get('question'))}"
                )
            )

            lines.append("")

            if question.get("options"):

                _append_options(
                    lines,
                    question["options"],
                )

            _append_answer(
                lines,
                question.get("answer"),
            )


def _append_glossary(
    lines: list[str],
    glossary: list[dict],
) -> None:

    _append_page_break(lines)

    lines.append(
        "## Glossary"
    )

    lines.append("")

    if not glossary:

        lines.append(
            "No glossary available."
        )

        return

    for item in glossary:

        term = item.get(
            "term",
            "Unknown Term",
        )

        definition = item.get(
            "definition",
            "No definition available.",
        )

        lines.append(
            (
                f"- **{term}** → "
                f"{definition}"
            )
        )

    lines.append("")


def export_to_markdown(
    output_path: str,
    state: dict,
):
    """
    Export processed chapter
    to polished markdown.
    """

    chapter = state.get(
        "chapter"
    )

    if chapter is None:

        print(
            "\nERROR: No chapter data available."
        )

        print(
            "Workflow likely failed earlier."
        )

        return

    glossary = (
        state.get("glossary")
        or []
    )

    ncert_questions = (
        state.get("ncert_questions")
        or []
    )

    generated_questions = (
        state.get(
            "generated_questions"
        )
        or []
    )

    lines = []

    _append_cover_page(
        lines,
        chapter,
    )

    _append_learning_objectives(
        lines,
        chapter,
    )

    _append_simplified_chapter(
        lines,
        chapter,
    )

    _append_chapter_at_a_glance(
        lines,
        chapter,
    )

    _append_ncert_questions(
        lines,
        ncert_questions,
    )

    _append_generated_questions(
        lines,
        generated_questions,
    )

    _append_glossary(
        lines,
        glossary,
    )

    output_file = Path(
        output_path
    )

    output_file.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(
        f"\nMarkdown exported to:\n{output_file}"
    )