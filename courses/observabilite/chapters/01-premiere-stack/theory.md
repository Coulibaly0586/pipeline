## Surveiller ou observer

Surveiller, c'est vérifier ce qu'on sait déjà devoir vérifier : « le site répond-il ? ». **Observer**, c'est pouvoir répondre à une question qu'on n'avait pas prévue : « pourquoi les ajouts de notes sont-ils lents depuis 14 h, et seulement sur un serveur ? ». Trois sources de données s'y complètent :

| | Ce que c'est | Ce qu'on en tire | Outil du cours |
|---|---|---|---|
| **Métriques** | des nombres dans le temps | tendances, seuils, alertes, peu coûteux | Prometheus |
| **Logs** | des événements datés, en texte | le détail d'une erreur précise | Loki |
| **Traces** | le parcours d'une requête entre services | où passe le temps dans un système distribué | (OpenTelemetry, pour aller plus loin) |

## Le format Prometheus

Une application expose ses métriques en texte, sur une page HTTP (`/metrics`) :

```
# TYPE memo_http_requests_total counter
memo_http_requests_total{method="GET",route="/notes",code="200"} 1027
```

- un **nom**, des **labels** (`route`, `code`) qui découpent la mesure, et une **valeur** ;
- **counter** (compteur) : ne fait que monter (requêtes, erreurs) ; on en regarde le **taux** ;
- **gauge** (jauge) : monte et descend (notes enregistrées, mémoire) ;
- **histogram** : répartit des mesures dans des seaux (`le` = « inférieur ou égal ») pour calculer des percentiles de latence.

## Le modèle pull

Prometheus **va chercher** les métriques (*scrape*) à intervalle régulier sur chaque **cible** déclarée, et les stocke dans sa base de séries temporelles. Une cible qui ne répond plus se voit tout de suite : la métrique `up` passe à 0.

> ⚠️ Chaque combinaison de labels crée une série. Un label à valeurs infinies (identifiant d'utilisateur, URL complète) fait exploser le nombre de séries et la mémoire de Prometheus : on garde des labels en nombre fini (la route, pas l'URL).
