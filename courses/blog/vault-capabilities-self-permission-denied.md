---
title: "Vault : « permission denied » en vérifiant les droits d'un jeton"
date: 2026-12-28
type: erreur
resume: "On crée un jeton avec une seule politique pour tester le moindre privilège, et il ne peut même pas demander ses propres droits. La politique default fait plus qu'on ne croit."
cours: vault
chapitre: 03-acces
tags: [vault, politiques, jetons]
auteur: Seydou Coulibaly
symptome: "Error making API request. URL: POST http://127.0.0.1:8200/v1/sys/capabilities-self Code: 403. Errors: * 1 error occurred: * permission denied"
---

## Le symptôme

Pour tester une politique au plus juste, on crée un jeton qui n'a **qu'elle**, sans la politique `default` :

```bash
jeton=$(vault token create -policy=memo -no-default-policy -ttl=5m -field=token)
VAULT_TOKEN="$jeton" vault token capabilities secret/data/memo/config
```

et Vault refuse :

```
Error making API request.
URL: POST http://127.0.0.1:8200/v1/sys/capabilities-self
Code: 403. Errors:
* 1 error occurred:
	* permission denied
```

## La cause

Demander ses propres droits passe par `sys/capabilities-self`, un chemin… protégé comme les autres. C'est la politique **`default`**, attachée à tout jeton, qui l'autorise, avec quelques autres gestes de base : lire ses propres informations (`auth/token/lookup-self`), se renouveler, se révoquer.

Avec `-no-default-policy`, le jeton perd tout cela. Il ne peut même plus dire ce qu'il a le droit de faire.

## La solution

Garder la politique `default`. Elle n'ouvre **aucun** secret, seulement ces gestes sur le jeton lui-même :

```bash
jeton=$(vault token create -policy=memo -ttl=5m -field=token)
VAULT_TOKEN="$jeton" vault token capabilities secret/data/memo/config     # read
VAULT_TOKEN="$jeton" vault token capabilities secret/data/paie/config     # deny
```

Ou bien interroger les droits **depuis un jeton d'administration**, sans utiliser le jeton testé :

```bash
vault token capabilities "$jeton" secret/data/memo/config
```

## Pour éviter que ça revienne

- Lire la politique `default` une fois : `vault policy read default`. On sait alors ce que chaque jeton peut faire, en plus de ses politiques.
- Pour tester le moindre privilège, comparer ce qui est **autorisé** et ce qui est **refusé** sur une liste de chemins choisis, plutôt que d'enlever des politiques au hasard.
