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

CORRECTEUR_CLASSIQUE_PROMPT = """Tu corriges une question numérique d'un exercice technique.

Question posée : {enonce_resume}

Corrigé de référence (comparaison factuelle, ne donne jamais ce corrigé à l'étudiant) :
{corrige_reference}

Réponse de l'étudiant :
{reponse_etudiant}
Résultat final identifié : {resultat_final}

Détermine si la réponse est correcte. Accepte une tolérance raisonnable sur les arrondis (±2% de la valeur attendue est acceptable). Vérifie surtout la MÉTHODE utilisée, pas seulement le résultat final — une bonne méthode avec une petite erreur de calcul mérite un score partiel.

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "score": 0 ou 1 ou 2 ou 3,
  "justification": "justification précise en 1 phrase"
}}

Échelle : 0 = absent/hors-sujet, 1 = méthode incorrecte, 2 = bonne méthode mais résultat erroné, 3 = correct
"""


def agent_correcteur_exercice_classique(state: CorrectionState) -> CorrectionState:
    structured_answers = state.get("structured_answers")
    reference = state.get("reference_correction", "Pas de corrigé disponible.")

    if not structured_answers:
        state["phase_scores"] = None
        state["justifications"] = None
        state["needs_human_review"] = True
        return state

    phase_scores = {}
    justifications = {}

    for numero, question_data in structured_answers.items():
        prompt = CORRECTEUR_CLASSIQUE_PROMPT.format(
            enonce_resume=question_data.get("enonce_resume", ""),
            corrige_reference=reference,
            reponse_etudiant=question_data.get("reponse_etudiant", "[absent]"),
            resultat_final=question_data.get("resultat_final", "non identifié"),
        )

        try:
            response = llm.invoke(prompt)
            content = extract_json_content(response)
            result = json.loads(content)
        
            phase_scores[f"question_{numero}"] = result["score"]
            justifications[f"question_{numero}"] = result["justification"]

        except (json.JSONDecodeError, KeyError) as e:
            phase_scores[f"question_{numero}"] = 0
            justifications[f"question_{numero}"] = f"Erreur d'évaluation : {str(e)}"
            state["needs_human_review"] = True

    state["phase_scores"] = phase_scores
    state["justifications"] = justifications

    return state
