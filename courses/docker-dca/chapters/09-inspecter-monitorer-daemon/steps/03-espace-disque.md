---
title: Mesurer l'espace utilisé par Docker
points: 20
checks:
  - name: "docker system df détaille images, conteneurs et volumes"
    run: |-
      docker system df --format '{{.Type}}'
    expect:
      contains: "Images"
  - name: "docker info affiche moins de 5 avertissements"
    run: |-
      docker info --format '{{len .Warnings}}' 2>/dev/null
    expect:
      lt: 5
hints:
  - "Les WARNING de docker info indiquent souvent une limite manquante (swap, cgroups). Lis-les, même s'ils ne bloquent pas."
---

```bash
docker system df         # espace pris par les images, conteneurs, volumes et le cache de build
docker system df -v      # le détail, élément par élément
docker info | tail -5    # les WARNING éventuels
```

Note les chiffres : à partir du module suivant, tu vas construire des images de plusieurs centaines de Mo. On apprendra à faire le ménage au chapitre 30.

✔️ **Fin du module « Installation et configuration »** : ton daemon est installé, configuré, sécurisé et supervisé. Il est prêt à accueillir Nourri.
