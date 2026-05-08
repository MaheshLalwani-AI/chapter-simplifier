from langgraph.graph import END, START, StateGraph

from app.agents.activity_generator import (
    activity_generator_node,
)
from app.agents.checkpoint_generator import (
    checkpoint_generator_node,
)
from app.agents.compression_agent import (
    compression_node,
)
from app.agents.do_you_know_generator import (
    do_you_know_generator_node,
)
from app.agents.glossary_generator import (
    glossary_generator_node,
)
from app.agents.learning_objective_generator import (
    learning_objective_generator_node,
)
from app.agents.ncert_question_extractor import (
    ncert_question_extractor_node,
)
from app.agents.qa_validator import (
    qa_validator_node,
)
from app.agents.question_generator import (
    question_generator_node,
)
from app.agents.simplifier import simplifier_node
from app.agents.structure_analyzer import (
    structure_analyzer_node,
)
from app.agents.summary_generator import (
    summary_generator_node,
)
from app.agents.visual_planner import (
    visual_planner_node,
)
from app.graphs.state import ChapterSimplifierState

from app.agents.ncert_answer_generator import (
    ncert_answer_generator_node,
)

def build_chapter_graph():
    """
    Builds the Chapter Simplifier workflow graph.
    """

    builder = StateGraph(
        ChapterSimplifierState
    )

    builder.add_node(
        "structure_analyzer",
        structure_analyzer_node,
    )

    builder.add_node(
        "learning_objective_generator",
        learning_objective_generator_node,
    )

    builder.add_node(
        "simplifier",
        simplifier_node,
    )

    builder.add_node(
        "compression",
        compression_node,
    )

    builder.add_node(
        "visual_planner",
        visual_planner_node,
    )

    builder.add_node(
        "checkpoint_generator",
        checkpoint_generator_node,
    )

    builder.add_node(
        "do_you_know_generator",
        do_you_know_generator_node,
    )

    builder.add_node(
        "summary_generator",
        summary_generator_node,
    )

    builder.add_node(
        "activity_generator",
        activity_generator_node,
    )

    builder.add_node(
        "glossary_generator",
        glossary_generator_node,
    )

    builder.add_node(
        "ncert_question_extractor",
        ncert_question_extractor_node,
    )

    builder.add_node(
    "ncert_answer_generator",
    ncert_answer_generator_node,
    )
    
    builder.add_node(
        "question_generator",
        question_generator_node,
    )

    # builder.add_node(
    #     "qa_validator",
    #     qa_validator_node,
    # )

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

    builder.add_edge(
        "simplifier",
        "compression",
    )

    builder.add_edge(
        "compression",
        "visual_planner",
    )

    builder.add_edge(
        "visual_planner",
        "checkpoint_generator",
    )

    builder.add_edge(
        "checkpoint_generator",
        "do_you_know_generator",
    )

    builder.add_edge(
        "do_you_know_generator",
        "summary_generator",
    )

    builder.add_edge(
        "summary_generator",
        "activity_generator",
    )

    builder.add_edge(
        "activity_generator",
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

    # builder.add_edge(
    #     "question_generator",
    #     "qa_validator",
    # )

    

    builder.add_edge(
        "question_generator",
        END,
    )

    return builder.compile()