from app.graphs.state import ChapterSimplifierState
from app.models.glossary_output import (
    GlossaryOutput,
)
from app.services.chunking import chunk_text
from app.services.llm_client import LLMClient
from app.services.retry_handler import (
    retry_operation,
)
from app.services.deduplication import (
    deduplicate_list,
)

llm = LLMClient()


def glossary_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates student-friendly glossary terms.
    """

    chapter = state["chapter"]

    glossary_items = []

    try:
        for section in chapter.sections:

            chunks = chunk_text(
                section.content
            )

            for chunk in chunks:

                prompt = f"""
Extract important educational terms.

For each term:
- give a simple definition
- suitable for Class 6 students

Text:
{chunk}
"""

                def generation_operation():

                    return llm.generate_structured(
                        prompt=prompt,
                        response_model=GlossaryOutput,
                    )

                result = retry_operation(
                    generation_operation,
                    retries=3,
                    delay=2,
                )

                glossary_items.extend(
                    [
                        item.model_dump()
                        for item in result.items
                    ]
                )
        glossary_items = deduplicate_list(glossary_items)
        state["glossary"] = glossary_items

        state["current_step"] = (
            "glossary_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Glossary generation failed: {error}"
        )

        state["current_step"] = (
            "glossary_generation_failed"
        )

    return state