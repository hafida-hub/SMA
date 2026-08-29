import json
from langchain_google_genai import ChatGoogleGenerativeAI
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer as STModel
from app.graph.state import StudentSessionState
from app.config import GOOGLE_API_KEY, QDRANT_URL
from app.agents.json_utils import extract_json_content


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=800,
)

resources_client = QdrantClient(url=QDRANT_URL)
resources_model = STModel("all-MiniLM-L6-v2")
RESOURCES_COLLECTION = "ressources_pedagogiques"
RESOURCES_SIMILARITY_THRESHOLD = 0.4

PLANIFICATEUR_PROMPT = """Tu es un planificateur pédagogique. Ton rôle est de découper la résolution d'un problème d'ingénierie en petites étapes intermédiaires, JAMAIS de donner la solution finale directement.

Énoncé du problème :
{problem_statement}

Diagnostic de l'étudiant :
- Type de blocage : {error_type}
- Détails : {diagnosis_details}

Corrigé de référence (à NE PAS révéler tel quel à l'étudiant, sert uniquement à construire le chemin) :
{corrige_reference}

IMPORTANT : si le corrigé de référence indique "AUCUN_CORRIGE_TROUVE", tu ne dois JAMAIS inventer de méthode toi-même, même si tu penses connaître la réponse. Dans ce cas uniquement, réponds avec {{"expected_solution_steps": ["JE_NE_SAIS_PAS"]}}.

Sinon, construis une séquence de 3 à 5 étapes intermédiaires, formulées comme des objectifs à atteindre (pas des réponses), adaptées au type de blocage identifié. Si le blocage est conceptuel, commence par une étape de clarification du concept avant les étapes de calcul.

Réponds UNIQUEMENT avec un objet JSON valide, sans texte avant ou après, au format exact :
{{
  "expected_solution_steps": ["étape 1", "étape 2", "étape 3"]
}}
"""


def find_resources_for_step(step_text: str, problem_id: str) -> list[dict]:
    """Cherche 1-2 ressources validées pertinentes pour une étape donnée.
    Retourne une liste vide si rien trouvé — jamais bloquant pour le plan."""
    try:
        if not resources_client.collection_exists(RESOURCES_COLLECTION):
            return []

        query_vector = resources_model.encode(step_text).tolist()
        results = resources_client.query_points(
            collection_name=RESOURCES_COLLECTION,
            query=query_vector,
            limit=2,
            score_threshold=RESOURCES_SIMILARITY_THRESHOLD,
        ).points

        return [
            {
                "title": r.payload.get("title"),
                "type": r.payload.get("resource_type"),
                "excerpt": r.payload.get("content", "")[:200],
            }
            for r in results
        ]
    except Exception as e:
        print(f"[Planificateur] Recherche de ressources échouée (non bloquant) : {e}")
        return []


def agent_planificateur(state: StudentSessionState) -> StudentSessionState:
    if not state.get("_rag_found", False):
        state["expected_solution_steps"] = ["JE_NE_SAIS_PAS"]
        state["_planificateur_refused"] = True
        state["suggested_resources"] = {}
        return state

    corrige_reference = state.get("_corrige_reference_temp", "AUCUN_CORRIGE_TROUVE")

    prompt = PLANIFICATEUR_PROMPT.format(
        problem_statement=state["problem_statement"],
        error_type=state.get("error_type"),
        diagnosis_details=state.get("diagnosis_details"),
        corrige_reference=corrige_reference,
    )

    response = llm.invoke(prompt)

    try:
        content = extract_json_content(response)
        result = json.loads(content)
        state["expected_solution_steps"] = result["expected_solution_steps"]

        if result["expected_solution_steps"] == ["JE_NE_SAIS_PAS"]:
            state["_planificateur_refused"] = True
        else:
            state["_planificateur_refused"] = False

    except (json.JSONDecodeError, KeyError) as e:
        state["expected_solution_steps"] = ["Identifier les données connues et inconnues du problème"]
        state["_planificateur_refused"] = False
        print(f"[Planificateur] Erreur de parsing (réponse brute) : {response.content}")

    if state["expected_solution_steps"] != ["JE_NE_SAIS_PAS"]:
        suggested_resources = {}
        for step in state["expected_solution_steps"]:
            resources = find_resources_for_step(step, state["problem_id"])
            if resources:
                suggested_resources[step] = resources
        state["suggested_resources"] = suggested_resources
    else:
        state["suggested_resources"] = {}

    return state
