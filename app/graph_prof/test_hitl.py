from app.agents_prof.validation_hitl import agent_validation_hitl
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from app.graph_prof.state import CorrectionState


def build_test_graph_hitl():
    graph = StateGraph(CorrectionState)
    graph.add_node("validation_hitl", agent_validation_hitl)
    graph.set_entry_point("validation_hitl")
    graph.add_edge("validation_hitl", END)
    return graph.compile(checkpointer=MemorySaver())


if __name__ == "__main__":
    app_graph = build_test_graph_hitl()
    config = {"configurable": {"thread_id": "test-hitl-1"}}

    state = {
        "copy_id": "test-hitl-1",
        "scanned_image_path": "",
        "raw_ocr_text": "",
        "detected_format": "c2pct",
        "format_confidence": 1.0,
        "format_reasoning": "",
        "structured_answers": {},
        "reference_correction": "",
        "_rag_found": True,
        "phase_scores": {
            "phase_1": 2, "phase_2": 1, "phase_3": 1, "phase_4": 1,
            "phase_5": 2, "phase_6": 1, "phase_7": 2,
        },
        "justifications": {},
        "final_grade": 9.52,
        "needs_human_review": False,
        "professor_validated": False,
        "professor_adjustments": {
            "feedback_structure": [],
            "note_calculee": 9.52,
        },
    }

    print("=== Premier appel : pause pour validation prof ===\n")
    result = app_graph.invoke(state, config=config)
    print("Interruption :", result.get("__interrupt__"))

    print("\n=== Le prof ajuste manuellement la phase_2 de 1 à 2 ===\n")
    adjusted = dict(state["phase_scores"])
    adjusted["phase_2"] = 2

    result = app_graph.invoke(
        Command(resume={"approved": False, "adjusted_scores": adjusted}),
        config=config,
    )
    print("Résultat final :", result)