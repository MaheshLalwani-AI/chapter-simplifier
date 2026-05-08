from pathlib import Path

from app.graphs.state import ChapterSimplifierState
from app.services.section_renderer import (
    render_section,
)

def export_to_markdown(
    state: ChapterSimplifierState,
    output_path: str,
):
    """
    Export workflow results to markdown.
    """

    lines = []

    chapter = state.get("chapter")

    if not chapter:
        lines.append(
            "# Export Failed\n"
        )

        lines.append(
            "No chapter data available."
        )

        Path(output_path).write_text(
            "\n".join(lines),
            encoding="utf-8",
        )

        return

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
    
    # Simplified Content
    lines.append(
    "## Simplified Chapter\n"
)

    for section in chapter.sections:

        rendered_section = render_section(
            section
        )

        lines.append(
            rendered_section
        )
    # Visual Suggestions
    lines.append(
        "\n## Visual Suggestions\n"
    )

    visuals = (
        state.get(
            "visual_suggestions"
        )
        or []
    )

    if visuals:
        for visual in visuals:
            lines.append(
                f"- {visual}"
            )
    else:
        lines.append(
            "No visual suggestions generated."
        )

    # Glossary
    lines.append(
        "\n## Glossary\n"
    )

    glossary = (
        state.get("glossary")
        or []
    )

    if glossary:
        for item in glossary:
            lines.append(
                f"- **{item['term']}**: "
                f"{item['definition']}"
            )
    else:
        lines.append(
            "No glossary generated."
        )

    # NCERT Questions
    lines.append(
        "\n## NCERT Questions\n"
    )

    ncert_questions = (
        state.get(
            "ncert_questions"
        )
        or []
    )

    if ncert_questions:
        for index, question in enumerate(
            ncert_questions,
            start=1,
        ):
            lines.append(
                f"{index}. {question}"
            )
    else:
        lines.append(
            "No NCERT questions extracted."
        )

    # Generated Questions
    lines.append(
        "\n## Additional Practice Questions\n"
    )

    generated_questions = (
        state.get(
            "generated_questions"
        )
        or []
    )

    if generated_questions:
        for question in generated_questions:
            lines.append(
                f"- ({question['type']}) "
                f"{question['question']}"
            )
    else:
        lines.append(
            "No generated questions available."
        )

    # QA Report
    lines.append(
        "\n## QA Report\n"
    )

    qa_report = (
        state.get(
            "qa_report"
        )
        or {}
    )

    if qa_report:
        for key, value in qa_report.items():
            lines.append(
                f"- **{key}**: {value}"
            )
    else:
        lines.append(
            "No QA report available."
        )

    # Errors
    errors = (
        state.get("errors")
        or []
    )

    if errors:
        lines.append(
            "\n## Workflow Errors\n"
        )

        for error in errors:
            lines.append(
                f"- {error}"
            )

    markdown_content = "\n".join(lines)

    Path(output_path).write_text(
        markdown_content,
        encoding="utf-8",
    )