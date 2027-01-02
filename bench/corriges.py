#!/usr/bin/env python3
"""Génère le corrigé de chaque projet final à partir de la solution de référence du banc.

    python bench/corriges.py           écrit courses/<cours>/chapters/<projet>/corrige.md
    python bench/corriges.py --check   échoue si un corrigé n'est plus à jour (CI, pytest)

Le corrigé montre exactement les fichiers que le banc applique et vérifie à chaque commit :
il ne peut pas s'écarter d'une solution qui marche. Le site ne le donne qu'une fois le
projet validé.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

LANG = {".yaml": "yaml", ".yml": "yaml", ".tf": "hcl", ".tftpl": "nginx", ".py": "python", ".sh": "bash",
        ".json": "json", ".hcl": "hcl", ".conf": "nginx", ".nft": "text", ".ext": "text", ".md": "markdown", ".service": "ini", ".timer": "ini", ".nginx": "nginx", ".j2": "ini", "Dockerfile": "dockerfile"}

# cours : (chapitre du projet, choix importants, [(fichier du banc, chemin chez l'élève)])
PROJECTS: dict[str, tuple[str, list[str], list[tuple[str, str]]]] = {
    "linux-essentiels": ("11-projet-final", [
        "Le même `memo.py` pour les deux instances : seules les variables d'environnement changent.",
        "Le durcissement de Mémo est repris tel quel, avec `ReadWritePaths` sur les seules données d'`equipe`.",
        "Le script de sauvegarde n'est pas copié : le service du timer le réutilise avec d'autres variables.",
    ], [("memo-equipe.service", "/etc/systemd/system/memo-equipe.service"),
        ("equipe.nginx", "/etc/nginx/sites-available/equipe"),
        ("memo-equipe-sauvegarde.service", "/etc/systemd/system/memo-equipe-sauvegarde.service"),
        ("memo-equipe-sauvegarde.timer", "/etc/systemd/system/memo-equipe-sauvegarde.timer")]),
    "git": ("09-projet-final", [
        "La branche `modifier` part de `main` à jour, avec un commit pour la fonction et un pour la commande.",
        "Le conflit se résout en gardant la version de `main` (avec `derniere`) et en remettant `modifier` par-dessus.",
        "La fusion se fait avec `--no-ff`, comme une pull request ; le tag est annoté puis poussé à part.",
    ], []),
    "docker-dca": ("37-projet-final", [
        "Une image `python:3.12-slim`, un utilisateur créé dans l'image, un healthcheck en Python (pas de curl).",
        "Une stack `memo` à part, branchée sur le réseau **externe** `nourri_web` : Traefik la voit sans rien toucher à Nourri.",
        "L'image vient du registre : la stack ne la construit pas.",
    ], [("Dockerfile", "memo/Dockerfile"), ("dockerignore", "memo/.dockerignore"), ("compose.yaml", "memo/compose.yaml")]),
    "cicd-github-actions": ("07-projet-final", [
        "`permissions: contents: read` en tête, et `packages: write` dans le seul job `image`.",
        "L'image est construite et scannée par Trivy **avant** d'être publiée, et jamais publiée depuis une pull request.",
        "`concurrency` annule les runs dépassés ; chaque job a sa durée maximale.",
    ], [("workflows/ci.yml", ".github/workflows/ci.yml"), ("dependabot.yml", ".github/dependabot.yml")]),
    "devsecops": ("09-projet-final", [
        "Trois règles Semgrep, une par catégorie : désérialisation, hachage de mot de passe, aléa pour un secret.",
        "Corrections : `json.loads`, `hashlib.pbkdf2_hmac` avec un sel, `secrets.token_hex`.",
        "`securite.sh` enchaîne les barrières et échoue si une seule échoue.",
    ], [("semgrep/regles.yml", "semgrep/regles.yml"), ("relais.py", "relais.py"), ("requirements.txt", "requirements.txt"),
        ("Dockerfile", "Dockerfile"), ("securite.sh", "securite.sh")]),
    "terraform-iac": ("07-projet-final", [
        "`schema_name = \"recette\"` dans le backend : même base, state séparé de la production.",
        "`for_each = var.equipes` sur le module : une équipe de plus, c'est une valeur de plus dans la variable.",
        "`templatefile` génère une `location` nginx par équipe ; l'image a son propre nom (`memo:recette`).",
    ], [("main.tf", "recette/main.tf"), ("variables.tf", "recette/variables.tf"), ("outputs.tf", "recette/outputs.tf"),
        ("nginx.conf.tftpl", "recette/nginx.conf.tftpl")]),
    "ansible": ("08-projet-final", [
        "web3 n'a besoin que d'une ligne dans l'inventaire : le playbook fait le reste.",
        "Le fichier de SSH est validé par `sshd -t` **avant** de remplacer l'ancien, et un handler recharge ssh.",
        "Le rôle est ajouté en tête de `site.yml` avec son tag : `- role: durcissement` / `tags: durcissement`.",
    ], [("durcissement/tasks/main.yml", "roles/durcissement/tasks/main.yml"),
        ("durcissement/handlers/main.yml", "roles/durcissement/handlers/main.yml"),
        ("durcissement/templates/10-durcissement.conf.j2", "roles/durcissement/templates/10-durcissement.conf.j2")]),
    "observabilite": ("09-projet-final", [
        "Le relabeling passe l'adresse en paramètre `target`, la garde comme `instance`, et envoie la collecte au blackbox exporter.",
        "Le test unitaire vérifie l'alerte avant (rien) et après la minute d'échec (déclenchée).",
        "Le tableau de bord est un fichier JSON avec `\"uid\": \"sondes\"`, provisionné comme celui de Mémo.",
    ], [("blackbox.yml", "blackbox/blackbox.yml"), ("compose-blackbox.yaml", "compose.yaml (service ajouté)"),
        ("job-sondes.yaml", "prometheus/prometheus.yml (job ajouté)"), ("sondes.yml", "prometheus/sondes.yml"),
        ("sondes.test.yml", "prometheus/sondes.test.yml"), ("sondes.json", "grafana/dashboards/sondes.json")]),
    "kubernetes-cka": ("12-projet-final", [
        "`restricted` impose les quatre réglages du conteneur ; `runAsUser: 10001` satisfait `runAsNonRoot`.",
        "`maxUnavailable: 0` et un PodDisruptionBudget `minAvailable: 2` : ni mise à jour ni maintenance ne descendent sous 2 pods.",
        "`ScheduleAnyway` répartit les pods sans bloquer un drain.",
    ], [("01-base.yaml", "manifests/projet/01-base.yaml"), ("02-production.yaml", "manifests/projet/02-production.yaml")]),
    "gitops": ("06-projet-final", [
        "Le générateur Git « files » lit `equipes/*.yaml` ; `goTemplate` donne accès à `.nom`, `.replicas`, `.nodePort`.",
        "Le finalizer de ressources supprime le Deployment et le Service d'une équipe retirée.",
        "`requeueAfterSeconds: 30` : Argo CD relit le dépôt toutes les 30 secondes au lieu de 3 minutes.",
    ], [("memo-equipes.yaml", "argocd/memo-equipes.yaml"), ("alpha.yaml", "equipes/alpha.yaml"),
        ("gamma.yaml", "equipes/gamma.yaml")]),
    "securite-k8s": ("06-projet-final", [
        "Le namespace impose `restricted` ; le Deployment est déjà conforme, système de fichiers en lecture seule compris.",
        "La politique cible le seul namespace `paiement` et s'applique aussi aux Deployments (`autogen`).",
        "Le Role ne donne que les Deployments : ni Secrets, ni RoleBindings, rien hors du namespace.",
    ], [("paiement.yaml", "paiement/paiement.yaml"), ("garde-fous.yaml", "paiement/garde-fous.yaml"),
        ("deployeur.yaml", "paiement/deployeur.yaml")]),
    "vault": ("07-projet-final", [
        "Quatre chemins dans la politique, chacun avec la seule capacité utile : `read` pour KV et les comptes, `update` pour chiffrer et déchiffrer.",
        "`secret_id_num_uses=1` : un secret_id qui a servi ne vaut plus rien, une fuite après coup est inutile.",
        "La connexion `memo` est mise à jour avec le seul `allowed_roles` : Vault garde l'adresse et le mot de passe qu'il est seul à connaître.",
        "Les trois opérations de l'étape 3 sont faites avec le jeton AppRole de la Paie, jamais avec le jeton root : c'est ce que prouve l'audit.",
    ], [("paie.hcl", "politiques/paie.hcl"), ("politique.sh", "commandes de l'étape 1"),
        ("acces.sh", "commandes de l'étape 2"), ("preuve.sh", "commandes de l'étape 3")]),
    "reseau": ("07-projet-final", [
        "`stats` n'est que dans `back` : seul le proxy, relié aux deux réseaux, peut le joindre, et `outils` passe forcément par lui.",
        "Un certificat par service, avec le seul nom utile dans le SAN : nginx choisit lequel présenter grâce au SNI.",
        "`set $amont` + `resolver` : nginx relit l'adresse de `stats` dans le DNS de Docker au lieu de la figer au démarrage.",
        "Les règles de `stats` reprennent celles de Mémo, boucle locale comprise, sinon le healthcheck est jeté.",
    ], [("compose-stats.yaml", "compose.yaml (service ajouté)"), ("nom.sh", "commandes de l'étape 1"),
        ("stats.ext", "tls/stats.ext"), ("stats.conf", "proxy/conf.d/stats.conf"),
        ("publier.sh", "commandes de l'étape 2"), ("stats.nft", "pare-feu/stats.nft"),
        ("proteger.sh", "commandes de l'étape 3")]),
    "gitlab-ci": ("07-projet-final", [
        "Les modèles `.python`, `.docker` et `.sur-main` viennent de `root/memo` par `include: project` : rien n'est recopié.",
        "Pas de règle de tag dans le workflow : `stats` ne publie pas encore de versions, seulement la recette depuis `main`.",
        "`verifier` tourne partout ; `image-docker` et `deployer-recette` étendent `.sur-main` : une merge request ne livre rien.",
        "La fusion se fait par un commit de fusion (méthode par défaut) : c'est lui que la recette doit faire tourner.",
    ], [("stats-ci-verifier.yml", "stats/.gitlab-ci.yml (étape 1)"), ("projet.sh", "commandes de l'étape 1"),
        ("stats-ci.yml", "stats/.gitlab-ci.yml (étapes 2 et 3)"), ("merge-request.sh", "commandes de l'étape 3")]),
    "sre": ("07-projet-final", [
        "Les règles de stats filtrent sur `job=\"stats\"` : mêmes noms de métriques que Mémo, mais pas les mêmes alertes.",
        "Le label `equipe: stats` porte le routage : la route de l'équipe passe avant la route générale `severity=\"critique\"`.",
        "Le receiver `stats-astreinte` envoie aussi la résolution (`send_resolved`), dont le post-mortem tire la durée.",
        "Le post-mortem d'un exercice reste sans reproche : il teste le système (routage, fiche), pas les personnes.",
    ], [("compose-stats.yaml", "compose.yaml (service ajouté)"), ("job-stats.yaml", "prometheus/prometheus.yml (job ajouté)"),
        ("alertes-stats.yaml", "prometheus/alertes.yml (groupe ajouté)"), ("stats-erreurs.md", "runbooks/stats-erreurs.md"),
        ("stats-injoignable.md", "runbooks/stats-injoignable.md"), ("route-stats.yaml", "alertmanager/alertmanager.yml (route ajoutée)"),
        ("receiver-stats.yaml", "alertmanager/alertmanager.yml (receiver ajouté)"), ("postmortem-stats.md", "incident/postmortem-stats.md")]),
    "mlops": ("08-projet-final", [
        "Le réentraînement ne réinvente rien : il assemble les données, puis passe par `ci.sh` (tests, entraînement, barrière).",
        "La comparaison se fait sur `evaluation_recente.csv` : les clients d'aujourd'hui, que ni l'ancien ni le nouveau modèle n'a vus.",
        "Le retour arrière échange deux alias et demande à l'API de recharger : ni image reconstruite, ni conteneur redémarré.",
        "Le runbook dit quoi faire, et aussi quoi ne pas faire : promouvoir à la main, ou comparer des AUC mesurées sur des données différentes.",
        "La fiche du modèle dit aussi ce qui n'est pas mesuré : l'équité entre femmes et hommes, faute de donnée.",
    ], [("reentrainer.sh", "reentrainer.sh"), ("retour_arriere.sh", "retour_arriere.sh"), ("RUNBOOK.md", "RUNBOOK.md"),
        ("FICHE_MODELE.md", "FICHE_MODELE.md")]),
    "cyber-cryptographie": ("08-projet-final", [
        "On signe tout (expéditeur, destinataire, numéro, contenu), puis on chiffre : la signature elle-même reste invisible.",
        "À la réception : ouvrir, vérifier la signature, puis les champs, et n'écrire le fichier qu'à la fin.",
        "Le destinataire signé empêche de détourner un colis, le numéro croissant empêche de le rejouer.",
        "`envelopper.py`, du chapitre 4, est réutilisé tel quel : pas de seconde version du chiffrement à maintenir.",
        "La procédure des clés prévoit un recouvrement de sept jours, puis la destruction de l'ancienne clé.",
    ], [("echange.py", "echange.py"), ("conception.md", "echange/conception.md"), ("procedure.md", "echange/procedure.md"), ("cles.csv", "echange/cles.csv")]),
    "cyber-identites": ("08-projet-final", [
        "Au départ, le compte est désactivé avant de couper les sessions : dans l'autre ordre, la personne peut se reconnecter entre les deux.",
        "À l'élévation, le journal est écrit avant de donner le droit : un arrêt au mauvais moment ne laisse jamais un administrateur inconnu.",
        "Une fonction absente de la matrice est refusée avant toute création : pas de compte à moitié fait.",
        "Le programme utilise un compte de service limité à la gestion des utilisateurs, jamais le compte `admin`.",
        "La politique et le rapport disent qui décide et sous quel délai ; les limites sont écrites, dont les cinq minutes de vie d'un jeton.",
    ], [("acces.py", "acces.py"), ("matrice.csv", "acces/matrice.csv"), ("personnel.csv", "acces/personnel.csv"), ("politique.md", "acces/politique.md"), ("rapport.md", "acces/rapport.md")]),
    "cyber-fondamentaux": ("07-projet-final", [
        "Les preuves sont prises avant toute correction : une faille fermée ne se démontre plus.",
        "Aucun secret dans l'audit : le mot de passe est masqué, et aucun patient n'y figure.",
        "Dans `config.json`, `mot_de_passe_hash` (sorti de `outils/hacher.py`) remplace `mot_de_passe`, `debug` et `export_public` passent à `false`, `essais_max` à 5, `entetes_securite` à `true`.",
        "Le résumé se lit sans connaissance technique ; les preuves rejouables sont dans les constats.",
        "« Ce qui reste à faire » dit aussi ce qui n'a pas été testé.",
    ], [("constats.csv", "audit/constats.csv"), ("rapport.md", "audit/rapport.md")]),
    "ml-kubernetes": ("06-projet-final", [
        "L'Application ne suit que `k8s/` : les entraînements et les tests de charge sont des actions, pas un état à maintenir.",
        "Aucun nombre de pods dans Git pour l'API : le HPA et Argo Rollouts en décident, et Argo CD ne les contredit pas.",
        "Livrer un modèle est un commit d'une ligne, `KORI_MODELE_VERSION` ; le canari décide ensuite s'il reste.",
        "Un refus protège les clients, mais Git demande toujours le mauvais modèle : le `git revert` fait partie de la procédure.",
        "Le runbook dit aussi quoi ne pas faire : relever le seuil de l'analyse pour qu'un modèle passe.",
    ], [("kori.yaml", "argocd/kori.yaml"), ("RUNBOOK.md", "RUNBOOK.md")]),
    "ml-fondamentaux": ("07-projet-final", [
        "Le script part de l'export brut et refait le nettoyage lui-même : aucun fichier intermédiaire à maintenir.",
        "La liste des variables est écrite une fois, sans `sexe` ni `relance_envoyee` : le sexe ne sert qu'à l'audit, après la prédiction.",
        "Le choix entre la logistique et l'arbre se fait en validation croisée sur l'entraînement ; le test ne sert qu'une fois, à la fin.",
        "Une graine partout et des valeurs arrondies : deux lancements écrivent exactement le même `resultats.json`.",
        "La fiche traduit l'AUC pour la direction, et dit ce qui n'a pas été vérifié.",
    ], [("modele_kori.py", "modele_kori.py"), ("FICHE_MODELE.md", "FICHE_MODELE.md")]),
}


# Quand la solution est une suite de commandes plutôt que des fichiers (le script du banc,
# bench/scenarios/git/projet/modifier.py, fait la même chose)
EXTRA: dict[str, str] = {
    "git": r'''## Les commandes

```bash
git switch main && git pull
git switch -c modifier
# … la fonction modifier dans memo.py, puis :
git commit -am "Ajouter la fonction modifier"
# … la commande dans le bloc if __name__ == "__main__", puis :
git commit -am "Ajouter la commande modifier"
git push -u origin modifier

# Camille publie sa fonction (le script du contexte), puis l'intégration :
git switch main && git pull
git merge --no-ff modifier -m "Fusionner la branche modifier (pull request)"
# Conflit : garder les deux fonctions, l'une après l'autre, puis
git add memo.py && git commit --no-edit && git push

# La version : __version__ = "1.1.0" et une section 1.1.0 dans CHANGELOG.md
git commit -am "Version 1.1.0"
git tag -a v1.1.0 -m "Mémo 1.1.0 : modifier une note"
git push && git push origin v1.1.0
```

## Le code

```python
def modifier(numero, texte):
    """Remplace le texte de la note numéro `numero` (à partir de 1)."""
    notes = lister()
    if not 1 <= numero <= len(notes):
        sys.exit(f"Pas de note numéro {numero}")
    notes[numero - 1] = texte
    CARNET.write_text("".join(note + "\n" for note in notes), encoding="utf-8")
```

Et, en premier test du bloc principal :

```python
    if len(sys.argv) > 3 and sys.argv[1] == "modifier":
        modifier(int(sys.argv[2]), " ".join(sys.argv[3:]))
```
''',
}


def _lang(path: str) -> str:
    name = Path(path).name
    return LANG.get(name) or LANG.get(Path(path).suffix, "")


def generate(course: str) -> str:
    _chapter, choix, files = PROJECTS[course]
    lines = [
        "Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification "
        "du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.",
        "",
        "## Les choix importants",
        "",
        *[f"- {c}" for c in choix],
    ]
    if course in EXTRA:
        lines += ["", EXTRA[course].rstrip("\n")]
    if files:
        lines += ["", "## Les fichiers"]
    for source, dest in files:
        content = (REPO / "bench" / "scenarios" / course / "projet" / source).read_text(encoding="utf-8").rstrip("\n")
        lines += ["", f"`{dest}` :", "", f"```{_lang(source)}", content, "```"]
    return "\n".join(lines) + "\n"


def target(course: str) -> Path:
    return REPO / "courses" / course / "chapters" / PROJECTS[course][0] / "corrige.md"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="échoue si un corrigé n'est plus à jour")
    args = parser.parse_args()
    stale = []
    for course in PROJECTS:
        expected = generate(course)
        path = target(course)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                stale.append(str(path.relative_to(REPO)))
        else:
            path.write_text(expected, encoding="utf-8", newline="\n")
            print(f"écrit : {path.relative_to(REPO)}")
    if stale:
        print("Corrigés à régénérer (python bench/corriges.py) :\n  " + "\n  ".join(stale), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
