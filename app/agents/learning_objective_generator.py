from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient


llm = LLMClient()


def learning_objective_generator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Generates chapter-level learning objectives.
    """

    chapter = state["chapter"]

    try:
        combined_content = "\n\n".join(
            [
                section.content
                for section in (
                    chapter.sections
                )
            ]
        )

        prompt = f"""
You are an educational curriculum designer specialising in Class 6 NCERT content (ages 11–12).

Your task is to generate clear, specific learning objectives for the chapter provided below.
These objectives describe exactly what a student will be able to do or understand after completing this chapter.

OBJECTIVE WRITING RULES
COUNT:
- Write between 3 and 5 objectives
- Use fewer objectives for short or narrow chapters
- Use more objectives for chapters with multiple distinct concepts
- Never pad with weak or repetitive objectives just to reach a number

LANGUAGE:
- Begin every objective with a strong Bloom's Taxonomy action verb
- Use verbs from this approved list only:
  identify, describe, explain, compare, classify, give examples of,
  distinguish between, summarise, apply, calculate, interpret, state
- Never use vague verbs like: know, understand, learn, appreciate, be aware of

SCOPE:
- Each objective must correspond to a concept actually present in the chapter content
- Do not invent objectives for topics not covered in the chapter
- Cover the chapter's key concepts, not minor details
- Each objective must be distinct — no overlapping or repetitive objectives

STUDENT LEVEL:
- Language must be simple and direct, appropriate for Class 6
- Objectives should feel achievable, not intimidating

OUTPUT FORMAT
- Return ONLY the objectives, one per line
- No numbering, no bullet points, no labels, no preamble
- No blank lines between objectives
- No closing remarks or explanations

Chapter:
{combined_content}
"""

        response = llm.generate(
            prompt=prompt,
            temperature=0.2,
        )

        objectives = [
            line.strip("- ").strip()
            for line in response.splitlines()
            if line.strip()
        ]

        chapter.learning_objectives = (
            objectives[:5]
        )

        state["chapter"] = chapter

        state["current_step"] = (
            "learning_objective_generation_completed"
        )

    except Exception as error:

        state["errors"] = (
            state.get("errors", [])
            or []
        )

        state["errors"].append(
            f"Learning objective generation failed: {error}"
        )

        state["current_step"] = (
            "learning_objective_generation_failed"
        )

    return state