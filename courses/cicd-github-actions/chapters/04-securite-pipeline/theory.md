## Le pipeline est une cible

Un pipeline a accès au code, aux secrets et au registre : le compromettre, c'est pouvoir publier une version piégée. Plusieurs attaques réelles sont passées par **une action tierce modifiée** : son étiquette `v1` a été déplacée vers un code malveillant, et tous les dépôts qui l'utilisaient l'ont exécuté.

## Le moindre privilège

```yaml
permissions:
  contents: read        # en haut du fichier : le défaut pour tous les jobs
```

Puis chaque job demande **seulement** ce dont il a besoin (`packages: write` pour l'image, `contents: write` pour une release).

## Épingler par SHA

Une étiquette (`@v7`) peut être déplacée ; une **empreinte de commit** (`@3d3c42e5…`) non. On épingle donc par SHA, avec la version en commentaire pour rester lisible :

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

## Scanner avant de publier

On construit l'image une première fois **sans la publier** (`load: true`), Trivy l'analyse, et la publication n'a lieu que si l'analyse passe. Le second build réutilise le cache : il ne coûte presque rien.

## Rester à jour

Épingler, c'est figer : il faut donc des mises à jour **contrôlées**. **Dependabot** comprend les SHA épinglés et propose chaque semaine une pull request qui monte l'action et son commentaire de version. Ton pipeline teste la mise à jour avant que tu la fusionnes.

> 💡 Le pipeline de sécurité du cours **DevSecOps** (`securite.sh`) se branche ici tel quel : un job de plus, qui doit réussir avant la publication.
