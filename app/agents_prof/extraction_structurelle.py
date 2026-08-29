import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY
from app.graph_prof.state import CorrectionState
from app.agents.json_utils import extract_json_content


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=4000,
)

C2PCT_QUESTIONS = [
    "1.1", "1.2", "1.3", "1.4", "1.5",
    "2.1", "2.2",
    "3.1", "3.2",
    "4",
    "5",
    "6.1", "6.2",
    "7.1", "7.2",
]

EXTRACTION_C2PCT_PROMPT = """Tu segmentes le texte d'une copie d'étudiant suivant la méthodologie C2PCT en 7 parties.

Voici les sous-questions attendues, dans l'ordre : {questions_list}

Texte brut de la copie (énoncé + réponses de l'étudiant mélangés) :
{raw_text}

Pour CHAQUE sous-question listée, extrait UNIQUEMENT la réponse de l'étudiant (pas l'énoncé de la question elle-même). Si une réponse est absente ou illisible, mets une chaîne vide "".

Réponds UNIQUEMENT avec un objet JSON valide, sans aucun texte avant ou après, sans balises markdown, avec exactement ces clés :
{{
  "1.1": "réponse de l'étudiant...",
  "1.2": "...",
  "1.3": "...",
  "1.4": "...",
  "1.5": "...",
  "2.1": "...",
  "2.2": "...",
  "3.1": "...",
  "3.2": "...",
  "4": "...",
  "5": "...",
  "6.1": "...",
  "6.2": "...",
  "7.1": "...",
  "7.2": "..."
}}
"""


def agent_extraction_structurelle(state: CorrectionState) -> CorrectionState:
    raw_text = state.get("raw_ocr_text")
    detected_format = state.get("detected_format")

    if not raw_text or detected_format != "c2pct":
        state["structured_answers"] = None
        return state

    prompt = EXTRACTION_C2PCT_PROMPT.format(
        questions_list=", ".join(C2PCT_QUESTIONS),
        raw_text=raw_text,
    )

    try:
        response = llm.invoke(prompt)
        print(f"[DEBUG] Réponse brute du LLM :\n{response.content}\n")

        content = extract_json_content(response)
        result = json.loads(content)
        state["structured_answers"] = result

    except (json.JSONDecodeError, KeyError) as e:
        state["structured_answers"] = None
        state["needs_human_review"] = True
        print(f"[Extraction structurelle] Erreur de parsing : {e}")

    return state
