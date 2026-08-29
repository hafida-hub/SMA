from app.graph_prof.build_graph_prof import build_correction_graph
from langgraph.types import Command

texte_rdm = """
RESOLVER EL SIGUIENTE PROBLEMA
Tenemos una Seccion DOBLE T con los siguientes datos: altura total h = 56 cm;
base b1 = 46 cm (ala superior) y b2 = 45 cm (ala inferior);
espesores: e1 = 3 cm (superior), e2 = 8 cm (inferior) y e3 = 8 cm (alma).
1) Perimetro total de la seccion.
Respuesta: perimetro = (56-3-8)*2 + 46+45 = 2*45 + 91 = 90+91 = 278 cm

2) Area total de la seccion.
Respuesta: A = 46*3 = 138 cm2 (ala superior)
A2 = 2*(56-3-8)*8 = 2*45*8 = 720 cm2 -- calculo con error probable
Area total aproximada = 360 cm2

3) No se calculo el centro de gravedad correctamente, faltan datos.

4) Momento de inercia no calculado.
"""

corrige_reference = "Corrigé non disponible pour cet exemple de test — l'agent devrait s'appuyer sur ses connaissances générales de RDM via le prompt, ou signaler l'absence de corrigé selon la config RAG."

app_graph = build_correction_graph()
config = {"configurable": {"thread_id": "test-rdm-classique"}}

state = {
    "thread_id": "test-rdm-classique",
    "copy_id": "rdm-test-1",
    "problem_statement": "Calcul de section en double T : périmètre, aire, centre de gravité, moment d'inertie",
    "scanned_image_path": "",
    "raw_ocr_text": texte_rdm,
    "detected_format": None,
    "format_confidence": None,
    "format_reasoning": None,
    "structured_answers": None,
    "reference_correction": corrige_reference,
    "_rag_found": True,
    "phase_scores": None,
    "justifications": None,
    "final_grade": None,
    "needs_human_review": False,
    "professor_validated": False,
    "professor_adjustments": None,
}

print("=== Traitement de la copie RDM (format exercice classique) ===\n")
result = app_graph.invoke(state, config=config)

interrupt_data = result.get("__interrupt__")
if interrupt_data:
    payload = interrupt_data[0].value
    print(f"Format détecté : {result.get('detected_format')}")
    print(f"Note proposée : {payload.get('final_grade')}/20\n")
    for item in payload.get("feedback", []):
          print(f"[key={item.get('key')}] {item['phase']} : {item['score']} — {item['commentaire']}\n")

    final = app_graph.invoke(Command(resume={"approved": True}), config=config)
    print(f"Validé : {final.get('professor_validated')}, note finale : {final.get('final_grade')}")
else:
    print("Pas d'interruption — vérifier le routage (format probablement non reconnu ou review manuelle déclenchée)")
    print(result)