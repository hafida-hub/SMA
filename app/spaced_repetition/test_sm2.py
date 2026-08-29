from app.spaced_repetition.sm2 import RevisionItem, compute_next_revision

print("=== Scénario 1 : bonnes réponses répétées ===\n")
item = RevisionItem()
for cycle in range(1, 6):
    item = compute_next_revision(item, quality=5)
    print(f"Cycle {cycle} : intervalle = {item.interval_days} jours, EF = {item.easiness_factor}, répétitions = {item.repetitions}")

print("\n=== Scénario 2 : bonne puis mauvaise réponse (oubli) ===\n")
item = RevisionItem()
item = compute_next_revision(item, quality=5)
print(f"Après bonne réponse : intervalle = {item.interval_days} jours")
item = compute_next_revision(item, quality=5)
print(f"Après 2e bonne réponse : intervalle = {item.interval_days} jours")
item = compute_next_revision(item, quality=1)
print(f"Après échec : intervalle = {item.interval_days} jours (doit revenir à 1)")