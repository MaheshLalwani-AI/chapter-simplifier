from app.graphs.state import ChapterSimplifierState
from app.models.glossary_output import (
    GlossaryOutput,
)
from app.services.deduplication import (
    deduplicate_list,
)
from app.services.llm_client import LLMClient
from app.services.retry_handler import (
    retry_operation,
)


llm = LLMClient()


def glossary_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates concise educational glossary.
    """

    chapter = state["chapter"]

    glossary_items = []

    try:
        for section in chapter.sections:

            prompt = f"""
Extract ONLY 3 to 5 difficult,
domain-specific educational terms.

DO NOT include:
- simple everyday words
- obvious Grade 6 vocabulary
- basic words like:
  rule, people, citizen, society

Only include terms that genuinely
need explanation.

Keep definitions concise.

Section:
{section.content}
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

        glossary_items = deduplicate_list(
            glossary_items
        )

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