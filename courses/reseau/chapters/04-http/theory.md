## Une requête, une réponse

HTTP est du texte, échangé dans une connexion TCP :

```
GET /sante HTTP/1.1                  méthode, chemin, version
Host: www.memo.lab                   le nom demandé : un serveur peut en servir plusieurs
User-Agent: curl/8.11.1
Accept: */*

HTTP/1.1 200 OK                      version, code, message
Server: nginx
Content-Type: application/json
Content-Length: 52

{"statut": "ok", ...}
```

| Famille | Sens | Exemples |
|---|---|---|
| `2xx` | réussite | `200 OK`, `201 Created` |
| `3xx` | va voir ailleurs | `301 Moved Permanently`, `304 Not Modified` |
| `4xx` | le **client** s'est trompé | `400`, `401`, `403`, `404` |
| `5xx` | le **serveur** a échoué | `500`, `502`, `503`, `504` |

## Le proxy inverse

Un **proxy inverse** (*reverse proxy*) reçoit les requêtes des clients et les transmet aux applications, dans un réseau qu'elles ne voient pas :

```
outils ── Host: www.memo.lab ──► nginx (front + back) ── proxy_pass ──► memo:8080 (back)
```

Il centralise ce qui est commun à toutes les applications : TLS, les noms (**hôtes virtuels**, choisis par l'en-tête `Host`), les journaux, les limites, les délais.

Comme c'est lui qui ouvre la connexion vers l'application, celle-ci ne voit que l'adresse du proxy. Le proxy ajoute donc des en-têtes :

| En-tête | Contenu |
|---|---|
| `Host` | le nom demandé par le client (sinon nginx envoie le nom de l'amont, `memo`) |
| `X-Real-IP`, `X-Forwarded-For` | l'adresse du client (la liste des proxys traversés pour `X-Forwarded-For`) |
| `X-Forwarded-Proto` | `http` ou `https`, côté client |

## 502 ou 504 ?

| Code | Le proxy dit | Où chercher |
|---|---|---|
| `502 Bad Gateway` | « l'application n'a pas répondu correctement » : connexion refusée, nom introuvable, réponse invalide | l'application est arrêtée, plantée, ou n'écoute pas où on croit |
| `504 Gateway Timeout` | « l'application n'a pas répondu à temps » | l'application est lente (base, dépendance) ; ou le délai du proxy est trop court |
| `503 Service Unavailable` | « je ne peux pas servir maintenant » | souvent volontaire : maintenance, limite de débit |

Le premier réflexe face à un `5xx` : **qui** l'a produit ? Le proxy (page d'erreur nginx) ou l'application (son propre message) ?
