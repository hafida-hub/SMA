from langgraph.types import Command
from app.graph_prof.build_graph_prof import build_correction_graph

texte_copie_imparfaite = """
Part 1
1.1- BER = 10^-4, taille frame = 256 bytes.
1.2- Il faut trouver le nombre de frames avec erreur.
1.3- Data: BER, taille frame. Unknown: nombre erreurs.
1.4-
1.5- Non, je n'ai pas besoin de données supplémentaires.
Part 2
2.1- Pc = (1-BER)^L
2.2- Non
Part 3
3.1- Je vais calculer la probabilité puis le débit.
3.2-
Part 4
4- On pourrait utiliser ça pour le wifi peut-être.
Part 5
5- Nerr = 100 x 0.1852 = 18.52. Deff = 83435 bps.
Part 6
6.1- Oui ça semble correct.
6.2- Non je ne sais pas comment faire mieux.
Part 7
7.1- Oui, j'ai eu du mal avec les conversions d'unités.
7.2- Oui c'était utile pour m'organiser.
"""

app_graph = build_correction_graph()
config = {"configurable": {"thread_id": "pipeline-test-1"}}

state = {
    "copy_id": "pipeline-test-1",
    "problem_statement": "Calculer le nombre de frames erronées et le débit effectif avec BER",
    "scanned_image_path": "",
    "raw_ocr_text": texte_copie_imparfaite,
    "detected_format": None,
    "format_confidence": None,
    "format_reasoning": None,
    "structured_answers": None,
    "reference_correction": None,
    "_rag_found": False,
    "phase_scores": None,
    "justifications": None,
    "final_grade": None,
    "needs_human_review": False,
    "professor_validated": False,
    "professor_adjustments": None,
}

print("=== Exécution jusqu'au HITL de validation ===\n")
result = app_graph.invoke(state, config=config)

if result.get("__interrupt__"):
    interrupt_data = result["__interrupt__"][0].value
    print(f"Note proposée : {interrupt_data['final_grade']}/20")
    print(f"Feedback : {interrupt_data['feedback']}\n")

    print("=== Le prof valide tel quel ===\n")
    final_result = app_graph.invoke(Command(resume={"approved": True}), config=config)
    print(f"Note finale enregistrée : {final_result['final_grade']}/20")
    print(f"professor_validated : {final_result['professor_validated']}")
else:
    print("Pas d'interruption — vérifie needs_human_review :", result.get("needs_human_review"))
    print(result)