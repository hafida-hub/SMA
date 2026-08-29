import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import interrupt
from app.graph.state import StudentSessionState
from app.config import GOOGLE_API_KEY
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=500,
)

TUTEUR_PROMPT = """Tu es un tuteur socratique. Tu NE DONNES JAMAIS la réponse directement. Tu guides par des questions.

Énoncé du problème :
{problem_statement}

Étape actuelle à faire franchir à l'étudiant :
{current_step}

Diagnostic du blocage :
{diagnosis_details}

Nombre de tentatives déjà faites sur cette étape : {attempts}
Niveau d'indice à utiliser (0 = question ouverte, 1 = indice modéré avec piste concrète, 2 = indice fort presque explicite) : {hint_level}

Message de l'étudiant :
{student_message}

Formule UNE seule intervention adaptée à ce niveau d'indice, sous forme de question ou de piste guidée. Reste bref (2-4 phrases), encourageant, jamais condescendant.

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "tutor_message": "ton message ici"
}}
"""

MESSAGE_PAS_DE_CORRIGE = (
    "Je n'ai pas encore de corrigé de référence pour ce problème précis, "
    "donc je préfère ne pas te guider au risque de te donner une mauvaise piste. "
    "Je transmets ce problème au professeur pour qu'il complète la base — "
    "reviens un peu plus tard ou pose-lui la question directement."
)


def build_resource_mention(current_step: str, suggested_resources: dict) -> str:
    """Construit une phrase de mention de ressource, si une existe pour cette étape.
    Retourne une chaîne vide si aucune ressource pertinente."""
    if not suggested_resources:
        return ""

    resources_for_step = suggested_resources.get(current_step)
    if not resources_for_step:
        return ""

    titre = resources_for_step[0].get("title", "")
    if not titre:
        return ""

    return f"\n\n📚 Si tu veux approfondir, ton prof a partagé une ressource utile sur ce point : « {titre} »."


def agent_tuteur(state: StudentSessionState) -> StudentSessionState:
    if state.get("_planificateur_refused", False):
        tutor_message = MESSAGE_PAS_DE_CORRIGE
        state["conversation_history"].append({"role": "assistant", "content": tutor_message})
        state["is_resolved"] = False
        state["_needs_professor_alert"] = True
        return state

    current_step_index = state.get("current_step_index", 0)
    steps = state.get("expected_solution_steps", [])
    current_step = steps[current_step_index] if current_step_index < len(steps) else "Étape finale de vérification"

    prompt = TUTEUR_PROMPT.format(
        problem_statement=state["problem_statement"],
        current_step=current_step,
        diagnosis_details=state.get("diagnosis_details"),
        attempts=state.get("attempts_on_current_step", 0),
        hint_level=state.get("hint_level", 0),
        student_message=state["student_message"],
    )

    response = llm.invoke(prompt)

    try:
        content = extract_json_content(response)
        result = json.loads(content)
        tutor_message = result["tutor_message"]
    except (json.JSONDecodeError, KeyError):
        tutor_message = "Peux-tu me dire ce que tu as compris du problème jusqu'ici ?"
        print(f"[Tuteur] Erreur de parsing (réponse brute) : {response.content}")

    if state.get("attempts_on_current_step", 0) >= 1:
        resource_mention = build_resource_mention(current_step, state.get("suggested_resources", {}))
        tutor_message += resource_mention

    state["conversation_history"].append({"role": "assistant", "content": tutor_message})
    state["attempts_on_current_step"] = state.get("attempts_on_current_step", 0) + 1

    if state["attempts_on_current_step"] >= 2 and state.get("hint_level", 0) < 2:
        state["hint_level"] = state.get("hint_level", 0) + 1

    student_response = interrupt({
        "type": "student_reply",
        "tutor_message": tutor_message,
    })

    state["student_message"] = student_response.get("message", "")
    state["conversation_history"].append({"role": "user", "content": state["student_message"]})

    return state
