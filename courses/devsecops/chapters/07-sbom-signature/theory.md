## La chaîne d'approvisionnement

Ton logiciel traverse beaucoup de mains : dépendances, image de base, outils de build, registre, déploiement. Les attaques les plus marquantes de ces dernières années ont visé **ces maillons**, pas le code de l'application : un outil de build compromis, un paquet piégé publié sous un nom proche, une image remplacée dans un registre.

Deux questions deviennent essentielles :

1. **Qu'y a-t-il exactement dedans ?** → le **SBOM** ;
2. **Est-ce bien ce que l'équipe a produit ?** → la **signature**.

## Le SBOM

Un **SBOM** (*Software Bill of Materials*) est l'inventaire complet d'un logiciel : chaque composant, sa version, sa licence, son origine. Deux formats standards : **CycloneDX** (OWASP) et **SPDX** (Linux Foundation).

À quoi ça sert, concrètement ? Quand une faille majeure est annoncée, on répond en minutes à « sommes-nous touchés, et où ? » en cherchant dans les SBOM, au lieu d'inspecter chaque image à la main. Les réglementations (Europe, États-Unis) commencent à l'exiger.

```bash
syft vigie:1.0.0 -o cyclonedx-json=sbom.cdx.json
```

## La signature

**Cosign** (projet Sigstore) signe des images et des fichiers. Avec une paire de clés :

- la **clé privée** signe (protégée par une phrase de passe, jamais dans Git) ;
- la **clé publique** vérifie (elle peut être publiée).

Le **bundle** Sigstore réunit dans un seul fichier la signature et ses métadonnées. Si un seul octet du fichier signé change, la vérification échoue.

> 💡 En CI, Cosign sait signer **sans clé à gérer** (« keyless ») grâce à l'identité OIDC du pipeline et au journal de transparence public Rekor. Ici, on travaille hors ligne, avec une paire de clés et sans journal public : c'est pourquoi on passe `--tlog-upload=false` pour signer et `--insecure-ignore-tlog` pour vérifier.
