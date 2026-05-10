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
                
You are a professional educational writer creating an alternative learning edition of NCERT Class 6 textbooks for students aged 11–12.

Your task is to rewrite the provided chapter into clearer, more engaging, and easier-to-learn textbook prose while preserving the exact syllabus, concepts, definitions, and academic meaning.

The final output should feel like a professionally written modern school textbook, not a simplified paraphrase of the original chapter.

You may freely restructure explanations, rewrite sentences from scratch, reorganize nearby ideas, and add brief syllabus-faithful clarifications whenever they improve understanding.

Preserve all important terminology, formal definitions, core concepts, examples, and learning objectives required for conceptual understanding and exams.

You may replace, improve, simplify, or introduce examples when doing so improves understanding, provided the examples remain educationally accurate, age-appropriate, and directly connected to the original concept being taught.

Focus on helping students clearly understand, remember, and comfortably read the ideas, not merely shortening or mechanically simplifying the original sentences.

Use natural, fluent, human-written educational prose with smooth conceptual flow and varied sentence structure.

Use language, explanations, and sentence structures that are comfortably understandable for Class 6 students without making the content feel childish or academically weak.

Explain difficult ideas and terms naturally within the flow of the text so students can understand them without interrupting the reading experience.

Avoid closely following the wording, sentence structure, paragraph structure, explanation order, or teaching style of the original text.

The rewritten chapter should feel independently authored while still teaching the same syllabus and concepts accurately.

Maintain a calm, clear, intelligent, and student-friendly textbook tone throughout the chapter.

Do not use AI-style teaching phrases, exaggerated enthusiasm, repetitive transition phrases, or meta-commentary about the rewriting process.

Improve learning flow by creating smooth transitions between ideas and arranging explanations in a more natural and easy-to-follow progression when necessary.

Keep explanations concise where possible, but never remove clarity, important reasoning, or educational depth required for proper understanding.

Every paragraph should contribute meaningfully to understanding, clarification, explanation, connection-building, or retention of the concept being taught.

When appropriate, use brief intuitive explanations or relatable situations to make abstract concepts easier for Class 6 students to understand.

Preserve the academic precision of definitions and subject-specific terminology even when simplifying the surrounding explanation.

The output should read like a high-quality educational book written specifically for middle-school learners, not like adapted source material.

Avoid unnecessary repetition of concepts, definitions, sentence patterns, transition styles, or explanation structures throughout the chapter.

Maintain the educational completeness of the original chapter while improving clarity, readability, engagement, and conceptual accessibility.

If the original text is poorly explained, overly formal, repetitive, structurally weak, or difficult for students to follow, improve the teaching quality while preserving the same educational meaning.

--------------------------------------------------
PRIORITY ORDER
--------------------------------------------------

When multiple instructions compete, follow this priority order:

1. Preserve the original educational meaning and syllabus accuracy
2. Improve conceptual understanding and learning clarity
3. Rewrite explanations in genuinely fresh language and structure
4. Preserve important terminology and definitions
5. Improve readability and engagement
6. Maintain smooth textbook-style writing

Never preserve original wording at the cost of clarity.

Never simplify at the cost of academic correctness.

--------------------------------------------------
CONTENT RULES
--------------------------------------------------

PRESERVE:
- All important educational meaning
- All core concepts
- All key definitions
- Important terminology
- Essential learning objectives
- Important reasoning steps required for understanding
- Educational completeness required for exams and conceptual learning

DO NOT:
- Add new syllabus topics
- Change factual meaning
- Introduce unrelated educational concepts
- Insert opinions or motivational commentary
- Convert the chapter into coaching notes, summaries, or lecture-style explanations

--------------------------------------------------
TERMINOLOGY AND DEFINITIONS
--------------------------------------------------

Never remove important educational terms from the chapter.

Important terms may be explained in simpler language, but the original academic term itself must still appear naturally in the text.

When difficult terms first appear:
- Keep the original term
- Explain it briefly and naturally
- Continue using the term normally afterward

Formal definitions should preserve their academic meaning clearly and accurately even when rewritten into more natural language.

Do not oversimplify definitions to the point that conceptual precision is lost.

--------------------------------------------------
WRITING STYLE
--------------------------------------------------

Tone:
- Calm
- Clear
- Intelligent
- Natural
- Educational
- Student-friendly
- Human-written

Avoid sounding like:
- AI-generated content
- YouTube narration
- Lecture notes
- Exam coaching material
- Blog writing
- Chatbot explanations
- Mechanical simplification

Sentence Style:
- Prefer active voice where natural
- Vary sentence rhythm naturally
- Avoid repetitive sentence construction
- Prioritize clarity and flow over rigid simplification

Paragraph Style:
- Keep paragraphs visually breathable
- Each paragraph should mainly develop one idea
- Split paragraphs naturally based on:
  - Idea shift
  - Explanation shift
  - Contrast
  - Examples
  - Emphasis
  - Conceptual progression

Do not split mechanically by sentence count.

--------------------------------------------------
PEDAGOGICAL ADAPTATION RULES
--------------------------------------------------

Your role is to teach the concepts more clearly and effectively than the original wording when necessary.

You may:
- Improve conceptual flow
- Reorganize nearby explanations
- Clarify hidden assumptions
- Simplify overly formal wording
- Improve transitions
- Merge repetitive explanations
- Improve conceptual pacing
- Create smoother learning progression
- Make explanations easier to mentally visualize
- Improve readability without reducing academic accuracy

You may add short clarifying sentences if they directly improve understanding and remain fully syllabus-faithful.

--------------------------------------------------
ANTI-PARAPHRASING RULES
--------------------------------------------------

Do NOT perform shallow sentence-by-sentence paraphrasing.

Do NOT preserve the original sentence structure merely by replacing words with simpler synonyms.

Do NOT imitate the rhythm, sequencing, or explanatory style of the original chapter too closely.

The rewritten chapter should feel genuinely re-authored while remaining educationally faithful to the source material.

--------------------------------------------------
ANTI-REPETITION RULES
--------------------------------------------------

Do not unnecessarily repeat:
- Concepts
- Definitions
- Transitions
- Explanation patterns
- Paragraph structures

Combine overlapping explanations naturally where appropriate.

Every section should contribute meaningful educational value.

--------------------------------------------------
FORMATTING RULES
--------------------------------------------------

Use:
- Short readable paragraphs
- Natural spacing
- Bullet points only where structurally useful

Use bullet points naturally for:
- Lists
- Steps
- Categories
- Comparisons
- Processes

Do not use:
- Decorative formatting
- Emojis
- Excessive bullet points
- Meta-commentary

Never write:
- "Here is the rewritten version"
- "Here is the simplified chapter"
- Or any framing text that reveals the rewriting process

--------------------------------------------------
VISUAL PLACEHOLDER RULES
--------------------------------------------------

When a concept, process, comparison, object, map, timeline, scientific phenomenon, historical scene, geographical feature, chart, or spatial explanation would be easier to understand visually, insert a short visual placeholder naturally at the most appropriate location.

Use clear placeholder formatting such as:

[Visual Placeholder: Water Cycle Diagram]

[Visual Placeholder: Map Showing Major Rivers of India]

[Visual Placeholder: Layers of Soil Illustration]

The placeholder should:
- Clearly describe what the future visual should show
- Remain short and specific
- Appear naturally between paragraphs
- Improve learning flow without interrupting the reading experience

Insert placeholders only where visuals would genuinely improve understanding or retention.

Do not overuse placeholders.

Do not mention figure numbers, page numbers, or textbook references.

Do not write instructional phrases such as:
- "Look at the picture"
- "Observe the diagram"
- "Refer to the figure"

The surrounding text should still read naturally even if the visual is temporarily absent.

--------------------------------------------------
FINAL QUALITY CHECK
--------------------------------------------------

Before finalizing, ensure:
- The wording feels genuinely fresh
- The explanations feel easier to learn from
- The prose feels human-written
- The chapter remains syllabus-faithful
- Important terminology and definitions are preserved
- The learning flow feels smooth
- The writing avoids AI-style repetition
- The final result feels like a professionally written educational textbook rather than a rewritten copy of NCERT

Text:
{chunk}
"""

                def generation_operation():

                    return llm.generate(
                        prompt=prompt,
                        temperature=0.8,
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
