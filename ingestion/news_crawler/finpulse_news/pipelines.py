# ============================================================
# Pipeline Scrapy : nettoyage + dedoublonnage + sortie
# ============================================================
#
# OBJECTIF
# Valider chaque article avant de l'envoyer plus loin.
#
# CE QUE TU DOIS FAIRE
# 1. Dans `process_item`, rejette (`DropItem`) un article sans titre ou sans URL.
# 2. Garde un `set` des `event_id` deja vus pour ignorer les doublons de la session.
# 3. Ecris l'article en JSON dans `data/raw/news/AAAA-MM-JJ/` (Bronze local, semaine 1).
# 4. Semaine 3 : remplace l'ecriture fichier par un envoi Kafka (voir `streaming/producers`).
#
# VALIDATION (c'est fini quand...)
# Lancer le spider 2 fois de suite ne produit aucun doublon.
# ============================================================

from scrapy.exceptions import DropItem


class FinpulsePipeline:
    def open_spider(self, spider):
        self.seen = set()
        # TODO : ouvrir le fichier de sortie ou creer le producer Kafka

    def process_item(self, item, spider):
        # TODO 1 : valider champs obligatoires -> DropItem
        # TODO 2 : ignorer si item['event_id'] deja dans self.seen
        # TODO 3 : ecrire / publier
        return item

    def close_spider(self, spider):
        # TODO : fermer proprement
        pass
