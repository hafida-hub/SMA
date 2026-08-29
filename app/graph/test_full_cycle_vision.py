from app.agents.vision import agent_vision, agent_confirmation_vision
from app.agents.diagnostiqueur import agent_diagnostiqueur
from app.agents.memoire_rag import agent_memoire_rag
from app.agents.planificateur import agent_planificateur
from app.agents.tuteur import agent_tuteur
from app.agents.evaluateur import agent_evaluateur

state = {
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

print("=== ÉTAPE 1 : Agent Vision analyse l'image ===\n")
state = agent_vision(state)
print(f"[Vision] draft = {state['vision_description_draft'][:100]}...\n")

print("=== ÉTAPE 2 : Confirmation de l'étudiant (HITL) ===\n")
state["vision_confirmed"] = True
state = agent_confirmation_vision(state)
print(f"[Confirmation] image_description rempli = {state['image_description'] is not None}\n")

print("=== ÉTAPE 3 : Diagnostiqueur (utilise maintenant l'image confirmée) ===\n")
state = agent_diagnostiqueur(state)
print(f"[Diagnostiqueur] error_type = {state['error_type']}")
print(f"[Diagnostiqueur] diagnosis_details = {state['diagnosis_details']}\n")

print("=== ÉTAPE 4 : Mémoire/RAG ===\n")
state = agent_memoire_rag(state)
print(f"[RAG] _rag_found = {state['_rag_found']}\n")

print("=== ÉTAPE 5 : Planificateur ===\n")
state = agent_planificateur(state)
print(f"[Planificateur] expected_solution_steps = {state['expected_solution_steps']}\n")

print("=== ÉTAPE 6 : Tuteur ===\n")
state = agent_tuteur(state)
print(f"[Tuteur] message = {state['conversation_history'][-1]['content']}\n")

print("=== ÉTAPE 7 : Étudiant répond, Évaluateur juge ===\n")
state["student_message"] = (
    "D'après mon schéma, le processus commence par la collecte de données brutes, "
    "puis un prétraitement pour nettoyer et transformer ces données avant de choisir un algorithme adapté."
)
state["conversation_history"].append({"role": "user", "content": state["student_message"]})
state = agent_evaluateur(state)
print(f"[Évaluateur] step_validated = {state['step_validated']}")
print(f"[Évaluateur] current_step_index = {state['current_step_index']}")
print(f"[Évaluateur] is_resolved = {state['is_resolved']}")