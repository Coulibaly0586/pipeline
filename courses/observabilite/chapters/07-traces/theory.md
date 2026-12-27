## Le troisième signal

Les **métriques** disent *combien* (5 % d'erreurs, p95 à 800 ms). Les **logs** disent *quoi* (cette requête a échoué). Les **traces** disent *où passe le temps* : le chemin d'une requête, étape par étape, avec la durée de chacune.

```
POST /notes                              ████████████████████  812 ms
  └─ chaos (latence simulée)             ████████████████      800 ms
  └─ lire les notes                      █                       4 ms
  └─ écrire les notes                    █                       6 ms
```

- Une **trace** est l'histoire d'une requête ; elle a un identifiant unique (`trace_id`, 32 caractères hexadécimaux).
- Elle est faite de **spans** : une opération, avec un début, une durée, un statut (ok, erreur) et des **attributs** (`http.route`, `http.response.status_code`…).
- Les spans s'emboîtent : un span **parent** (la requête) et ses **enfants** (lecture, écriture).
- Entre deux services, le contexte voyage dans l'en-tête HTTP **`traceparent`** : le service appelé continue la même trace. C'est ce qui rend les traces indispensables dès qu'une requête traverse plusieurs services.

## OpenTelemetry

**OpenTelemetry** (OTel) est le standard ouvert pour produire métriques, logs et traces, quel que soit l'outil qui les stocke.

| Pièce | Rôle |
|---|---|
| **API** | ce que le code appelle : `start_as_current_span("écrire les notes")` |
| **SDK** | crée les spans, les regroupe en lots, les envoie |
| **OTLP** | le protocole d'envoi (HTTP sur le port 4318, gRPC sur 4317) |
| **collecteur** | reçoit, transforme, route vers un ou plusieurs stockages (ici, **Alloy**) |

Le code de Mémo n'a besoin que de quelques lignes :

```python
with TRACER.start_as_current_span(f"{method} {route}", kind=SpanKind.SERVER,
                                  context=extract(dict(self.headers.items()))):  # reprend traceparent
    with span("écrire les notes", **{"memo.notes": len(notes)}):
        NOTES.write_text(...)
```

## La chaîne de ce chapitre

```
Mémo (SDK OTel) ──OTLP/HTTP──► Alloy ──OTLP/gRPC──► Tempo ◄── Grafana (TraceQL)
```

Passer par le collecteur plutôt que d'envoyer directement à Tempo : l'application ne connaît qu'une adresse, et changer de stockage (ou en ajouter un) ne touche plus le code.

## TraceQL

On interroge Tempo en **TraceQL** :

```
{ resource.service.name = "memo" }                         toutes les traces de Mémo
{ resource.service.name = "memo" && duration > 500ms }      les requêtes lentes
{ resource.service.name = "memo" && status = error }        les requêtes en erreur
{ name = "écrire les notes" }                               un span précis
```
