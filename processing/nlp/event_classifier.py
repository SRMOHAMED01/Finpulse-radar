# ============================================================
# Classification des evenements
# ============================================================
#
# OBJECTIF
# Reconnaitre le type d'evenement : resultats, acquisition, licenciements, sanction, partenariat.
#
# CE QUE TU DOIS FAIRE
# 1. Commence par des regles a mots-cles (liste par type d'evenement).
# 2. Retourne `unknown` si rien ne correspond.
# 3. Garde le mot-cle qui a declenche la regle (explicabilite).
# 4. Plus tard (optionnel) : classifieur zero-shot.
#
# VALIDATION (c'est fini quand...)
# Un titre 'X rachete Y' est classe `acquisition`.
# ============================================================

EVENT_KEYWORDS = {
    "earnings": [],       # TODO : ["resultats", "earnings", "chiffre d'affaires"]
    "acquisition": [],    # TODO
    "layoffs": [],        # TODO
    "sanction": [],       # TODO
    "partnership": [],    # TODO
}


def classify_event(text: str) -> dict:
    # TODO : retourner {"event_type": "earnings", "matched": "resultats"}
    raise NotImplementedError
