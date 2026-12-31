## Au-delà de Pod Security

Pod Security Admission couvre la sécurité du conteneur, avec trois niveaux figés. Une équipe a d'autres règles : « pas d'image `latest` », « des limites de ressources partout », « un label `equipe` sur chaque déploiement », « seulement nos registres ». Un **contrôleur d'admission de politiques** les fait appliquer à chaque création ou modification, **avant** que l'objet n'existe :

![Une requête passe par l'API puis par le contrôle d'admission : si elle est conforme, elle est écrite dans etcd ; sinon, elle est refusée et rien n'est créé.](/schemas/securite-k8s/03-admission.svg)

## Kyverno et ses ValidatingPolicies

**Kyverno** décrit les politiques en YAML, comme les manifestes qu'elles contrôlent. Depuis la version 1.20, les règles s'écrivent en **CEL** (*Common Expression Language*), le langage que Kubernetes utilise lui-même pour ses `ValidatingAdmissionPolicies` (les anciennes `ClusterPolicies` ne sont plus acceptées).

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: interdire-latest
spec:
  validationActions: [Deny]          # Deny : refuser ; Audit : seulement signaler
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [pods]
  validations:
    - expression: "object.spec.containers.all(c, !c.image.endsWith(':latest'))"
      message: "L'image doit avoir un tag explicite, autre que latest."
```

- `object` est l'objet envoyé à l'API ; l'expression doit valoir `true` pour qu'il soit accepté. `all(c, …)` vérifie chaque conteneur.
- Une règle sur les **Pods** peut aussi s'appliquer aux Deployments (`autogen`) : Kyverno refuse alors le Deployment lui-même, avec un message clair, au lieu de laisser ses pods bloqués sans explication.
- En mode **Audit**, rien n'est bloqué : les écarts vont dans des **PolicyReports**, lisibles avec `kubectl get policyreport`.

## Une démarche réaliste

1. Nouvelle règle en **Audit** : on mesure qui l'enfreint, sans rien casser.
2. On corrige les applications concernées.
3. On passe la règle en **Deny**.

> ⚠️ Une politique en Deny mal écrite peut bloquer tous les déploiements, y compris ceux du système. On limite chaque règle aux namespaces des applications, et on teste avec `--dry-run=server`.
