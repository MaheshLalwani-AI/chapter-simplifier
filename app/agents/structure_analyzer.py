from app.graphs.state import (
    ChapterSimplifierState,
)

from app.models.chapter import (
    Chapter,
    Section,
)

from app.models.structure_output import (
    StructureAnalyzerOutput,
)

from app.services.llm_client import (
    LLMClient,
)


llm = LLMClient()


def structure_analyzer_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    AI-powered chapter structure analyzer.
    """

    raw_text = state["raw_text"]

    prompt = f"""
Analyze the following school chapter text.

Extract:
- chapter title
- subject
- grade
- sections

For each section, identify:
- heading
- content
- section_type

Possible section_type values:
- content
- exercise
- activity
- review
- summary

Guidelines:
- Main teaching explanations should be marked as "content"
- End-of-chapter questions should be marked as "exercise"
- Reflection prompts or projects should be marked as "activity"
- Recap/revision portions should be marked as "summary"
- Test-yourself or review blocks should be marked as "review"

Chapter Text:
----------------
{raw_text}
"""

    try:

        structured_output = (
            llm.generate_structured(
                prompt=prompt,
                response_model=StructureAnalyzerOutput,
            )
        )

        sections = [

            Section(
                heading=section.heading,
                content=section.content,
                concepts=[],
                section_type=section.section_type,
            )

            for section in structured_output.sections
        ]

        chapter = Chapter(
            title=structured_output.title,
            subject=structured_output.subject,
            grade=structured_output.grade,
            sections=sections,
        )

        state["chapter"] = chapter

        state["current_step"] = (
            "structure_analysis_completed"
        )

    except Exception as error:

        state["errors"] = [str(error)]

        state["current_step"] = (
            "structure_analysis_failed"
        )

    return state