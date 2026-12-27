---
title: Les accès
points: 30
checks:
  - name: "deployeur peut créer et modifier les Deployments de paiement"
    run: |-
      echo "$(kubectl --context kind-secu auth can-i create deployments -n paiement --as=system:serviceaccount:paiement:deployeur) $(kubectl --context kind-secu auth can-i patch deployments -n paiement --as=system:serviceaccount:paiement:deployeur)"
    expect:
      equals: "yes yes"
  - name: "Il ne lit pas les Secrets, même dans paiement"
    run: |-
      kubectl --context kind-secu auth can-i get secrets -n paiement --as=system:serviceaccount:paiement:deployeur
    expect:
      equals: "no"
  - name: "Il ne peut rien dans le namespace memo, ni sur le cluster"
    run: |-
      echo "$(kubectl --context kind-secu auth can-i create deployments -n memo --as=system:serviceaccount:paiement:deployeur) $(kubectl --context kind-secu auth can-i create namespaces --as=system:serviceaccount:paiement:deployeur) $(kubectl --context kind-secu auth can-i create rolebindings -n paiement --as=system:serviceaccount:paiement:deployeur)"
    expect:
      equals: "no no no"
  - name: "Son compte ne monte pas de jeton automatiquement"
    run: |-
      kubectl --context kind-secu -n paiement get serviceaccount deployeur -o jsonpath='{.automountServiceAccountToken}'
    expect:
      equals: "false"
hints:
  - "Un Role (pas un ClusterRole) dans paiement, et un RoleBinding vers le compte deployeur (chapitre 2)."
  - "Pour mettre à jour une image, il faut get, list, watch, create, update et patch sur deployments (groupe apps)."
  - "Le droit de créer des RoleBindings permettrait à deployeur de se donner plus de droits : ne le donne pas."
---

**Ce qui est attendu :**

- un compte de service **`deployeur`** dans `paiement`, sans jeton monté automatiquement ;
- un **Role** et un **RoleBinding** qui lui permettent de gérer les **Deployments** de `paiement`, et rien d'autre : pas de Secrets, rien dans `memo`, rien au niveau du cluster, pas de gestion des droits.

✔️ **Projet terminé.** Une équipe accueillie dans un espace sûr par défaut : namespace restricted, politique en code, réseau fermé, droits minimaux, et chaque mesure prouvée par un test. C'est la fin du parcours : tu sais construire, livrer, observer et sécuriser une plateforme de bout en bout.
