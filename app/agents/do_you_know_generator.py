from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient
from app.services.deduplication import (
    deduplicate_list,
)

llm = LLMClient()


def do_you_know_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates curiosity-driven
    educational enrichment facts.
    """

    chapter = state["chapter"]

    try:
        for section in chapter.sections:

            prompt = f"""
You are an educational enrichment writer.

Generate 2 short "Do You Know?"
facts for Class 6 students.

The facts should:
- be interesting
- be educational
- connect directly to the topic
- be factually correct
- be concise

Return ONLY plain text facts,
one per line.

Section:
{section.content}
"""

            response = llm.generate(
                prompt=prompt,
                temperature=0.3,
            )

            facts = [
                line.strip("- ").strip()
                for line in response.splitlines()
                if line.strip()
            ]

            section.do_you_know = (deduplicate_list(facts)[:2])

        state["chapter"] = chapter

        state["current_step"] = (
            "do_you_know_generation_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "do_you_know_generation_failed"
        )

    return state