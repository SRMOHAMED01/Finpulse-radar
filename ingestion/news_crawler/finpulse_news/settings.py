# ============================================================
# Reglages Scrapy
# ============================================================
#
# OBJECTIF
# Etre un bon citoyen du web : respecter robots.txt et ne pas surcharger les sites.
#
# CE QUE TU DOIS FAIRE
# 1. Garde `ROBOTSTXT_OBEY = True`.
# 2. Mets un `DOWNLOAD_DELAY` d'au moins 1 seconde.
# 3. Definis un `USER_AGENT` honnete avec ton contact.
# 4. Active `AUTOTHROTTLE_ENABLED`.
# 5. Active le pipeline `FinpulsePipeline` dans `ITEM_PIPELINES`.
# 6. Active le cache HTTP (`HTTPCACHE_ENABLED`) pendant le developpement.
#
# VALIDATION (c'est fini quand...)
# Le spider respecte robots.txt et le delai est visible dans les logs.
#
# INDICES
# - Verifie les CGU de chaque source avant de crawler.
# ============================================================

import os

BOT_NAME = "finpulse_news"
SPIDER_MODULES = ["finpulse_news.spiders"]
NEWSPIDER_MODULE = "finpulse_news.spiders"

ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = 1.0
AUTOTHROTTLE_ENABLED = True
USER_AGENT = os.getenv("FINPULSE_USER_AGENT", "FinPulseRadarBot/0.1 (set FINPULSE_USER_AGENT with your contact)")

ITEM_PIPELINES = {
    "finpulse_news.pipelines.FinpulsePipeline": 300,
}

HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 3600
