## Ton code est surtout celui des autres

Une application moderne contient souvent **plus de code de dépendances que de code écrit par l'équipe**. Chaque dépendance peut contenir une faille, découverte des années après sa publication.

## Le vocabulaire

| Terme | Sens |
|---|---|
| **CVE** | identifiant public d'une faille : `CVE-2020-14343` |
| **CVSS** | note de gravité de 0 à 10, traduite en LOW, MEDIUM, HIGH, CRITICAL |
| **Version corrigée** (*fixed version*) | la première version qui n'a plus la faille |
| **Base de vulnérabilités** | NVD, GitHub Advisory, OSV… : Trivy les agrège et les télécharge |

## Trivy

Trivy lit les **fichiers de dépendances** (`requirements.txt`, `package-lock.json`, `go.sum`, `pom.xml`…) et compare chaque version à sa base :

```bash
trivy fs --scanners vuln .                                    # tout le projet
trivy fs --scanners vuln --severity HIGH,CRITICAL --exit-code 1 .   # une barrière pour la CI
```

`--exit-code 1` fait échouer la commande s'il reste des failles aux gravités demandées : c'est ce qui bloque un build.

## Corriger

Dans l'ordre de préférence :

1. **Monter de version** vers une version corrigée (la plupart des cas) ;
2. remplacer la dépendance si elle n'est plus maintenue ;
3. si aucune correction n'existe : évaluer si la faille est **atteignable** dans ton usage, documenter et surveiller.

> ⚠️ Épingle des versions exactes (`PyYAML==6.0.4`) plutôt que des plages : sinon chaque build peut installer une version différente, et un scan vert aujourd'hui ne dit rien de demain. Dependabot propose ensuite les montées de version, une par une.
