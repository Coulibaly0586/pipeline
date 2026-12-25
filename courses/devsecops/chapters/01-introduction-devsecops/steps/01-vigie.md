---
title: Récupérer Vigie et son historique
points: 40
checks:
  - name: "~/vigie est un dépôt Git avec l'historique de l'équipe"
    run: |-
      git log --format=%s | grep -c "Retire le jeton du fichier de configuration"
    expect:
      equals: "1"
  - name: "Le fichier de configuration ne contient plus de jeton... en apparence"
    run: |-
      grep -c TOKEN config/alertes.env
    expect:
      equals: "0"
  - name: "Les rapports ne seront jamais commités"
    run: |-
      git check-ignore -q rapports/exemple.json
hints:
  - "init-historique.sh ne fait rien si le dépôt existe déjà : supprime ~/vigie/.git pour recommencer."
  - "Docker est nécessaire (cours Docker, chapitre 02) : tous les outils tournent en conteneurs."
---

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/devsecops-vigie
cp -r /tmp/pipeline/projets/devsecops-vigie ~/vigie && rm -rf /tmp/pipeline
cd ~/vigie
./init-historique.sh
git log --oneline --stat
git config user.name "Ton Nom"              # ton identité pour les commits, dans ce dépôt seulement
git config user.email "toi@example.org"
```

L'équipe a commité un jeton par erreur, puis l'a « retiré » au commit suivant. Regarde le fichier aujourd'hui, puis tel qu'il était au premier commit :

```bash
cat config/alertes.env
git show HEAD~2:config/alertes.env      # le jeton est toujours là, dans l'historique
```

Les rapports des outils iront dans `rapports/`, qu'on exclut de Git :

```bash
mkdir -p rapports
echo "rapports/" >> .gitignore
git add .gitignore && git commit -q -m "Ignore les rapports de sécurité"
```
