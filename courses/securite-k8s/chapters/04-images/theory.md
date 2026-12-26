## Une image vieillit

Une image contient un système (Debian, Alpine) et des bibliothèques. De nouvelles failles (CVE) sont publiées chaque jour : une image construite il y a trois mois, **sans aucun changement**, peut en contenir des dizaines aujourd'hui. D'où deux réflexes :

- **scanner** à la construction (CI) et régulièrement ensuite (les images déjà déployées) ;
- **reconstruire** souvent, sur des images de base à jour et minimales (cours Docker et DevSecOps).

## Trivy

**Trivy** compare les paquets de l'image à des bases de vulnérabilités, et classe ce qu'il trouve par gravité (`LOW` à `CRITICAL`). En CI, on fait échouer le pipeline au-delà d'un seuil (`--exit-code 1 --severity CRITICAL`), en ignorant ce qui n'a pas encore de correctif (`--ignore-unfixed`).

## D'où viennent les images ?

Une image tirée de n'importe quel registre public peut être piégée (typosquattage : `ngnix` au lieu de `nginx`), ou changer sous le même tag. Une politique d'admission limite les images acceptées aux **registres de l'équipe**, où elles ont été construites, scannées et signées par la CI.

| Mesure | Ce qu'elle garantit |
|---|---|
| registres autorisés | l'image vient d'un endroit maîtrisé |
| tag figé, ou mieux, **digest** (`@sha256:…`) | c'est exactement l'image testée |
| **signature** Cosign vérifiée à l'admission (Kyverno `ImageValidatingPolicy`) | elle a bien été produite par notre CI, sans modification |

La signature et la SBOM sont vues en détail dans le cours **DevSecOps**.
