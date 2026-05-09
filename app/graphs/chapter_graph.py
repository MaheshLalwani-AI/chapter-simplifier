from langgraph.graph import (
    END,
    START,
    StateGraph,
)

from app.agents.compression_agent import (
    compression_node,
)

from app.agents.enrichment_generator import (
    enrichment_generator_node,
)

from app.agents.glossary_generator import (
    glossary_generator_node,
)

from app.agents.learning_objective_generator import (
    learning_objective_generator_node,
)

from app.agents.ncert_answer_generator import (
    ncert_answer_generator_node,
)

from app.agents.ncert_question_extractor import (
    ncert_question_extractor_node,
)

from app.agents.question_generator import (
    question_generator_node,
)

from app.agents.simplifier import (
    simplifier_node,
)

from app.agents.structure_analyzer import (
    structure_analyzer_node,
)

from app.agents.visual_planner import (
    visual_planner_node,
)

from app.graphs.state import (
    ChapterSimplifierState,
)


def build_chapter_graph():
    """
    Builds the optimized
    Chapter Simplifier workflow.
    """

    builder = StateGraph(
        ChapterSimplifierState
    )

    # Structure Analysis
    builder.add_node(
        "structure_analyzer",
        structure_analyzer_node,
    )

    # Learning Objectives
    builder.add_node(
        "learning_objective_generator",
        learning_objective_generator_node,
    )

    # Simplification
    builder.add_node(
        "simplifier",
        simplifier_node,
    )

    # Compression
    builder.add_node(
        "compression",
        compression_node,
    )

    # Visual Planning
    builder.add_node(
        "visual_planner",
        visual_planner_node,
    )

    # Unified Educational Enrichment
    builder.add_node(
        "enrichment_generator",
        enrichment_generator_node,
    )

    # Glossary
    builder.add_node(
        "glossary_generator",
        glossary_generator_node,
    )

    # NCERT Question Extraction
    builder.add_node(
        "ncert_question_extractor",
        ncert_question_extractor_node,
    )

    # NCERT Answer Generation
    builder.add_node(
        "ncert_answer_generator",
        ncert_answer_generator_node,
    )

    # Additional Assessments
    builder.add_node(
        "question_generator",
        question_generator_node,
    )

    # Graph Flow

    builder.add_edge(
        START,
        "structure_analyzer",
    )

    builder.add_edge(
        "structure_analyzer",
        "learning_objective_generator",
    )

    builder.add_edge(
        "learning_objective_generator",
        "simplifier",
    )

    # builder.add_edge(
    #     "simplifier",
    #     "compression",
    # )

    builder.add_edge(
        "simplifier",
        "visual_planner",
    )

    builder.add_edge(
        "visual_planner",
        "enrichment_generator",
    )

    builder.add_edge(
        "enrichment_generator",
        "glossary_generator",
    )

    builder.add_edge(
        "glossary_generator",
        "ncert_question_extractor",
    )

    builder.add_edge(
        "ncert_question_extractor",
        "ncert_answer_generator",
    )

    builder.add_edge(
        "ncert_answer_generator",
        "question_generator",
    )

    builder.add_edge(
        "question_generator",
        END,
    )

    return builder.compile()