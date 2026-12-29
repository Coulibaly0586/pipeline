---
title: Écrire le chart
points: 60
checks:
  - name: "helm lint ne trouve rien à redire au chart depot/charts/memo"
    run: |-
      helm lint depot/charts/memo 2>&1 | grep -c "0 chart(s) failed"
    expect:
      equals: "1"
  - name: "Le Deployment utilise memo:2.0.0, sans aller la chercher sur Internet"
    run: |-
      helm template memo depot/charts/memo | grep -cE '^ +image: "?memo:2\.0\.0"?$|imagePullPolicy: IfNotPresent'
    expect:
      equals: "2"
  - name: "Sondes de disponibilité et de vie sur /sante"
    run: |-
      helm template memo depot/charts/memo | grep -cE '^ +(readinessProbe|livenessProbe):$|path: /sante'
    expect:
      gt: 3
  - name: "Requêtes CPU et mémoire, limite mémoire"
    run: |-
      helm template memo depot/charts/memo | grep -A6 '^ *resources:$' | grep -cE 'requests:|limits:|cpu:|memory:'
    expect:
      gt: 4
  - name: "Utilisateur non root, sans élévation de privilèges, volume inscriptible par l'UID 10001"
    run: |-
      helm template memo depot/charts/memo | grep -cE 'runAsNonRoot: true|allowPrivilegeEscalation: false|fsGroup: 10001'
    expect:
      equals: "3"
  - name: "Les notes sur une PersistentVolumeClaim, montée sur /app/data ; un Service NodePort 30095"
    run: |-
      helm template memo depot/charts/memo | grep -cE '^kind: PersistentVolumeClaim$|mountPath: /app/data|nodePort: 30095'
    expect:
      equals: "3"
hints:
  - "helm create génère un squelette, mais il fait bien plus que nécessaire : un chart écrit à la main (Chart.yaml, values.yaml, trois modèles) est plus lisible."
  - "fsGroup et runAsNonRoot vont dans le securityContext du pod ; allowPrivilegeEscalation dans celui du conteneur."
  - "Un seul réplica : Mémo écrit ses notes dans un fichier."
---

Écris le chart de Mémo dans le futur dépôt de l'équipe, `~/noteo/depot/charts/memo`, aux exigences de l'équipe plateforme (la théorie).

Une organisation simple suffit :

```text
depot/charts/memo/
  Chart.yaml
  values.yaml                 la version de l'image, les ressources, le port, la taille du volume
  templates/deployment.yaml
  templates/service.yaml
  templates/pvc.yaml
```

Pour vérifier en cours de route :

```bash
cd ~/noteo
helm lint depot/charts/memo
helm template memo depot/charts/memo | less
```

Les vérifications lisent le rendu de `helm template` : peu importe comment tu organises tes valeurs, c'est le résultat qui compte.
