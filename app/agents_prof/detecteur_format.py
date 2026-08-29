import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY
from app.graph_prof.state import CorrectionState
from app.agents.json_utils import extract_json_content


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=500,
)

DETECTEUR_PROMPT = """Tu analyses le texte extrait d'une copie d'examen scannée pour déterminer son format structurel.

Deux formats connus existent :

1. "c2pct" : une méthodologie structurée en 7 parties fixes (Part 1 à Part 7), avec des sous-questions comme 1.1, 1.2, 1.3, 1.4, 1.5, puis 2.1, 2.2, etc. Les parties couvrent : données/planification, décomposition, structuration, transfert/généralisation, communication, auto-évaluation, réflexion finale/métacognition.

2. "exercice_classique" : une liste de questions numérotées (1, 2, 3...) demandant des calculs ou réponses directes, sans découpage en 7 parties méthodologiques, souvent avec des unités techniques (cm, mm, kg, etc.) et des résultats numériques attendus.

Si le texte ne correspond clairement à aucun des deux formats, réponds "inconnu".

Texte extrait de la copie :
{raw_text}

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "detected_format": "c2pct" | "exercice_classique" | "inconnu",
  "confidence": 0.0 à 1.0,
  "reasoning": "justification courte en 1-2 phrases, citant des indices précis trouvés dans le texte"
}}
"""


def agent_detecteur_format(state: CorrectionState) -> CorrectionState:
    raw_text = state.get("raw_ocr_text")

    if not raw_text:
        state["detected_format"] = "inconnu"
        state["format_confidence"] = 0.0
        state["format_reasoning"] = "Aucun texte OCR disponible."
        state["needs_human_review"] = True
        return state

    prompt = DETECTEUR_PROMPT.format(raw_text=raw_text)

    try:
        response = llm.invoke(prompt)
        content = extract_json_content(response)
        result = json.loads(content)

        state["detected_format"] = result["detected_format"]
        state["format_confidence"] = result["confidence"]
        state["format_reasoning"] = result["reasoning"]

        # Garde-fou : format inconnu OU confiance basse => review humaine obligatoire
        if state["detected_format"] == "inconnu" or state["format_confidence"] < 0.6:
            state["needs_human_review"] = True
        else:
            state["needs_human_review"] = False

    except (json.JSONDecodeError, KeyError) as e:
        state["detected_format"] = "inconnu"
        state["format_confidence"] = 0.0
        state["format_reasoning"] = f"Erreur de parsing : {str(e)}"
        state["needs_human_review"] = True

    return state
