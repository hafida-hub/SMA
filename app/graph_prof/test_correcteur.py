from app.agents_prof.correcteur import agent_correcteur

# Réponses de l'étudiant : mélange de bonnes réponses ET d'erreurs volontaires
structured_answers_imparfait = {
    "1.1": "BER = 10^-4, taille frame = 256 bytes.",
    "1.2": "Il faut trouver le nombre de frames avec erreur.",
    "1.3": "Data: BER, taille frame. Unknown: nombre erreurs.",
    "1.4": "",
    "1.5": "Non, je n'ai pas besoin de données supplémentaires.",  # ERREUR : oublie la conversion bytes->bits
    "2.1": "Pc = (1-BER)^L",  # incomplet, oublie Pe et Deff
    "2.2": "Non",  # n'a pas décomposé en sous-tâches
    "3.1": "Je vais calculer la probabilité puis le débit.",
    "3.2": "",
    "4": "On pourrait utiliser ça pour le wifi peut-être.",  # vague, sans vraie analogie développée
    "5": "Nerr = 100 x 0.1852 = 18.52. Deff = 83435 bps.",  # résultat correct malgré tout, sans conversion préalable montrée
    "6.1": "Oui ça semble correct.",  # pas de vraie justification chiffrée
    "6.2": "Non je ne sais pas comment faire mieux.",
    "7.1": "Oui, j'ai eu du mal avec les conversions d'unités.",
    "7.2": "Oui c'était utile pour m'organiser.",
}

corrige_reference = """
Probability of a correct bit: P(bit_ok) = 1 - BER.
Probability of a completely correct frame: Pc = (1-BER)^Lbits.
Probability of an erroneous frame: Pe = 1 - Pc.
Effective throughput formula: Deff = (Correct frames x Lbits) / T.
Important: frame size must be converted from bytes to bits before applying BER (piège classique).
Steps: 1) Calculate Pc. 2) Deduce Pe and Nerr. 3) Calculate total useful bits. 4) Divide by T.
"""

state = {
    "copy_id": "test-imparfait-1",
    "scanned_image_path": "",
    "raw_ocr_text": "",
    "detected_format": "c2pct",
    "format_confidence": 1.0,
    "format_reasoning": "",
    "structured_answers": structured_answers_imparfait,
    "reference_correction": corrige_reference,
    "_rag_found": True,
    "phase_scores": None,
    "justifications": None,
    "final_grade": None,
    "needs_human_review": False,
    "professor_validated": False,
    "professor_adjustments": None,
}

result = agent_correcteur(state)

print("=== Scores par phase ===\n")
for phase_id, score in result["phase_scores"].items():
    print(f"{phase_id} : {score}/3")
    print(f"  → {result['justifications'][phase_id]}\n")