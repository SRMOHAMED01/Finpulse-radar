# ============================================================
# Tests de qualite des donnees
# ============================================================
#
# OBJECTIF
# Verifier automatiquement que Silver est fiable.
#
# CE QUE TU DOIS FAIRE
# 1. Aucun `event_id` duplique.
# 2. Aucun `published_at` dans le futur.
# 3. Aucun prix <= 0, high >= low partout.
# 4. Fraicheur : derniere ligne recente.
# 5. Taux de lignes en quarantaine sous un seuil.
#
# VALIDATION (c'est fini quand...)
# Chaque regle est un test qui echoue si les donnees sont mauvaises.
# ============================================================

import pytest


@pytest.mark.skip(reason="TODO")
def test_no_duplicate_event_ids():
    pass
