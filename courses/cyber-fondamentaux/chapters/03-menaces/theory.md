## Qui attaque ?

| Attaquant | Son but | Ses moyens |
|---|---|---|
| **Groupe criminel** | l'argent : rançon, fraude, revente de données | élevés, organisés comme des entreprises |
| **Escroc** | l'argent, vite | faibles, mais beaucoup de patience et de persuasion |
| **État** | espionner, influencer, saboter | très élevés, discret pendant des mois |
| **Hacktiviste** | faire passer un message | variables : site défiguré, service saturé |
| **Interne** | vengeance, argent, ou simple erreur | un accès légitime, le plus difficile à voir |
| **Curieux, débutant** | s'amuser, se faire remarquer | des outils tout faits |

La plupart des victimes ne sont pas **choisies** : des robots balaient Internet en continu, et s'arrêtent là où une porte est ouverte. « Nous sommes trop petits pour intéresser quelqu'un » est une erreur fréquente, et coûteuse.

## Par où entrent-ils ?

- **L'humain** : hameçonnage (*phishing*), fausse facture, appel d'un faux support. On parle d'**ingénierie sociale**.
- **Les identifiants** : mots de passe devinés, réutilisés, ou volés sur un autre site.
- **Les failles** : un logiciel exposé et pas à jour.
- **Les erreurs de configuration** : l'export public du chapitre 2.
- **Les tiers** : un prestataire, une bibliothèque, une mise à jour piégée.

## Reconnaître un hameçonnage

Un message frauduleux joue presque toujours sur les mêmes ressorts : l'**urgence**, l'**autorité**, la **peur**, le **secret**, la **récompense**. Ils ont un but : te faire agir avant de réfléchir.

Les messageries font trois contrôles, visibles dans l'en-tête `Authentication-Results` :

| Contrôle | Ce qu'il vérifie |
|---|---|
| **SPF** | ce serveur a-t-il le droit d'envoyer pour ce domaine ? |
| **DKIM** | le message est-il signé par le domaine, et intact ? |
| **DMARC** | le domaine affiché à l'utilisateur est-il bien celui qui a été vérifié ? |

**Le piège** : ils prouvent que le message vient bien du domaine indiqué, pas que ce domaine est **honnête**. Un escroc qui achète `akwaba-clinique.example` obtient trois « pass » tout à fait valides. Il faut donc lire le domaine, et se demander si la **demande** est normale.

En cas de doute : on ne répond pas, on ne clique pas, on vérifie par **un autre canal** (un numéro qu'on connaissait déjà). Et on signale, même quand on a cliqué. Une entreprise qui punit ceux qui signalent n'apprend ses incidents que trop tard.

## Décrire une attaque : MITRE ATT&CK

**ATT&CK** est une base publique des méthodes observées chez de vrais attaquants. Elle donne à tous un vocabulaire commun :

- une **tactique** est un but (pourquoi), par exemple *Credential Access* ;
- une **technique** est un moyen (comment), par exemple *Brute Force*, T1110.

La matrice pour les entreprises compte 15 tactiques dans la version 20 (octobre 2026). Celles dont tu as besoin ici :

| Identifiant | Tactique | Le but de l'attaquant |
|---|---|---|
| TA0043 | Reconnaissance | se renseigner sur la cible |
| TA0001 | Initial Access | entrer |
| TA0003 | Persistence | rester, même après un redémarrage |
| TA0004 | Privilege Escalation | obtenir plus de droits |
| TA0006 | Credential Access | obtenir des identifiants |
| TA0008 | Lateral Movement | passer d'une machine à l'autre |
| TA0010 | Exfiltration | faire sortir les données |
| TA0040 | Impact | détruire, chiffrer, bloquer |

L'intérêt est défensif : pour chaque étape, demande-toi « l'aurions-nous **empêchée** ? l'aurions-nous **vue** ? ». Interrompre une seule étape suffit souvent à faire échouer toute l'attaque.
