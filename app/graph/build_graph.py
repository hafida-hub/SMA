from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from app.graph.state import StudentSessionState
from app.graph.tracing import traced
from app.agents.routeur import agent_routeur
from app.agents.diagnostiqueur import agent_diagnostiqueur
from app.agents.memoire_rag import agent_memoire_rag
from app.agents.planificateur import agent_planificateur
from app.agents.tuteur import agent_tuteur
from app.agents.evaluateur import agent_evaluateur
from app.agents.vision import agent_vision, agent_confirmation_vision


def build_test_graph(checkpointer=None):
    graph = StateGraph(StudentSessionState)
    graph.add_node("routeur", traced("routeur")(agent_routeur))
    graph.add_node("diagnostiqueur", traced("diagnostiqueur")(agent_diagnostiqueur))
    graph.add_node("memoire_rag", traced("memoire_rag")(agent_memoire_rag))
    graph.add_node("planificateur", traced("planificateur")(agent_planificateur))
    graph.add_node("tuteur", traced("tuteur")(agent_tuteur))
    graph.add_node("evaluateur", traced("evaluateur")(agent_evaluateur))
    graph.add_node("vision", traced("vision")(agent_vision))
    graph.add_node("confirmation_vision", traced("confirmation_vision")(agent_confirmation_vision))

    graph.set_entry_point("routeur")
    graph.add_conditional_edges(
        "routeur",
        lambda state: state["next_agent"],
        {
            "diagnostiqueur": "diagnostiqueur",
            "vision": "vision",
            "memoire_rag": "memoire_rag",
            "planificateur": "planificateur",
            "tuteur": "tuteur",
            "evaluateur": "evaluateur",
            "fin": END,
        }
    )
    graph.add_edge("diagnostiqueur", "routeur")
    graph.add_edge("memoire_rag", "routeur")
    graph.add_edge("planificateur", "routeur")
    graph.add_edge("tuteur", "evaluateur")
    graph.add_edge("evaluateur", "routeur")
    graph.add_edge("vision", "confirmation_vision")
    graph.add_edge("confirmation_vision", "routeur")

    if checkpointer is None:
        checkpointer = MemorySaver()

    return graph.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    app_graph = build_test_graph()

    config = {"configurable": {"thread_id": "session-test-1"}, "recursion_limit": 15}

    initial_state = {
        "thread_id": "session-test-1",
        "problem_id": "ml-1",
        "problem_statement": "Expliquer la différence entre apprentissage supervisé et non supervisé",
        "expected_solution_steps": [],
        "student_message": "Voici mon schéma sur les types d'apprentissage",
        "uploaded_image": "app/db/test_images/test_images.png",
        "image_description": None,
        "vision_pending_confirmation": False,
        "vision_description_draft": None,
        "vision_confirmed": False,
        "_vision_error": False,
        "error_type": None,
        "diagnosis_details": None,
        "current_step_index": 0,
        "attempts_on_current_step": 0,
        "hint_level": 0,
        "next_agent": None,
        "is_resolved": False,
        "conversation_history": [],
        "_corrige_reference_temp": None,
        "_rag_found": False,
        "_planificateur_refused": False,
        "_needs_professor_alert": False,
        "step_validated": False,
        "needs_reorientation": False,
    }

    result = app_graph.invoke(initial_state, config=config)
    print("État en pause :", result)