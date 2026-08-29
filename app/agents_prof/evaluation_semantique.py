from sentence_transformers import SentenceTransformer, util
from app.agents_prof.reference_examples import REFERENCE_EXAMPLES

model = SentenceTransformer("all-MiniLM-L6-v2")


def classify_single_text(text: str, phase_id: str) -> dict:
    """Classifie un seul texte (une seule sous-réponse) par plus proche voisin."""
    if phase_id not in REFERENCE_EXAMPLES:
        return {"closest_level": None, "similarity": None}

    if not text or not text.strip():
        return {"closest_level": 0, "similarity": 1.0, "matched_example": "Réponse vide"}

    exemples = REFERENCE_EXAMPLES[phase_id]["exemples"]
    text_vector = model.encode(text, convert_to_tensor=True)

    best_level = None
    best_similarity = -1
    best_example = None

    for level, example_text in exemples.items():
        example_vector = model.encode(example_text, convert_to_tensor=True)
        similarity = util.cos_sim(text_vector, example_vector).item()

        if similarity > best_similarity:
            best_similarity = similarity
            best_level = level
            best_example = example_text

    return {
        "closest_level": best_level,
        "similarity": round(best_similarity, 3),
        "matched_example": best_example,
    }


def classify_by_similarity(student_answers: dict, phase_id: str) -> dict:
    """
    Classifie CHAQUE sous-question séparément (au lieu de concaténer),
    puis agrège par la MOYENNE des niveaux détectés — évite qu'une sous-réponse
    négative ("je ne sais pas") dilue une sous-réponse positive dans le même vecteur.

    student_answers : dict {question_id: texte_reponse}, ex: {"6.1": "...", "6.2": "..."}
    """
    if phase_id not in REFERENCE_EXAMPLES:
        return {"closest_level": None, "similarity": None, "details": {}}

    per_question_results = {}
    for question_id, text in student_answers.items():
        per_question_results[question_id] = classify_single_text(text, phase_id)

    levels = [r["closest_level"] for r in per_question_results.values() if r["closest_level"] is not None]

    if not levels:
        return {"closest_level": None, "similarity": None, "details": per_question_results}

    # Agrégation par moyenne arrondie (chaque sous-question pèse autant)
    aggregated_level = int(sum(levels) / len(levels) + 0.5)
    avg_similarity = round(sum(r["similarity"] for r in per_question_results.values()) / len(per_question_results), 3)

    return {
        "closest_level": aggregated_level,
        "similarity": avg_similarity,
        "details": per_question_results,
    }
