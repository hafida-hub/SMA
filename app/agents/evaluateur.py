import json
from datetime import datetime, timedelta, timezone
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY
from app.graph.state import StudentSessionState
from app.spaced_repetition.sm2 import RevisionItem, compute_next_revision
from app.db.database import SessionLocal
from app.db.models import SpacedRepetitionItem
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=300,
)

EVALUATEUR_PROMPT = """Tu es un évaluateur de progression pédagogique. Tu juges si un étudiant a validé l'étape en cours d'un problème, à partir de sa dernière réponse.

Étape actuelle attendue :
{current_step}

Dernier message de l'étudiant :
{student_message}

Historique récent de la conversation :
{conversation_history}

Détermine si l'étudiant a démontré avoir compris/résolu cette étape précise (pas besoin d'une réponse parfaite, juste une compréhension correcte de la logique attendue).

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "step_validated": true ou false,
  "reasoning": "courte justification en 1 phrase"
}}
"""


def compute_quality(step_validated: bool, hint_level: int, attempts: int) -> int:
    """Convertit l'observation de la session en une qualité SM-2 (0 à 5)."""
    if not step_validated:
        return 1
    if hint_level == 0 and attempts <= 1:
        return 5
    elif hint_level <= 1:
        return 4
    else:
        return 3


def update_spaced_repetition(user_id: str, problem_id: str, step_description: str, quality: int):
    """Met à jour (ou crée) l'entrée de révision espacée pour cette notion,
    sans jamais faire planter le graphe si l'écriture échoue."""
    try:
        db = SessionLocal()
        existing = db.query(SpacedRepetitionItem).filter(
            SpacedRepetitionItem.user_id == user_id,
            SpacedRepetitionItem.problem_id == problem_id,
            SpacedRepetitionItem.step_description == step_description,
        ).first()

        current_item = RevisionItem(
            repetitions=existing.repetitions if existing else 0,
            easiness_factor=existing.easiness_factor if existing else 2.5,
            interval_days=existing.interval_days if existing else 0,
        )

        updated = compute_next_revision(current_item, quality)
        next_review = datetime.now(timezone.utc) + timedelta(days=updated.interval_days)

        if existing:
            existing.repetitions = updated.repetitions
            existing.easiness_factor = updated.easiness_factor
            existing.interval_days = updated.interval_days
            existing.next_review_date = next_review
            existing.last_reviewed_at = datetime.now(timezone.utc)
        else:
            new_item = SpacedRepetitionItem(
                user_id=user_id,
                problem_id=problem_id,
                step_description=step_description,
                repetitions=updated.repetitions,
                easiness_factor=updated.easiness_factor,
                interval_days=updated.interval_days,
                next_review_date=next_review,
            )
            db.add(new_item)

        db.commit()
        db.close()
    except Exception as e:
        print(f"[Spaced Repetition] Échec de la mise à jour : {e}")


def agent_evaluateur(state: StudentSessionState) -> StudentSessionState:
    if state.get("_planificateur_refused", False):
        state["step_validated"] = False
        state["is_resolved"] = False
        return state

    current_step_index = state.get("current_step_index", 0)
    steps = state.get("expected_solution_steps", [])
    current_step = steps[current_step_index] if current_step_index < len(steps) else "Étape finale"

    recent_history = state.get("conversation_history", [])[-4:]

    prompt = EVALUATEUR_PROMPT.format(
        current_step=current_step,
        student_message=state["student_message"],
        conversation_history=json.dumps(recent_history, ensure_ascii=False),
    )

    response = llm.invoke(prompt)

    try:
        content = extract_json_content(response)
        result = json.loads(content)
        step_validated = result["step_validated"]
    except (json.JSONDecodeError, KeyError):
        step_validated = False
        print(f"[Évaluateur] Erreur de parsing (réponse brute) : {response.content}")

    state["step_validated"] = step_validated

    quality = compute_quality(
        step_validated,
        state.get("hint_level", 0),
        state.get("attempts_on_current_step", 0),
    )
    user_id = state.get("user_id")
    if user_id:
        update_spaced_repetition(user_id, state["problem_id"], current_step, quality)

    if step_validated:
        state["hint_level"] = 0
        state["attempts_on_current_step"] = 0
        state["current_step_index"] = current_step_index + 1

        if state["current_step_index"] >= len(steps):
            state["is_resolved"] = True
        else:
            state["is_resolved"] = False
    else:
        state["is_resolved"] = False

    return state
