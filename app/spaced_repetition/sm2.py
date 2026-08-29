from dataclasses import dataclass


@dataclass
class RevisionItem:
    repetitions: int = 0
    easiness_factor: float = 2.5
    interval_days: int = 0


def compute_next_revision(item: RevisionItem, quality: int) -> RevisionItem:
    """
    Applique l'algorithme SM-2 (Wozniak, 1987), fondé sur la courbe de
    l'oubli d'Ebbinghaus.

    quality : note de 0 à 5 sur la qualité de la réponse de l'étudiant
      0-2 = mauvaise réponse (échec, oubli) -> reset de la progression
      3-5 = bonne réponse -> l'intervalle de révision s'allonge
    """
    if quality < 3:
        new_repetitions = 0
        new_interval = 1
    else:
        if item.repetitions == 0:
            new_interval = 1
        elif item.repetitions == 1:
            new_interval = 6
        else:
            new_interval = round(item.interval_days * item.easiness_factor)
        new_repetitions = item.repetitions + 1

    new_ef = item.easiness_factor + (
        0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    )
    new_ef = max(1.3, new_ef)

    return RevisionItem(
        repetitions=new_repetitions,
        easiness_factor=round(new_ef, 2),
        interval_days=new_interval,
    )