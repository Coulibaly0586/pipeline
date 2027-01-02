## Le château et ses douves

Longtemps, on a protégé le réseau comme un château : un mur épais, et la confiance à l'intérieur. Un seul poste piégé, et l'attaquant est dans la cour, où toutes les portes sont ouvertes. Il passe d'une machine à l'autre : c'est le **mouvement latéral**.

- **2009** : Google et d'autres entreprises subissent l'opération **Aurora**. Google reconstruit ses accès internes sans réseau de confiance : ce sera **BeyondCorp**.
- **2010** : John **Kindervag**, analyste chez Forrester, popularise l'expression **Zero Trust**.
- **2020** : le NIST décrit l'architecture dans le **SP 800-207**.

## L'idée

> Être sur le réseau interne ne donne **aucun** droit. Chaque requête prouve qui la fait, depuis quoi, et la décision vaut pour elle seule.

| Question | La preuve, dans ce chapitre |
|---|---|
| **Qui ?** | le jeton signé par Keycloak |
| **Depuis quel appareil ?** | un certificat installé sur le poste |
| **Dans quel état ?** | l'inventaire : disque chiffré, correctifs récents |
| **Pour quoi faire ?** | la méthode et le chemin demandés |

Ce n'est **pas un produit** : aucune boîte ne s'achète pour « avoir le Zero Trust ». Et ce n'est pas « ne faire confiance à personne » : c'est vérifier au lieu de supposer.

## Les deux pièces

- le **point de décision** (PDP) : il répond oui ou non, et pourquoi ;
- le **point d'application** (PEP) : il se tient devant l'application et fait respecter la réponse. Ici, nginx.

Le point d'application doit être **le seul chemin**. Si l'application reste joignable directement, tout le reste est décoratif.

Un piège classique : nginx transmet à l'arrière le résultat du contrôle dans un **en-tête**. L'attaquant peut envoyer le même en-tête. Le proxy doit donc toujours **écraser** ces valeurs, jamais les laisser passer.

## Reconnaître un appareil

« Le poste envoie son nom » ne prouve rien : un nom se copie. Un **certificat client** prouve que le poste possède une clé privée, idéalement enfermée dans sa puce de sécurité (TPM). C'est le **TLS mutuel** (mTLS) : chacun présente un certificat.

Dans une entreprise, un outil de gestion des postes (MDM) remet les certificats et tient l'inventaire.

## Par où commencer

1. Savoir ce que l'on a : comptes, appareils, applications.
2. La connexion unique et une MFA solide, partout.
3. Les applications sensibles d'abord, derrière un proxy qui décide.
4. La segmentation du réseau (cours suivant).
5. Retirer le reste de confiance implicite, peu à peu. C'est un chemin de plusieurs années.

Garde un œil sur l'usage : si la règle bloque le médecin de garde à 3 h du matin, il trouvera un contournement. Un refus doit dire **pourquoi**, et quoi faire.
