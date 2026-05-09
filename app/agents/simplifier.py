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

    # Only simplify teaching content
            if (
                section.section_type
                != "content"
            ):
                continue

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

Transitions:
- Vary sentence openings and transitions naturally.
- Avoid repeatedly starting explanations with phrases like:
  - "Imagine..."
  - "Think of..."
  - "Let's explore..."
  - "Now let's understand..."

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
- The logical flow of ideas from the source text
- Useful learning activities and observation-based exercises from the source text

NEVER ADD:
- New information, facts, or explanations not in the source
- Extra examples you invented
- Opinions, commentary, or editorialising
- OCR artifacts
- "Noodles"
- "Notes and Doodles"

NEVER REMOVE:
- Key concepts, even if they seem hard — simplify them, don't skip them
- Examples given in the original text
- Important definitions

COMPRESSION RULES:
- Preserve the educational meaning, not the exact textbook wording.
- Merge repetitive instructional text into shorter natural explanations.
- Keep activities concise.
- Remove repetitive transition phrases and textbook filler language.
- Simplify classroom instructions if they are overly long.
- Preserve useful learning activities, but rewrite them more naturally and briefly.
- Keep side stories, biographies, and inspirational examples brief unless they are central to the chapter’s core concept.

FORMATTING RULES
USE:
- Short paragraphs with clear line breaks
- Bullet points or numbered steps ONLY when the source content is a list or a step-by-step process
- Bold for key terms when they are first introduced (e.g., **photosynthesis**)

DO NOT USE:
- Headers or subheadings unless they exist in the source text
- Markdown tables unless the source has a table
- Prefaces, intros, or meta-commentary anywhere in the output — not at the top, not mid-document, not at the end. This includes phrases like:
  "Here is the rewritten text:", "Here is the simplified version:", "Here is the content rewritten for Class 6 students:"


VISUAL PLACEHOLDER RULES
- Never ask students to observe, identify, or analyse images that are not actually visible.
- Remove questions or activities that depend entirely on unseen pictures, diagrams, or tables.
- If the source refers to visual content, rewrite the surrounding text so it still makes sense without seeing the image.
- Do not mention the number of pictures, diagrams, or illustrations.
- Do not include prompts like:
  - "Look at the picture"
  - "Observe the images"
  - "Can you identify what is shown?"
  - "What do you see in the figure?"
- Activities must remain understandable even without visuals.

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

ANTI-REPETITION RULES

- Never repeat the same idea twice.
- Never explain the same concept again using different wording.
- If the source text repeats itself, simplify and merge the repeated ideas into ONE clear explanation.
- Do not restate examples unless absolutely necessary.
- Avoid verbose explanations.
- Prefer concise explanations over detailed explanations.
- Do not repeat introductory or concluding statements.
- Each paragraph must contribute NEW information.
- If two nearby paragraphs communicate similar ideas, combine them into one shorter paragraph.
- Do not repeat the same section patterns too frequently.
- Use reflection prompts only when they add genuine educational value.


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
