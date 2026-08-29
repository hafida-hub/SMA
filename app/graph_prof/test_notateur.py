from app.agents_prof.notateur import agent_notateur

# Reprend les scores obtenus sur la copie imparfaite du test précédent
phase_scores_imparfait = {
    "phase_1": 2, "phase_2": 1, "phase_3": 1, "phase_4": 1,
    "phase_5": 2, "phase_6": 1, "phase_7": 2,
}
justifications_imparfait = {
    "phase_1": "Données identifiées mais modélisation incomplète.",
    "phase_2": "Formule Pc correcte mais Pe et décomposition manquants.",
    "phase_3": "Étapes vagues, pas de représentation visuelle claire.",
    "phase_4": "Application mentionnée mais peu développée.",
    "phase_5": "Résultats présentés sans méthode détaillée.",
    "phase_6": "Pas de réflexion critique sur l'optimalité.",
    "phase_7": "Difficulté identifiée, structure jugée utile.",
}

state = {
    "copy_id": "test-notateur-1",
    "scanned_image_path": "",
    "raw_ocr_text": "",
    "detected_format": "c2pct",
    "format_confidence": 1.0,
    "format_reasoning": "",
    "structured_answers": {},
    "reference_correction": "",
    "_rag_found": True,
    "phase_scores": phase_scores_imparfait,
    "justifications": justifications_imparfait,
    "final_grade": None,
    "needs_human_review": False,
    "professor_validated": False,
    "professor_adjustments": None,
}

result = agent_notateur(state)

print(f"=== Note finale : {result['final_grade']}/20 ===\n")
print(f"needs_human_review : {result['needs_human_review']}\n")
print("=== Feedback structuré ===\n")
for item in result["professor_adjustments"]["feedback_structure"]:
    print(f"{item['phase']} — {item['score']}")
    print(f"  {item['commentaire']}\n")