import base64
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langgraph.types import interrupt
from app.graph.state import StudentSessionState
from app.config import GOOGLE_API_KEY
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=2048,
)

VISION_PROMPT = """Tu analyses un schéma ou croquis uploadé par un étudiant dans le cadre d'un problème d'ingénierie.

Énoncé du problème :
{problem_statement}

Décris factuellement ce que tu observes sur l'image en 3 à 5 phrases MAXIMUM : éléments présents, valeurs numériques visibles, connexions entre éléments. Reste concis, ne détaille pas chaque élément séparément. Ne fais AUCUNE interprétation.

Réponds UNIQUEMENT avec un objet JSON valide, où "description" est une SEULE chaîne de texte (jamais un objet ou une liste) :
{{
  "description": "description factuelle en 3 à 5 phrases"
}}
"""


def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def agent_vision(state: StudentSessionState) -> StudentSessionState:
    image_path = state.get("uploaded_image")

    if not image_path:
        state["vision_pending_confirmation"] = False
        return state

    response = None
    try:
        base64_image = encode_image(image_path)

        message = HumanMessage(
            content=[
                {"type": "text", "text": VISION_PROMPT.format(problem_statement=state["problem_statement"])},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                },
            ]
        )

        response = llm.invoke([message])
        content = extract_json_content(response)
        result = json.loads(content)
        description = result["description"]

        if not isinstance(description, str):
            print(f"[Vision] Avertissement : description non-string reçue, conversion forcée : {description}")
            description = json.dumps(description, ensure_ascii=False)

        vision_error = False

    except (json.JSONDecodeError, KeyError, FileNotFoundError, AttributeError, TypeError) as e:
        description = f"Erreur lors de l'analyse de l'image : {str(e)}"
        vision_error = True
        raw = response.content if response is not None else "pas de réponse reçue"
        print(f"[Vision] Erreur de parsing (réponse brute) : {raw}")

    state["vision_description_draft"] = description
    state["vision_pending_confirmation"] = True
    state["vision_confirmed"] = False
    state["_vision_error"] = vision_error

    return state


def agent_confirmation_vision(state: StudentSessionState) -> StudentSessionState:
    if state.get("_vision_error", False):
        state["image_description"] = None
        state["vision_pending_confirmation"] = False
        return state

    confirmation = interrupt({
        "type": "vision_confirmation",
        "description_draft": state["vision_description_draft"],
        "message": "Voici ce que j'ai compris de ton schéma. C'est correct ?"
    })

    if confirmation.get("confirmed", False):
        state["image_description"] = state["vision_description_draft"]
    else:
        state["image_description"] = confirmation.get("corrected_description", state["vision_description_draft"])

    state["vision_confirmed"] = True
    state["vision_pending_confirmation"] = False

    return state