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

import json

from processing.local_pipeline import run_pipeline
from scripts.generate_demo_data import generate


def test_synthetic_silver_tables_satisfy_quality_rules(tmp_path):
    generate(tmp_path)
    counts = run_pipeline(tmp_path)
    silver = tmp_path / "lakehouse" / "silver"
    news = [json.loads(line) for line in (silver / "news.jsonl").read_text(encoding="utf-8").splitlines()]
    prices = [json.loads(line) for line in (silver / "market_prices.jsonl").read_text(encoding="utf-8").splitlines()]

    assert counts["silver_news"] == len({row["event_id"] for row in news})
    assert all(row["published_at"] <= row["collected_at"] for row in news)
    assert all(row["open"] > 0 and row["high"] > 0 and row["low"] > 0 and row["close"] > 0 for row in prices)
    assert all(row["high"] >= row["low"] and row["volume"] >= 0 for row in prices)
