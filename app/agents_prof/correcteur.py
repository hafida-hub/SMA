import json
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import GOOGLE_API_KEY
from app.graph_prof.state import CorrectionState
from app.agents_prof.evaluation_semantique import classify_by_similarity
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    max_tokens=3000,
)

ECHELLE = {
    "0": "Non acquis : pas de réponse ou hors-sujet",
    "1": "En cours : réponse partielle, manque de clarté, ou omet des éléments clés",
    "2": "Acquis : répond correctement à l'attente principale",
    "3": "Expert : réponse bien argumentée, démontre une compréhension approfondie",
}

PHASES_SEMANTIQUES = {"phase_6", "phase_7"}

PHASES = {
    "phase_1": {
        "questions": ["1.1", "1.2", "1.3", "1.4", "1.5"],
        "nom": "Données et planification",
        "criteres": "Sépare données du problème vs données de la question, identifie les conditions, modélise le problème, détecte les données manquantes à calculer.",
        "ancree": True,
    },
    "phase_2": {
        "questions": ["2.1", "2.2"],
        "nom": "Décomposition et organisation",
        "criteres": "Identifie les formules/règles nécessaires, découpe la tâche principale en sous-tâches gérables.",
        "ancree": True,
    },
    "phase_3": {
        "questions": ["3.1", "3.2"],
        "nom": "Structuration de la pensée",
        "criteres": "Formule clairement les étapes de résolution, avec ses propres mots, puis les représente visuellement.",
        "ancree": True,
    },
    "phase_4": {
        "questions": ["4"],
        "nom": "Transfert et généralisation",
        "criteres": "Imagine d'autres contextes/situations réelles où la solution s'appliquerait, fait des analogies avec des problèmes similaires.",
        "ancree": False,
    },
    "phase_5": {
        "questions": ["5"],
        "nom": "Communication de la solution",
        "criteres": "Synthèse finale et rédaction formelle et structurée de la solution. Cette phase est une SYNTHÈSE : elle ne doit PAS répéter en détail tous les calculs déjà justifiés dans les phases précédentes, mais présenter clairement le résultat final de façon structurée.",
        "ancree": True,
    },
    "phase_6": {
        "questions": ["6.1", "6.2"],
        "nom": "Auto-évaluation et créativité",
        "criteres": "Vérifie la cohérence du résultat par rapport à la question initiale, réflexion critique sur si la solution est optimale.",
        "ancree": False,
    },
    "phase_7": {
        "questions": ["7.1", "7.2"],
        "nom": "Réflexion finale et métacognition",
        "criteres": "Identifie ses propres difficultés de compréhension, justifie l'utilité de la structure C2PCT.",
        "ancree": False,
    },
}

CORRECTEUR_PROMPT_ANCREE = """Tu évalues la phase "{nom}" d'une copie d'étudiant suivant la méthodologie C2PCT.

Ce que l'étudiant a déjà démontré dans les phases précédentes de cette même copie (NE PAS exiger la répétition de ces éléments dans la phase actuelle) :
{contexte_precedent}

Critères attendus pour cette phase précise :
{criteres}

Échelle de notation :
{echelle}

Corrigé de référence pour cet exercice (sert d'ancrage factuel, ne donne PAS ce corrigé à l'étudiant, sert uniquement à toi pour juger) :
{corrige_reference}

Réponse(s) de l'étudiant pour cette phase :
{reponses_etudiant}

Attribue un niveau (0 à 3) en comparant la réponse de l'étudiant aux critères ET au corrigé de référence, EN TENANT COMPTE de ce qui a déjà été démontré dans les phases précédentes. Sois précis : une réponse incomplète ou qui omet un élément clé propre à CETTE phase doit être notée en dessous de 3.

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "score": 0 à 3,
  "justification": "justification précise en 1-2 phrases, citant ce qui manque ou est correct"
}}
"""

CORRECTEUR_PROMPT_OUVERTE = """Tu évalues la phase "{nom}" d'une copie d'étudiant suivant la méthodologie C2PCT.

Ce que l'étudiant a déjà démontré dans les phases précédentes de cette même copie :
{contexte_precedent}

Cette phase n'a PAS de réponse unique attendue — évalue la qualité et la sincérité du raisonnement, pas la conformité à une réponse précise.

Critères attendus pour cette phase :
{criteres}

Échelle de notation :
{echelle}

Contexte de l'exercice (pour juger la pertinence de la réponse) :
{corrige_reference}

Réponse(s) de l'étudiant pour cette phase :
{reponses_etudiant}

Attribue un niveau (0 à 3) selon la profondeur et la pertinence du raisonnement, pas selon une réponse "correcte" unique.

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "score": 0 à 3,
  "justification": "justification précise en 1-2 phrases"
}}
"""


def combine_scores(llm_score: int, semantic_result: dict) -> dict:
    semantic_score = semantic_result.get("closest_level")

    if semantic_score is None:
        return {"final_score": llm_score, "divergence": False}

    ecart = abs(llm_score - semantic_score)

    if ecart >= 2:
        final_score = round((llm_score + semantic_score) / 2)
        return {"final_score": final_score, "divergence": True, "semantic_score": semantic_score}

    return {"final_score": llm_score, "divergence": False, "semantic_score": semantic_score}


def agent_correcteur(state: CorrectionState) -> CorrectionState:
    structured_answers = state.get("structured_answers")
    reference = state.get("reference_correction", "Pas de corrigé disponible.")

    if not structured_answers:
        state["phase_scores"] = None
        state["justifications"] = None
        state["needs_human_review"] = True
        return state

    phase_scores = {}
    justifications = {}
    all_previous_answers = ""
    any_divergence = False

    for phase_id, phase_info in PHASES.items():
        reponses = "\n".join([
            f"{q}: {structured_answers.get(q, '[absent]')}"
            for q in phase_info["questions"]
        ])

        template = CORRECTEUR_PROMPT_ANCREE if phase_info["ancree"] else CORRECTEUR_PROMPT_OUVERTE

        prompt = template.format(
            nom=phase_info["nom"],
            criteres=phase_info["criteres"],
            echelle="\n".join([f"{k} - {v}" for k, v in ECHELLE.items()]),
            corrige_reference=reference,
            reponses_etudiant=reponses,
            contexte_precedent=all_previous_answers or "Aucune phase précédente (première phase de la copie).",
        )

        try:
            response = llm.invoke(prompt)
            content = extract_json_content(response)
            result = json.loads(content)
            llm_score = result["score"]
            justification = result["justification"]

            if phase_id in PHASES_SEMANTIQUES:
                # Dict {question_id: texte} — chaque sous-question classifiée séparément
                reponses_dict = {
                    q: structured_answers.get(q, "") for q in phase_info["questions"]
                }
                semantic_result = classify_by_similarity(reponses_dict, phase_id)
                combined = combine_scores(llm_score, semantic_result)

                phase_scores[phase_id] = combined["final_score"]
                justification += f" [Analyse sémantique : niveau {semantic_result.get('closest_level')}, similarité moyenne {semantic_result.get('similarity')}]"
                if combined.get("divergence"):
                    justification += " ⚠️ Divergence entre jugement LLM et sémantique — à vérifier."
                    any_divergence = True
            else:
                phase_scores[phase_id] = llm_score

            justifications[phase_id] = justification

        except (json.JSONDecodeError, KeyError) as e:
            phase_scores[phase_id] = 0
            justifications[phase_id] = f"Erreur d'évaluation automatique : {str(e)}"
            state["needs_human_review"] = True

        all_previous_answers += f"\n[{phase_id} - {phase_info['nom']}]\n{reponses}\n"

    state["phase_scores"] = phase_scores
    state["justifications"] = justifications

    if any_divergence:
        state["needs_human_review"] = True

    return state
