from langgraph.types import interrupt
from app.graph_prof.state import CorrectionState


def agent_validation_hitl(state: CorrectionState) -> CorrectionState:
    if state.get("phase_scores") is None:
        # Rien à valider si la correction n'a pas abouti (ex: format inconnu)
        state["professor_validated"] = False
        return state

    validation_result = interrupt({
        "type": "professor_validation",
        "copy_id": state.get("copy_id"),
        "final_grade": state.get("final_grade"),
        "feedback": state.get("professor_adjustments", {}).get("feedback_structure", []),
        "needs_human_review": state.get("needs_human_review", False),
        "message": "Voici la correction proposée. Valider, ou ajuster les scores avant enregistrement ?",
    })

    if validation_result.get("approved", False):
        # Le prof valide tel quel
        state["professor_validated"] = True
    else:
        # Le prof a fourni des ajustements manuels
        adjusted_scores = validation_result.get("adjusted_scores")
        if adjusted_scores:
            state["phase_scores"] = adjusted_scores

            # Recalcule la note finale avec les scores ajustés
            nb_phases = len(state["phase_scores"])
            total_points = sum(state["phase_scores"].values())
            max_possible = nb_phases * 3
            state["final_grade"] = round((total_points / max_possible) * 20, 2)

        state["professor_validated"] = True

    return state
