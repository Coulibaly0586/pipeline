---
title: Créer le fichier des utilisateurs (htpasswd)
points: 20
checks:
  - name: "Le fichier ~/registry/auth/htpasswd existe"
    run: |-
      test -s ~/registry/auth/htpasswd
  - name: "Le mot de passe est haché en bcrypt"
    run: |-
      head -n 1 ~/registry/auth/htpasswd | cut -d: -f2
    expect:
      matches: "^\\$2[aby]\\$"
hints:
  - "L'option -B de htpasswd choisit bcrypt. Sans elle, le hachage serait beaucoup plus faible."
---

Pas besoin d'installer `htpasswd` : l'image `httpd` le contient.

```bash
mkdir -p ~/registry/auth
docker run --rm --entrypoint htpasswd httpd:2 -Bbn nourri 'MotDePasse!2025' > ~/registry/auth/htpasswd
cat ~/registry/auth/htpasswd       # nourri:$2y$05$…  : haché, illisible
```

Tu peux choisir un autre mot de passe : les vérifications de ce module relisent celui que tu donneras à `docker login`.
