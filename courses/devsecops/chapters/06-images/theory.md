## D'où viennent les failles d'une image ?

Une image contient bien plus que ton application : tout un **système** (bibliothèques C, outils, interpréteur). L'essentiel des failles vient de l'**image de base**.

| Image de base | Taille | Paquets | Failles (ordre de grandeur) |
|---|---|---|---|
| `python:3.9` (Debian complète) | ~1 Go | des centaines | des **milliers** |
| `python:3.13-slim` | ~150 Mo | le minimum | quelques centaines, surtout mineures |
| distroless, `scratch` | quelques Mo | presque rien | presque aucune |

Changer d'image de base est souvent **la** correction la plus efficace.

## Une barrière réaliste

Bloquer le build sur **toute** faille est impossible : il en reste toujours dans le système de base, parfois sans correctif publié. La barrière usuelle :

```bash
trivy image --severity CRITICAL --ignore-unfixed --exit-code 1 vigie:1.0.0
```

- `--severity CRITICAL` : on bloque sur le plus grave ;
- `--ignore-unfixed` : seulement ce qu'on **peut** corriger (une version corrigée existe).

Le reste (HIGH, failles sans correctif) se suit dans un tableau de bord et se traite en **reconstruisant régulièrement** l'image : l'image de base reçoit ses correctifs, il faut les récupérer.

> ⚠️ Une image vérifiée le jour du build ne le reste pas : de nouvelles failles sont publiées chaque jour. On rescanne les images **déjà en production**, pas seulement au build.
