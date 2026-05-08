from app.graphs.state import ChapterSimplifierState
from app.services.chunking import chunk_text
from app.services.llm_client import LLMClient


llm = LLMClient()


def simplifier_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Simplifies chapter sections chunk-by-chunk.
    """

    chapter = state["chapter"]

    simplified_sections = []

    try:
        for section in chapter.sections:

            chunks = chunk_text(
                section.content
            )

            simplified_chunks = []

            for chunk in chunks:

                prompt = f"""
You are an expert middle-school educational content simplifier.

Your task:
- simplify the text for Class 6 students
- preserve meaning
- preserve factual correctness
- use short sentences
- explain clearly

IMPORTANT:
- do not remove key concepts
- do not hallucinate
- preserve educational flow

Text:
{chunk}
"""

                simplified_text = llm.generate(
                    prompt=prompt,
                    temperature=0.2,
                )

                simplified_chunks.append(
                    simplified_text
                )

            final_section = (
                f"# {section.heading}\n\n"
                + "\n\n".join(
                    simplified_chunks
                )
            )

            simplified_sections.append(
                final_section
            )

        state["simplified_content"] = (
            "\n\n".join(
                simplified_sections
            )
        )

        state["current_step"] = (
            "simplification_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "simplification_failed"
        )

    return state