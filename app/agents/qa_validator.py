import json

from app.graphs.state import ChapterSimplifierState
from app.services.llm_client import LLMClient


llm = LLMClient()


def qa_validator_node(
    state: ChapterSimplifierState,
) -> ChapterSimplifierState:
    """
    Validates educational quality and factual consistency.
    """

    chapter = state["chapter"]

    simplified_content = state[
        "simplified_content"
    ]

    try:
        prompt = f"""
You are an educational QA reviewer.

Compare:
1. Original chapter content
2. Simplified output

Evaluate:
- factual consistency
- missing concepts
- oversimplification
- hallucination risk
- educational quality

Return ONLY valid JSON.

Format:
{{
  "factual_consistency": "good/bad",
  "missing_concepts": [],
  "oversimplification_risk": "low/medium/high",
  "hallucination_risk": "low/medium/high",
  "recommendation": "approve/revise/reject",
  "feedback": "detailed explanation"
}}

Original Chapter:
{chapter}

Simplified Output:
{simplified_content}
"""

        response = llm.generate(
            prompt=prompt,
            temperature=0.1,
        )

        cleaned_response = response.strip()

        qa_report = json.loads(
            cleaned_response
        )

        state["qa_report"] = qa_report

        state["current_step"] = (
            "qa_validation_completed"
        )

    except Exception as error:
        state["errors"] = [str(error)]

        state["current_step"] = (
            "qa_validation_failed"
        )

    return state