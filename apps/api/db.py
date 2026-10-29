# ============================================================
# Connexion PostgreSQL
# ============================================================
#
# OBJECTIF
# Centraliser l'acces a la base de donnees.
#
# CE QUE TU DOIS FAIRE
# 1. Lis les variables POSTGRES_* depuis l'environnement.
# 2. Cree une fonction `get_conn()` (ou un pool).
# 3. Ajoute une fonction `query(sql, params)` avec requetes parametrees (jamais de f-string dans le SQL).
# 4. Cree les tables de service (resultats Gold exposes a l'API) dans un script SQL.
#
# VALIDATION (c'est fini quand...)
# Une requete `SELECT 1` fonctionne depuis l'API.
# ============================================================

import os


def get_conn():
    # TODO : psycopg2.connect(...) avec les variables d'environnement
    raise NotImplementedError


def query(sql: str, params: tuple = ()):
    # TODO
    raise NotImplementedError
