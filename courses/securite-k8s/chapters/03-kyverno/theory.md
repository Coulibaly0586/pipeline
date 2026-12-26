## Au-delà de Pod Security

Pod Security Admission couvre la sécurité du conteneur, avec trois niveaux figés. Une équipe a d'autres règles : « pas d'image `latest` », « des limites de ressources partout », « un label `equipe` sur chaque déploiement », « seulement nos registres ». Un **contrôleur d'admission de politiques** les fait appliquer à chaque création ou modification, **avant** que l'objet n'existe :

```
kubectl apply ──► API ──► admission (Pod Security, Kyverno…) ──► etcd
                              │ refusé : message clair, rien n'est créé
```

## Kyverno

**Kyverno** écrit les politiques en YAML, comme les manifestes qu'elles contrôlent (son concurrent, OPA Gatekeeper, utilise le langage Rego).

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: interdire-latest
spec:
  rules:
    - name: tag-explicite
      match:
        any:
          - resources:
              kinds: [Pod]
      validate:
        failureAction: Enforce        # Enforce : refuser ; Audit : seulement signaler
        message: "L'image doit avoir un tag explicite, autre que latest."
        pattern:
          spec:
            containers:
              - image: "!*:latest & *:*"
```

- Une règle sur les **Pods** s'applique aussi aux Deployments, StatefulSets… : Kyverno génère les règles correspondantes (*autogen*), et refuse le Deployment lui-même.
- En mode **Audit**, rien n'est bloqué : les écarts vont dans des **PolicyReports**, un par namespace, lisibles avec `kubectl get policyreport`.

## Une démarche réaliste

1. Nouvelle règle en **Audit** : on mesure qui l'enfreint, sans rien casser.
2. On corrige les applications concernées.
3. On passe la règle en **Enforce**.

> ⚠️ Une politique en Enforce mal écrite peut bloquer tous les déploiements, y compris ceux du système. On exclut les namespaces système, et on teste avec `--dry-run=server`.
