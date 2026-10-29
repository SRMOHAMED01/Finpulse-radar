# ============================================================
# Sentiment financier
# ============================================================
#
# OBJECTIF
# Classer un article en positif, negatif ou neutre.
#
# CE QUE TU DOIS FAIRE
# 1. Commence par un modele pre-entraine financier (ex. FinBERT via transformers).
# 2. Charge le modele UNE seule fois (pas a chaque appel).
# 3. Retourne label + score de confiance.
# 4. Gere les textes longs (tronque a 512 tokens ou travaille sur le titre).
# 5. Mesure la vitesse (articles par seconde).
#
# VALIDATION (c'est fini quand...)
# Un article 'resultats en baisse' donne negatif avec une confiance raisonnable.
# ============================================================

def predict_sentiment(text: str) -> dict:
    # TODO : retourner {"label": "negative", "score": 0.91}
    raise NotImplementedError
