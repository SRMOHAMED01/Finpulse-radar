# ============================================================
# Spider d'actualites
# ============================================================
#
# OBJECTIF
# Explorer UNE source autorisee et extraire titre, texte, date, URL.
#
# CE QUE TU DOIS FAIRE
# 1. Choisis une source dont les CGU et robots.txt autorisent le crawl.
# 2. Mets son URL de depart dans `start_urls`.
# 3. Dans `parse`, suis les liens vers les articles avec `response.follow`.
# 4. Dans `parse_article`, extrait titre, corps, date de publication avec des selecteurs CSS.
# 5. Convertis la date en UTC ISO, calcule `event_id` et `content_hash` (voir `ingestion/common/ids.py`).
# 6. Retourne un `NewsItem`.
# 7. Teste avec `scrapy crawl news -O out.json` et ouvre le JSON.
#
# VALIDATION (c'est fini quand...)
# 100 articles propres dans `out.json`, sans champ vide dans title/url/published_at.
#
# INDICES
# - Teste tes selecteurs dans `scrapy shell <url>`.
# - Si la page a besoin de JavaScript, passe par `ingestion/web_scraper/`.
# ============================================================

import scrapy

from finpulse_news.items import NewsItem


class NewsSpider(scrapy.Spider):
    name = "news"
    allowed_domains = []  # TODO : ex. ["exemple-news.com"]
    start_urls = []       # TODO : page liste des articles

    def parse(self, response):
        # TODO 1 : pour chaque lien d'article -> yield response.follow(lien, self.parse_article)
        # TODO 2 : pagination (page suivante)
        pass

    def parse_article(self, response):
        item = NewsItem()
        # TODO : remplir item (title, body, published_at, url, source, ...)
        yield item
