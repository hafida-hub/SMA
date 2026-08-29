from app.graph_prof.state import CorrectionState
from app.agents_prof.correcteur import PHASES

NOTE_MAX_PAR_ITEM = 3
NOTE_FINALE_SUR = 20


def agent_notateur(state: CorrectionState) -> CorrectionState:
    phase_scores = state.get("phase_scores")
    justifications = state.get("justifications")

    if not phase_scores:
        state["final_grade"] = None
        state["needs_human_review"] = True
        return state

    nb_items = len(phase_scores)
    total_points = sum(phase_scores.values())
    max_possible = nb_items * NOTE_MAX_PAR_ITEM

    final_grade = round((total_points / max_possible) * NOTE_FINALE_SUR, 2) if max_possible > 0 else 0
    state["final_grade"] = final_grade

    feedback_structure = []
    for item_id, score in phase_scores.items():
        justification = justifications.get(item_id, "") if justifications else ""
        # Utilise le nom lisible si c'est une phase C2PCT connue, sinon la clé brute (ex: "question_3")
        nom_affiche = PHASES.get(item_id, {}).get("nom", item_id)
        feedback_structure.append({
            "key": item_id,
            "phase": nom_affiche,
            "score": f"{score}/{NOTE_MAX_PAR_ITEM}",
            "commentaire": justification,
        })

    state["professor_adjustments"] = {
        "feedback_structure": feedback_structure,
        "note_calculee": final_grade,
    }

    zero_count = sum(1 for s in phase_scores.values() if s == 0)
    if zero_count >= 3:
        state["needs_human_review"] = True

    return state
