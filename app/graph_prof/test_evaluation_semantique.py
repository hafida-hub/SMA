from app.agents_prof.evaluation_semantique import classify_by_similarity

tests_phase_7 = [
    ("Non", "attendu : niveau bas"),
    ("Oui, la conversion d'unités m'a posé problème.", "attendu : niveau moyen (2)"),
    ("Oui, la conversion bytes/bits était le vrai piège de cet exercice — sans la structure C2PCT et son obligation de lister les données manquantes dès la Phase 1, j'aurais sûrement fait l'erreur d'appliquer le taux d'erreur directement sur 256 au lieu de 2048 bits.", "attendu : niveau haut (3)"),
]

print("=== Test classification sémantique — Phase 7 ===\n")
for reponse, attendu in tests_phase_7:
    result = classify_by_similarity(reponse, "phase_7")
    print(f"Réponse : {reponse[:60]}...")
    print(f"  → Niveau détecté : {result['closest_level']} (similarité: {result['similarity']}) — {attendu}")
    print(f"  → Exemple le plus proche : {result['matched_example'][:60]}...\n")