from app.agents.routeur import agent_routeur
from app.agents.diagnostiqueur import agent_diagnostiqueur
from app.agents.memoire_rag import agent_memoire_rag
from app.agents.planificateur import agent_planificateur
from app.agents.tuteur import agent_tuteur
from app.agents.evaluateur import agent_evaluateur

# --- État initial ---
state = {
    "problem_id": "test-1",
    "problem_statement": "Expliquer la différence entre apprentissage supervisé et non supervisé",
    "expected_solution_steps": [],
    "student_message": "Je ne sais pas par où commencer",
    "uploaded_image": None,
    "image_description": None,
    "vision_pending_confirmation": False,
    "vision_description_draft": None,
    "vision_confirmed": False,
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

print("=== TOUR 1 : première question de l'étudiant ===\n")

# Premier passage : diagnostic + RAG + plan + premier indice du tuteur
state = agent_diagnostiqueur(state)
print(f"[Diagnostiqueur] error_type = {state['error_type']}")

state = agent_memoire_rag(state)
print(f"[Mémoire/RAG] _rag_found = {state['_rag_found']}")

state = agent_planificateur(state)
print(f"[Planificateur] expected_solution_steps = {state['expected_solution_steps']}")

state = agent_tuteur(state)
print(f"[Tuteur] dernier message = {state['conversation_history'][-1]['content']}\n")


print("=== TOUR 2 : l'étudiant répond correctement ===\n")

state["student_message"] = (
    "L'apprentissage supervisé, c'est quand le modèle apprend à partir de données "
    "étiquetées, où chaque exemple est déjà associé à la bonne réponse. "
    "Par exemple, prédire le prix d'une maison à partir de sa surface et son quartier, "
    "en utilisant un historique de ventes où le prix réel de chaque maison est connu."
)
state["conversation_history"].append({"role": "user", "content": state["student_message"]})

state = agent_evaluateur(state)
print(f"[Évaluateur] step_validated = {state['step_validated']}")
print(f"[Évaluateur] current_step_index = {state['current_step_index']}")
print(f"[Évaluateur] is_resolved = {state['is_resolved']}\n")
print("=== TOUR 3 : l'étudiant répond n'importe quoi ===\n")

state["student_message"] = "Je ne sais pas, peut-être 42 ?"
state["conversation_history"].append({"role": "user", "content": state["student_message"]})

state = agent_evaluateur(state)
print(f"[Évaluateur] step_validated = {state['step_validated']}")
print(f"[Évaluateur] attempts_on_current_step = {state['attempts_on_current_step']}")
print(f"[Évaluateur] is_resolved = {state['is_resolved']}")
