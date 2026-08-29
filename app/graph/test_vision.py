from app.agents.vision import agent_vision, agent_confirmation_vision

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

print("=== ÉTAPE 1 : Analyse de l'image par l'Agent Vision ===\n")

state = agent_vision(state)
print(f"[Vision] vision_pending_confirmation = {state['vision_pending_confirmation']}")
print(f"[Vision] _vision_error = {state['_vision_error']}")
print(f"[Vision] vision_description_draft = {state['vision_description_draft']}\n")

print("=== ÉTAPE 2 : L'étudiant N'A PAS ENCORE confirmé ===\n")

state = agent_confirmation_vision(state)
print(f"[Confirmation] image_description = {state['image_description']}")
print(f"[Confirmation] vision_pending_confirmation = {state['vision_pending_confirmation']}\n")

print("=== ÉTAPE 3 : L'étudiant confirme la description ===\n")

state["vision_confirmed"] = True
state = agent_confirmation_vision(state)
print(f"[Confirmation] image_description = {state['image_description']}")
print(f"[Confirmation] vision_pending_confirmation = {state['vision_pending_confirmation']}")