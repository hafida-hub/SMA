import json
from collections import defaultdict
from langchain_google_genai import ChatGoogleGenerativeAI
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import CorrectionRecord
from app.agents_prof.correcteur import PHASES
from app.config import GOOGLE_API_KEY
from app.agents.json_utils import extract_json_content

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY,
    temperature=0.3,
)

CONSEILLER_PROMPT = """Tu es un conseiller pédagogique. Tu analyses les résultats agrégés d'une classe sur un exercice, phase par phase (méthodologie C2PCT), et tu identifies les difficultés collectives.

Statistiques par phase (sur {nb_copies} copies) :
{stats_par_phase}

Pour chaque phase où la moyenne est basse (en dessous de 1.5/3) ou le taux d'échec (score 0-1) est élevé (au-dessus de 40%), rédige une recommandation concrète pour le professeur : quoi retravailler en cours, quel type d'erreur semble récurrent.

Réponds UNIQUEMENT avec un objet JSON valide :
{{
  "phases_problematiques": [
    {{"phase": "nom de la phase", "moyenne": nombre, "taux_echec_pct": nombre, "recommandation": "texte"}}
  ],
  "synthese_generale": "résumé en 2-3 phrases de l'état général de la classe sur cet exercice"
}}
"""


def compute_class_statistics(problem_id: str) -> dict:
    """Calcule moyenne et taux d'échec par phase, à partir des copies en base."""
    db: Session = SessionLocal()
    try:
        records = db.query(CorrectionRecord).filter(
            CorrectionRecord.copy_id.like(f"%{problem_id}%"),
            CorrectionRecord.phase_scores.isnot(None),
        ).all()
    finally:
        db.close()

    if not records:
        return {"nb_copies": 0, "stats": {}}

    scores_by_phase = defaultdict(list)
    for record in records:
        if record.phase_scores:
            for phase_id, score in record.phase_scores.items():
                scores_by_phase[phase_id].append(score)

    stats = {}
    for phase_id, scores in scores_by_phase.items():
        moyenne = sum(scores) / len(scores)
        taux_echec = sum(1 for s in scores if s <= 1) / len(scores) * 100
        stats[phase_id] = {
            "nom": PHASES.get(phase_id, {}).get("nom", phase_id),
            "moyenne": round(moyenne, 2),
            "taux_echec_pct": round(taux_echec, 1),
            "nb_copies": len(scores),
        }

    return {"nb_copies": len(records), "stats": stats}


def agent_conseiller_pedagogique(problem_id: str) -> dict:
    """Agent autonome, appelé à la demande (pas un nœud du graphe de correction)."""
    class_stats = compute_class_statistics(problem_id)

    if class_stats["nb_copies"] == 0:
        return {
            "phases_problematiques": [],
            "synthese_generale": "Aucune copie corrigée n'est encore disponible pour cet exercice.",
        }

    stats_texte = "\n".join([
        f"- {info['nom']} : moyenne {info['moyenne']}/3, taux d'échec {info['taux_echec_pct']}% (sur {info['nb_copies']} copies)"
        for info in class_stats["stats"].values()
    ])

    prompt = CONSEILLER_PROMPT.format(
        nb_copies=class_stats["nb_copies"],
        stats_par_phase=stats_texte,
    )

    try:
        response = llm.invoke(prompt)
        content = extract_json_content(response)
        result = json.loads(content)
    except (json.JSONDecodeError, KeyError) as e:
        result = {
            "phases_problematiques": [],
            "synthese_generale": f"Erreur d'analyse : {str(e)}",
        }

    result["statistiques_brutes"] = class_stats["stats"]
    result["nb_copies_analysees"] = class_stats["nb_copies"]
    return result
