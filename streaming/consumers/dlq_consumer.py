# ============================================================
# Lecteur de la dead-letter queue
# ============================================================
#
# OBJECTIF
# Voir et diagnostiquer les messages qui ont echoue, sans bloquer le reste.
#
# CE QUE TU DOIS FAIRE
# 1. Cree un `Consumer` sur `processing.dlq` avec un `group.id` dedie.
# 2. Affiche pour chaque message : topic d'origine, raison, extrait du payload.
# 3. Ajoute un compteur d'erreurs par raison.
# 4. Bonus : ecris un script de rejeu qui renvoie les messages corriges.
#
# VALIDATION (c'est fini quand...)
# Un message invalide envoye par le producer apparait ici avec sa raison.
# ============================================================

from confluent_kafka import Consumer


def main():
    consumer = Consumer({
        "bootstrap.servers": "localhost:9092",
        "group.id": "dlq-inspector",
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe(["processing.dlq"])
    # TODO : boucle poll(1.0), afficher, gerer KafkaError
    raise NotImplementedError


if __name__ == "__main__":
    main()
