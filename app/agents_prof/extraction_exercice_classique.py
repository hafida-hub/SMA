import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY
from app.graph_prof.state import CorrectionState
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=3000,
)

EXTRACTION_CLASSIQUE_PROMPT = """Tu segmentes le texte d'une copie d'étudiant contenant une liste de questions numérotées avec calculs.

Texte brut de la copie (énoncé + réponses de l'étudiant mélangés) :
{raw_text}

Identifie CHAQUE question numérotée présente dans l'énoncé, et extrait la réponse/le calcul correspondant fourni par l'étudiant (formules utilisées, résultat numérique final avec son unité si mentionnée). Si une question n'a pas de réponse claire, indique "[absent]".

Réponds UNIQUEMENT avec un objet JSON valide, sans texte avant ou après, au format :
{{
  "questions": [
    {{"numero": "1", "enonce_resume": "résumé court de ce qui est demandé", "reponse_etudiant": "réponse complète de l'étudiant, calculs inclus", "resultat_final": "valeur numérique finale si identifiable, sinon null"}}
  ]
}}
"""


def agent_extraction_exercice_classique(state: CorrectionState) -> CorrectionState:
    raw_text = state.get("raw_ocr_text")
    detected_format = state.get("detected_format")

    if not raw_text or detected_format != "exercice_classique":
        state["structured_answers"] = None
        return state

    prompt = EXTRACTION_CLASSIQUE_PROMPT.format(raw_text=raw_text)

    try:
        response = llm.invoke(prompt)
        content = extract_json_content(response)
        result = json.loads(content)
        # On stocke sous une forme dict {numero: {...}} pour rester cohérent
        # avec la structure utilisée par le Correcteur C2PCT (accès par clé)
        state["structured_answers"] = {
            q["numero"]: q for q in result["questions"]
        }

    except (json.JSONDecodeError, KeyError) as e:
        state["structured_answers"] = None
        state["needs_human_review"] = True
        print(f"[Extraction classique] Erreur de parsing : {e}")

    return state
