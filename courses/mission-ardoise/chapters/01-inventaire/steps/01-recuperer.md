---
title: Récupérer ce qui reste
points: 40
checks:
  - name: "Le bucket (hors-site/) et le journal de l'hébergeur sont dans ~/ardoise"
    run: |-
      ls hors-site/SHA256SUMS hors-site/base/base.tar.gz journal-hebergeur.txt 2> /dev/null | wc -l
    expect:
      equals: "3"
  - name: "La main courante est ouverte : au moins deux lignes horodatées"
    run: |-
      grep -cE '^- [0-9]{1,2}[:h][0-9]{2} ' livrables/main-courante.md
    expect:
      gt: 1
hints:
  - "recuperer.sh refuse d'écraser un hors-site/ existant : c'est voulu. Pour repartir de zéro, supprime d'abord ~/ardoise."
  - "Le format d'une ligne : - 09:12 Bucket récupéré : 12 fichiers."
---

Karim t'a donné accès au bucket. Récupère son contenu dans `~/ardoise/hors-site`, avec l'extrait du journal de l'hébergeur :

```bash
mkdir -p ~/ardoise && cd ~/ardoise
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/ardoise-hors-site
bash /tmp/pipeline/projets/ardoise-hors-site/recuperer.sh && rm -rf /tmp/pipeline
```

> Le bucket est simulé : `recuperer.sh` rejoue la vie de l'ancien serveur dans un conteneur jetable (une trentaine de secondes) et ne garde que ce qui avait été copié hors site.

Regarde ce que tu as, **sans rien ouvrir en écriture** :

```bash
cat journal-hebergeur.txt
cat hors-site/LISEZMOI.txt
find hors-site -type f | sort
```

Ouvre la main courante, `livrables/main-courante.md`, et note au moins le début de l'intervention et ce que tu viens de récupérer, une ligne horodatée par fait :

```markdown
- 09:05 Début de l'intervention : reprise de la base d'Ardoise depuis le bucket hors site.
- 09:07 Bucket récupéré : …
```
