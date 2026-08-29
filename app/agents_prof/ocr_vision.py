import base64
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY
from langchain_core.messages import HumanMessage
from app.graph_prof.state import CorrectionState
from app.config import GOOGLE_API_KEY
from app.agents.json_utils import extract_json_content


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=2000,
)

OCR_PROMPT = """Tu extrais le contenu d'une copie d'examen scannée, qu'elle soit manuscrite, imprimée, ou un mélange des deux.

Transcris FIDÈLEMENT tout le texte visible, dans l'ordre où il apparaît, y compris :
- Les énoncés de questions
- Les réponses manuscrites de l'étudiant (même si l'écriture est difficile à lire — fais de ton mieux, ne complète jamais un calcul ou une réponse manquante toi-même)
- Les formules, calculs, valeurs numériques
- Les schémas décrits en une phrase s'il y en a

Ne corrige AUCUNE erreur de l'étudiant. Ne complète AUCUNE réponse manquante ou illisible — indique [illisible] si un passage ne peut vraiment pas être lu.

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "raw_text": "texte transcrit complet, dans l'ordre"
}}
"""


def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def agent_ocr_vision(state: CorrectionState) -> CorrectionState:
    image_path = state.get("scanned_image_path")

    if not image_path:
        # Pas d'image fournie : on garde le raw_ocr_text existant s'il y en a un
        # (utile pour les tests où le texte est déjà préparé manuellement,
        # ou si une étape en amont a déjà rempli ce champ)
        return state

    try:
        base64_image = encode_image(image_path)

        message = HumanMessage(
            content=[
                {"type": "text", "text": OCR_PROMPT},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                },
            ]
        )

        response = llm.invoke([message])
        content = extract_json_content(response)
        result = json.loads(content)
        state["raw_ocr_text"] = result["raw_text"]

    except (json.JSONDecodeError, KeyError, FileNotFoundError) as e:
        state["raw_ocr_text"] = None
        print(f"[OCR/Vision] Erreur : {e}")

    return state
