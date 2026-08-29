import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.graph.state import StudentSessionState
from app.config import GOOGLE_API_KEY
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=500,
)

DIAGNOSTIC_PROMPT = """Tu es un assistant pédagogique qui analyse la tentative d'un étudiant sur un problème d'ingénierie.

Énoncé du problème :
{problem_statement}

Message/tentative de l'étudiant :
{student_message}

Description du schéma uploadé (si présent) :
{image_description}

Analyse où se situe le blocage de l'étudiant et réponds UNIQUEMENT avec un objet JSON valide, sans aucun texte avant ou après, au format exact suivant :
{{
  "error_type": "calcul" | "methode" | "concept" | "aucune_tentative",
  "diagnosis_details": "explication précise en 1-2 phrases de ce qui bloque exactement"
}}
"""


def agent_diagnostiqueur(state: StudentSessionState) -> StudentSessionState:
    prompt = DIAGNOSTIC_PROMPT.format(
        problem_statement=state["problem_statement"],
        student_message=state["student_message"],
        image_description=state.get("image_description") or "Aucune image fournie",
    )

    response = llm.invoke(prompt)

    try:
        content = extract_json_content(response)
        result = json.loads(content)
        
        state["error_type"] = result["error_type"]
        state["diagnosis_details"] = result["diagnosis_details"]
    except (json.JSONDecodeError, KeyError) as e:
        state["error_type"] = "aucune_tentative"
        state["diagnosis_details"] = f"Erreur de parsing du diagnostic : {str(e)}"
        print(f"[Diagnostiqueur] Erreur de parsing (réponse brute) : {response.content}")

    return state
