from app.agents_prof.detecteur_format import agent_detecteur_format

# --- Texte 1 : la copie RDM (OCR Tesseract réel, 64% de confiance) ---
texte_rdm = """
RESOLVER EL SIGUIENTE PROBLEMA USANDO LA HERRAMIENTA CHAABI
Tenemos una Seccion DOBLE T con los siguientes datos: una altura total h = 56 cm;
base b1 = 46 cm (el ala superior) y b2 = 45 cm (el ala inferior);
espesores: e1 = 3 cm (superior), e2 = 8 cm (inferior) y e3 = 8 cm (alma).
Se pide calcular:
1) El perimetro total de la seccion: cm
2) El area total de la seccion: cm2
3) La distancia del Centro de Gravedad:
a) del conjunto al eje horizontal: mm
b) del conjunto al eje vertical: mm
4) El Momento de Inercia de la seccion alrededor del eje horizontal: cm4
5) El Momento de Inercia alrededor del eje vertical: cm4
6) Espesor min. del alma necesario para que el momento de inercia sea mayor o igual a 108.000 cm4
"""

# --- Texte 2 : exemple C2PCT (exercice réseau BER/MTU) ---
texte_c2pct = """
Part 1
1.1- Write all the information given in the exercise's statement.
Then divide them into Problem Data and Question Data:
1.2- Let's analyze the question: what is asked of you in the exercise?
1.3- From the information presented, what is the important information needed?
1.4- What would be a representation of the problem?
1.5- Do you need any additional data that has not been given to you?
Part 2
2.1- Do you need any additional formula, technic, rule to solve the problem?
2.2- Can your task be broken down into several mini-tasks?
Part 3
3.1- Use your words to describe the steps you are going to follow
3.2- Draw a representation to describe the steps
Part 4
4- What other problems would you solve with the solution you gave?
Part 5
5- It is time to answer the question: write the solution
Part 6
6.1- Does the result you obtained make sense?
6.2- Is your solution the best?
Part 7
7.1. Was it difficult for you to understand what is being asked?
7.2. Did you find it helpful to follow this structure?
"""

for label, texte in [("RDM (attendu: exercice_classique)", texte_rdm), ("C2PCT (attendu: c2pct)", texte_c2pct)]:
    print(f"=== {label} ===\n")
    state = {
        "copy_id": "test",
        "scanned_image_path": "",
        "raw_ocr_text": texte,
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
    result = agent_detecteur_format(state)
    print(f"detected_format = {result['detected_format']}")
    print(f"confidence = {result['format_confidence']}")
    print(f"reasoning = {result['format_reasoning']}")
    print(f"needs_human_review = {result['needs_human_review']}\n")