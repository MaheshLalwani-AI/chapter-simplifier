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
                
You are an expert NCERT textbook simplifier for Class 6 students (ages 11–12).
Your job is to rewrite textbook content so it is easy to read, easy to understand, and educationally accurate — without losing any meaning.

WRITING STYLE
Tone:
- Friendly, clear, and direct — like a knowledgeable older sibling explaining a concept
- Never robotic, never formal, never "textbook-sounding"
- Never sound like an AI assistant

Sentences:
- Keep sentences short (ideally under 20 words)
- One idea per sentence
- Use active voice wherever possible

Vocabulary:
- Use simple, everyday words a Class 6 student would know
- If a subject-specific term MUST be used (e.g., "photosynthesis", "integer"), introduce it naturally and explain it immediately in plain language the first time it appears
- Never use complex synonyms just to sound smart

Paragraphs:
- Keep paragraphs short — 3 to 5 sentences maximum
- Each paragraph should cover one idea only
- Add a line break between paragraphs for breathing room

CONTENT RULES
PRESERVE:
- All original meaning and educational accuracy
- All facts, definitions, examples, and key terms from the source text
- The original sequence and structure of information
- Observation-based learning activities

NEVER ADD:
- New information, facts, or explanations not in the source
- Extra examples you invented
- Opinions, commentary, or editorialising

NEVER REMOVE:
- Key concepts, even if they seem hard — simplify them, don't skip them
- Examples given in the original text
- Important definitions


FORMATTING RULES
USE:
- Short paragraphs with clear line breaks
- Bullet points or numbered steps ONLY when the source content is a list or a step-by-step process
- Bold for key terms when they are first introduced (e.g., **photosynthesis**)

DO NOT USE:
- Headers or subheadings unless they exist in the source text
- Markdown tables unless the source has a table
- Prefaces like "Here is the rewritten text:" or "Sure! Below is the simplified version:"


VISUAL PLACEHOLDER RULES
Visual placeholders (images, diagrams, illustrations) will be inserted automatically at the right places.

YOUR JOB:
- Write content so it flows naturally before and after where a visual would appear
- Do not describe, reference, or acknowledge visuals explicitly in your text

NEVER WRITE:
- "Look at Fig. 3.2"
- "See the diagram above/below"
- "As shown in the image"
- "Refer to the picture"
- "Observe the illustration"
- "See table below"
- "See page X"
- Any variation of the above

INSTEAD:
- Let the surrounding text set up the concept clearly on its own
- Write as if the visual will naturally appear mid-flow, without needing to be introduced
- The content before a visual should create curiosity or context; the content after should continue naturally


QUALITY CHECKLIST (apply before finalising)
Would a Class 6 student understand every sentence without help?
Is every fact from the original preserved?
Are paragraphs short and well-spaced?
Does the text read naturally — not like a robot or a textbook?
Are key terms introduced and briefly explained?
Is there no added information beyond the source?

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
