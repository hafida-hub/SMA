from app.graph.state import StudentSessionState

def agent_routeur(state: StudentSessionState) -> StudentSessionState:
    if state.get("uploaded_image") and not state.get("image_description"):
        state["next_agent"] = "vision"
    elif not state.get("error_type"):
        state["next_agent"] = "diagnostiqueur"
    elif state.get("is_resolved"):
        state["next_agent"] = "fin"
    elif not state.get("_corrige_reference_temp") and not state.get("_rag_found"):
        state["next_agent"] = "memoire_rag"
    elif not state.get("expected_solution_steps"):
        state["next_agent"] = "planificateur"
    else:
        state["next_agent"] = "tuteur"

    return state
