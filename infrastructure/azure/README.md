# Deploiement Azure

## Objectif
Mapper les composants locaux vers Azure, progressivement et a faible cout.

## Ce que tu dois faire
1. Cree un groupe de ressources et un compte de stockage ADLS Gen2 (conteneur `lakehouse`).
2. Remplace `LAKEHOUSE_PATH` par un chemin `abfss://...`.
3. Cree un Key Vault et deplace-y tous les secrets.
4. Decide : Event Hubs (endpoint Kafka) ou garder Kafka en conteneur.
5. Deploie les services avec Azure Container Apps.
6. Surveille les couts (budget d'alerte) et eteins ce qui ne sert pas.

## Validation
Les jobs Spark lisent et ecrivent dans ADLS, et aucun secret n'est dans Git.

## Indices
- Fais ca en semaine 7 seulement, une fois le local stable.
- Documente chaque commande `az` que tu utilises.

## Mapping
| Local | Azure |
|---|---|
| Kafka | Event Hubs (Kafka endpoint) |
| Spark local | Azure Databricks |
| Dossier Delta | ADLS Gen2 |
| .env | Key Vault |
| Docker Compose | Container Apps |
| Logs | Azure Monitor |
