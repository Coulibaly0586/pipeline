## Les premières minutes

Quand une alerte critique tombe, l'ordre compte plus que la vitesse :

1. **ouvrir la main courante** : un fichier où l'on note chaque constat et chaque action, **avec l'heure**. Elle sert pendant l'incident (on sait ce qu'on a déjà essayé) et après (le post-mortem se construit dessus) ;
2. **protéger les données** : avant toute action qui pourrait les détruire (redémarrer, recréer un conteneur, revenir en arrière), mettre à l'abri ce qui n'existe qu'à un seul endroit ;
3. **rétablir** le service, par le moyen le plus sûr et le plus rapide : souvent, le **retour à la version précédente** ;
4. **comprendre** la cause, une fois les clients tirés d'affaire.

Chercher la cause **avant** de rétablir, c'est laisser les clients dans la panne pendant qu'on enquête.

## Où est passée une donnée ?

Dans un conteneur, une donnée n'est durable que si elle est écrite **sur un volume**. Tout le reste vit dans la couche d'écriture du conteneur, et **disparaît quand le conteneur est recréé** : par un `docker compose up` après un changement de version, par exemple.

Les questions à se poser, dans l'ordre :

- où l'application écrit-elle ? (sa configuration, ses variables d'environnement : `docker compose exec … printenv`) ;
- où est monté le volume ? (`docker inspect`, `docker compose config`) ;
- les deux correspondent-ils ?

## La main courante

Courte, factuelle, horodatée, une ligne par fait :

```markdown
- 09:12 Alerte MemoNotesDisparues (critique) : 2 notes au lieu de 6.
- 09:14 L'API renvoie bien 2 notes. Version affichée : 2.2.0, déployée à 09:05.
- 09:16 …
```

On n'y écrit ni hypothèse présentée comme un fait, ni jugement sur les personnes.
