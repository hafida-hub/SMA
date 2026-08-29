from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.graph_prof.state import CorrectionState
from app.agents_prof.ocr_vision import agent_ocr_vision
from app.agents_prof.detecteur_format import agent_detecteur_format
from app.agents_prof.extraction_structurelle import agent_extraction_structurelle
from app.agents_prof.extraction_exercice_classique import agent_extraction_exercice_classique
from app.agents_prof.memoire_rag_prof import agent_memoire_rag_prof
from app.agents_prof.correcteur import agent_correcteur
from app.agents_prof.correcteur_exercice_classique import agent_correcteur_exercice_classique
from app.agents_prof.notateur import agent_notateur
from app.agents_prof.validation_hitl import agent_validation_hitl


def route_after_detection(state: CorrectionState) -> str:
    """Route vers l'extraction adaptée au format détecté, ou vers review manuelle
    si le format est inconnu ou la confiance trop basse."""
    detected_format = state.get("detected_format")
    if state.get("needs_human_review", False):
        return "fin_review_manuelle"
    if detected_format == "c2pct":
        return "extraction_structurelle"
    if detected_format == "exercice_classique":
        return "extraction_exercice_classique"
    return "fin_review_manuelle"


def route_after_extraction_classique(state: CorrectionState) -> str:
    """Le format classique n'a pas besoin du contexte cumulatif entre phases,
    donc pas besoin du corrigé RAG avant le correcteur classique -- mais on
    le récupère quand même pour l'ancrage factuel."""
    return "memoire_rag_prof"


def build_correction_graph(checkpointer=None):
    graph = StateGraph(CorrectionState)

    graph.add_node("ocr_vision", agent_ocr_vision)
    graph.add_node("detecteur_format", agent_detecteur_format)
    graph.add_node("extraction_structurelle", agent_extraction_structurelle)
    graph.add_node("extraction_exercice_classique", agent_extraction_exercice_classique)
    graph.add_node("memoire_rag_prof", agent_memoire_rag_prof)
    graph.add_node("correcteur", agent_correcteur)
    graph.add_node("correcteur_exercice_classique", agent_correcteur_exercice_classique)
    graph.add_node("notateur", agent_notateur)
    graph.add_node("validation_hitl", agent_validation_hitl)

    graph.set_entry_point("ocr_vision")
    graph.add_edge("ocr_vision", "detecteur_format")

    graph.add_conditional_edges(
        "detecteur_format",
        route_after_detection,
        {
            "extraction_structurelle": "extraction_structurelle",
            "extraction_exercice_classique": "extraction_exercice_classique",
            "fin_review_manuelle": END,
        }
    )

    # Chemin C2PCT (existant)
    graph.add_edge("extraction_structurelle", "memoire_rag_prof")

    # Chemin exercice classique (nouveau) -- passe par le même RAG, mais correcteur différent
    graph.add_edge("extraction_exercice_classique", "memoire_rag_prof")

    # Le RAG doit maintenant savoir vers quel correcteur aller selon le format
    graph.add_conditional_edges(
        "memoire_rag_prof",
        lambda state: "correcteur_exercice_classique" if state.get("detected_format") == "exercice_classique" else "correcteur",
        {
            "correcteur": "correcteur",
            "correcteur_exercice_classique": "correcteur_exercice_classique",
        }
    )

    graph.add_edge("correcteur", "notateur")
    graph.add_edge("correcteur_exercice_classique", "notateur")
    graph.add_edge("notateur", "validation_hitl")
    graph.add_edge("validation_hitl", END)

    if checkpointer is None:
        checkpointer = MemorySaver()

    return graph.compile(checkpointer=checkpointer)