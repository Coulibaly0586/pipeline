---
title: Déployer
points: 35
checks:
  - name: "Le namespace projet impose le niveau restricted"
    run: |-
      kubectl get namespace projet -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}'
    expect:
      equals: "restricted"
  - name: "Le Deployment memo a 3 réplicas prêts"
    run: |-
      kubectl -n projet get deployment memo -o jsonpath='{.status.readyReplicas}'
    expect:
      equals: "3"
  - name: "Image memo:1.1.0, sondes readiness et liveness sur /sante"
    run: |-
      kubectl -n projet get deployment memo -o jsonpath='{.spec.template.spec.containers[0].image} {.spec.template.spec.containers[0].readinessProbe.httpGet.path} {.spec.template.spec.containers[0].livenessProbe.httpGet.path}'
    expect:
      equals: "memo:1.1.0 /sante /sante"
  - name: "Ressources déclarées : requests CPU et mémoire, limite mémoire"
    run: |-
      kubectl -n projet get deployment memo -o jsonpath='{.spec.template.spec.containers[0].resources.requests.cpu} {.spec.template.spec.containers[0].resources.requests.memory} {.spec.template.spec.containers[0].resources.limits.memory}'
    expect:
      matches: "^\\S+ \\S+ \\S+$"
  - name: "Les pods sont répartis sur les deux nœuds de travail"
    run: |-
      kubectl -n projet get pods -l app=memo -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | sort -u | wc -l
    expect:
      equals: "2"
hints:
  - "Pod refusé par le namespace ? kubectl -n projet describe replicaset liste les champs exigés par restricted (runAsNonRoot, seccompProfile, capabilities, allowPrivilegeEscalation)."
  - "L'image tourne avec l'utilisateur 10001 : runAsUser: 10001 satisfait runAsNonRoot."
  - "La répartition vient de topologySpreadConstraints sur kubernetes.io/hostname (chapitre 2)."
  - "Un réplica reste Pending avec whenUnsatisfiable: DoNotSchedule ? Le plan de contrôle (taint) compte comme un nœud vide : ajoute nodeTaintsPolicy: Honor, ou garde ScheduleAnyway."
  - "Les pods doivent porter le label app: memo."
---

**Ce qui est attendu :**

- un namespace `projet` qui **impose** (`enforce`) le niveau `restricted` des Pod Security Standards ;
- un Deployment `memo`, image `memo:1.1.0`, **3 réplicas**, pods étiquetés `app: memo` ;
- des sondes de disponibilité et de vie sur `/sante` (port 8080) ;
- des `requests` CPU et mémoire et une limite mémoire ;
- des pods conformes à `restricted` (sinon le namespace les refuse) ;
- des réplicas **répartis** sur les deux nœuds de travail.
