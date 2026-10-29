# FinPulse Radar

Plateforme Data Engineering & Cloud : collecte des actualites financieres et des cours boursiers,
detecte les evenements, analyse le sentiment et rapproche les news des variations de cours.

> Une correlation temporelle ne prouve PAS une causalite. La plateforme presente des indices, pas des certitudes.

## Comment utiliser ce dossier
1. Lis `START_HERE.md` (l'ordre dans lequel remplir les fichiers).
2. Lis `docs/ROADMAP.md` (8 semaines, tache par tache).
3. Ouvre chaque fichier : l'en-tete en commentaire te dit OBJECTIF, CE QUE TU DOIS FAIRE, VALIDATION.
4. Remplace les `TODO` par ton code, un fichier a la fois.

## Architecture (6 couches)
Sources -> Ingestion (Scrapy/Playwright/API) -> Kafka -> Spark + NLP -> Delta Lake (Bronze/Silver/Gold) -> FastAPI/OpenSearch/Power BI

## TODO README final (semaine 8)
- [ ] Schema d'architecture
- [ ] Commandes pour lancer le projet en local (`make up`)
- [ ] Captures du dashboard
- [ ] Metriques mesurees (latence, debit, taux de doublons)
- [ ] Limites connues et pistes d'amelioration
