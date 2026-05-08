from app.graphs.state import (
    ChapterSimplifierState,
)
from app.services.chunking import (
    chunk_text,
)
from app.services.llm_client import (
    LLMClient,
)
from app.services.retry_handler import (
    retry_operation,
)


llm = LLMClient()


def simplifier_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Simplifies chapter sections for Grade 6 students.
    """

    chapter = state["chapter"]

    try:
        for section in chapter.sections:

            chunks = chunk_text(
                section.content
            )

            simplified_chunks = []

            for chunk in chunks:

                prompt = f"""
You are an expert NCERT textbook simplifier.

Rewrite the text for Class 6 students.

IMPORTANT RULES:
- use short sentences
- use simple vocabulary
- break long paragraphs
- avoid academic wording
- avoid complex explanations
- preserve meaning
- preserve educational accuracy
- preserve examples
- use clean readable formatting

DO NOT:
- add new information
- sound like an AI assistant
- over-explain concepts
- mention page numbers
- mention textbook figure numbers
- mention textbook layouts
- reference missing visuals
- add prefaces like "Here is the text rewritten"
- add markdown horizontal rules
- say:
  "look at Fig."
  "see page"
  "refer above"
  "see table below"
  "observe the picture"
  "look at the image"
  "see the illustration"
  "look at the picture"
  "observe the image"


Visual placeholders will be inserted automatically.
INSTEAD:
- naturally introduce visuals
- prepare content for inline visual placeholders
- preserve observation-based learning
- do not reference visuals directly
- let the visual placeholder speak for itself

GOOD STYLE:
- small paragraphs
- clear explanations
- easy readability
- natural transitions
- standalone educational flow
- smooth visual references

Text:
{chunk}
"""

                def generation_operation():

                    return llm.generate(
                        prompt=prompt,
                        temperature=0.2,
                    )

                simplified_text = (
                    retry_operation(
                        generation_operation,
                        retries=3,
                        delay=2,
                    )
                )

                simplified_chunks.append(
                    simplified_text.strip()
                )

            section.content = "\n\n".join(
                simplified_chunks
            )

        state["chapter"] = chapter

        state["simplified_content"] = (
            "\n\n".join(
                section.content
                for section in chapter.sections
            )
        )

        state["current_step"] = (
            "simplification_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Simplification failed: {error}"
        )

        state["current_step"] = (
            "simplification_failed"
        )

    return state
