REFERENCE_EXAMPLES = {
    "phase_6": {
        "nom": "Auto-évaluation et créativité",
        "exemples": {
            0: "Je ne sais pas.",
            1: "Oui ça semble correct.",
            2: "Oui, le résultat est cohérent car le débit effectif (83 kbps) est logiquement inférieur au débit brut (102 kbps), ce qui correspond à la perte de paquets attendue.",
            3: "Oui, le résultat est cohérent : la perte de 18.5% des trames explique l'écart entre débit brut et effectif. Une alternative aurait été d'utiliser l'approximation de Poisson pour simplifier le calcul de Pc, ce qui aurait donné un résultat très proche avec moins de complexité de calcul.",
        },
    },
    "phase_7": {
        "nom": "Réflexion finale et métacognition",
        "exemples": {
            0: "Non, pas de difficulté.",
            1: "Oui c'était difficile.",
            2: "Oui, j'ai eu du mal avec la conversion d'unités entre bytes et bits, c'est facile de l'oublier.",
            3: "Oui, la conversion bytes/bits était le piège principal — sans la structure C2PCT qui m'a forcé à lister les données manquantes en Phase 1, j'aurais probablement appliqué directement le BER sur 256 au lieu de 2048, ce qui aurait faussé tout le calcul en aval.",
        },
    },
}
