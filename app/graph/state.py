from typing import TypedDict, Optional, Literal

class StudentSessionState(TypedDict):
    # Contexte du problème
    problem_id: str
    problem_statement: str
    expected_solution_steps: list[str]

    # Entrée étudiant
    student_message: str
    uploaded_image: Optional[str]
    image_description: Optional[str]

    # HITL Vision
    vision_pending_confirmation: bool
    vision_description_draft: Optional[str]
    vision_confirmed: bool
    _vision_error: bool

    # Diagnostic
    error_type: Optional[Literal["calcul", "methode", "concept", "aucune_tentative", None]]
    diagnosis_details: Optional[str]

    # Progression
    current_step_index: int
    attempts_on_current_step: int
    hint_level: int

    # Routage
    next_agent: Optional[str]
    is_resolved: bool

    # Historique
    conversation_history: list[dict]

    # --- RAG ---
    _corrige_reference_temp: Optional[str]
    _rag_found: bool

    # --- Planificateur ---
    _planificateur_refused: bool

    # --- Alertes ---
    _needs_professor_alert: bool

    # --- Évaluateur de progression ---
    step_validated: bool
    needs_reorientation: bool
    thread_id: str
    user_id: Optional[str]
    suggested_resources: Optional[dict]  # {étape: [liste de ressources]}