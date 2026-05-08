from app.graphs.state import ChapterSimplifierState
from app.services.chunking import chunk_text
from app.services.llm_client import LLMClient


llm = LLMClient()


def compression_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Compresses simplified educational content
    while preserving learning quality.
    """

    simplified_content = state[
        "simplified_content"
    ]

    compressed_chunks = []

    try:
        chunks = chunk_text(
            simplified_content,
            chunk_size=3000,
            chunk_overlap=200,
        )

        for chunk in chunks:

            prompt = f"""
You are an educational editor.

Your task:
- reduce unnecessary verbosity
- preserve all important concepts
- preserve learning flow
- preserve examples ONLY if educationally useful
- improve readability for Class 6 students

IMPORTANT:
- do not remove key educational ideas
- do not oversummarize
- do not hallucinate
- keep headings and structure

Text:
{chunk}
"""

            compressed_text = llm.generate(
                prompt=prompt,
                temperature=0.1,
            )

            compressed_chunks.append(
                compressed_text
            )

        state["simplified_content"] = (
            "\n\n".join(
                compressed_chunks
            )
        )

        state["current_step"] = (
            "compression_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "compression_failed"
        )

    return state