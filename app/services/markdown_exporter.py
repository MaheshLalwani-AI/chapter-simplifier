from pathlib import Path

from app.services.section_renderer import (
    render_section,
)


def export_to_markdown(
    output_path: str,
    state: dict,
):
    """
    Export processed chapter to markdown.
    """

    chapter = state.get("chapter")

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
        state.get("generated_questions")
        or []
    )

    lines = []

    # Title
    lines.append(
        f"# {chapter.title}\n"
    )

    lines.append(
        f"**Subject:** {chapter.subject}"
    )

    lines.append(
        f"**Grade:** {chapter.grade}\n"
    )

    # Learning Objectives
    if chapter.learning_objectives:

        lines.append(
            "\n## Learning Objectives\n"
        )

        for objective in (
            chapter.learning_objectives
        ):
            lines.append(
                f"- {objective}"
            )

    # Main Content
    lines.append(
        "\n## Simplified Chapter\n"
    )

    for section in chapter.sections:

        rendered_section = render_section(
            section
        )

        lines.append(
            rendered_section
        )

    # Glossary
    lines.append(
        "\n## Glossary\n"
    )

    if glossary:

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
                f"- **{term}**: "
                f"{definition}"
            )

    else:

        lines.append(
            "No glossary available."
        )

    # NCERT Questions
    lines.append(
        "\n## NCERT Questions\n"
    )

    if ncert_questions:

        for index, item in enumerate(
            ncert_questions,
            start=1,
        ):

            lines.append(
                f"{index}. "
                f"{item['question']}"
            )

            lines.append(
                f"   Answer: "
                f"{item['answer']}"
            )

    else:

        lines.append(
            "No NCERT questions available."
        )

    # Additional Practice Questions
    lines.append(
        "\n## Additional Practice Questions\n"
    )

    if generated_questions:

        for question in (
            generated_questions
        ):

            lines.append(
                f"\n### "
                f"{question['type'].replace('_', ' ').title()}"
            )

            lines.append(
                question["question"]
            )

            if question.get("options"):

                for option in (
                    question["options"]
                ):
                    lines.append(
                        f"- {option}"
                    )

            lines.append(
                f"Answer: "
                f"{question['answer']}"
            )

    else:

        lines.append(
            "No generated questions available."
        )

    # Write markdown file
    output_file = Path(
        output_path
    )

    output_file.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(
        f"\nMarkdown exported to:"
        f"\n{output_file}"
    )