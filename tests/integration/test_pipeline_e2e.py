# ============================================================
# Test de bout en bout
# ============================================================
#
# OBJECTIF
# Prouver qu'une news traverse tout le pipeline.
#
# CE QUE TU DOIS FAIRE
# 1. Publie un article de test dans `news.raw`.
# 2. Lance les jobs Bronze puis Silver.
# 3. Verifie que l'article est en Silver.
# 4. Republie-le : verifie qu'il n'y a PAS de doublon.
# 5. Publie un message invalide : verifie qu'il arrive dans la DLQ.
#
# VALIDATION (c'est fini quand...)
# Les 3 scenarios (nominal, doublon, erreur) passent.
# ============================================================

import pytest


@pytest.mark.skip(reason="TODO : necessite docker compose up")
def test_news_flows_to_silver():
    pass
