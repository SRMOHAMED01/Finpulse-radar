# ============================================================
# Structure d'un article
# ============================================================
#
# OBJECTIF
# Definir les champs d'un article collecte, identiques au schema `news_raw.schema.json`.
#
# CE QUE TU DOIS FAIRE
# 1. Declare un champ Scrapy pour chaque propriete du schema.
# 2. Ajoute `event_id`, `content_hash`, `published_at`, `collected_at`.
# 3. Garde `raw_html` optionnel pour l'audit Bronze.
#
# VALIDATION (c'est fini quand...)
# Les champs de `NewsItem` correspondent un par un au schema JSON.
# ============================================================

import scrapy


class NewsItem(scrapy.Item):
    event_id = scrapy.Field()
    source = scrapy.Field()
    url = scrapy.Field()
    title = scrapy.Field()
    # TODO : body, published_at, collected_at, content_hash, language, raw_html
