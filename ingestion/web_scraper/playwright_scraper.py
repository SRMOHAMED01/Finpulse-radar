# ============================================================
# Scraper Playwright (pages dynamiques)
# ============================================================
#
# OBJECTIF
# Recuperer les pages qui n'affichent leur contenu qu'apres execution de JavaScript.
#
# CE QUE TU DOIS FAIRE
# 1. Utilise Playwright seulement si Scrapy ne voit pas le contenu (verifie d'abord).
# 2. Ouvre la page en mode headless, attends le selecteur de l'article avec `wait_for_selector`.
# 3. Extrais titre, texte, date comme pour le spider Scrapy (meme format).
# 4. Ajoute un delai poli entre pages et un timeout.
# 5. Retourne le meme dictionnaire que `NewsItem`.
#
# VALIDATION (c'est fini quand...)
# Une page chargee en JS donne un article complet au meme format que Scrapy.
#
# INDICES
# - Installe les navigateurs : `playwright install chromium`.
# ============================================================

from playwright.sync_api import sync_playwright


def scrape_article(url: str) -> dict:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=30000)
        # TODO 1 : page.wait_for_selector("...")
        # TODO 2 : extraire title, body, published_at
        browser.close()
    raise NotImplementedError


if __name__ == "__main__":
    # TODO : teste avec une URL
    pass
