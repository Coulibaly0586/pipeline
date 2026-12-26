# Lab Pipeline dans Codespaces

Un terminal Linux prêt à l'emploi, dans ton navigateur : **Docker**, **git**, **gh** et la CLI **`pipeline`** sont installés.

## Pour commencer

1. Ouvre un terminal : menu ☰ › *Terminal* › *Nouveau terminal* (ou <kbd>Ctrl</kbd>+<kbd>`</kbd>).
2. Sur le site, va sur **Mon profil** et génère un jeton pour la CLI. Copie la commande affichée, puis colle-la dans le terminal :
   ```bash
   pipeline login <jeton> --site <adresse du site>
   ```
3. Suis le cours. Le dossier de travail (`~/memo-k8s`, `~/memo-infra`…) se crée dans ton répertoire personnel, comme sur la VM du lab. Après chaque étape :
   ```bash
   pipeline check <cours> <chapitre>
   ```

Ce dossier (`/workspaces/pipeline`) contient le code de la plateforme : tu n'as pas besoin d'y toucher.

## Le quota gratuit

GitHub offre **120 heures-cœur par mois** : environ **60 heures** sur cette machine à 2 cœurs. Le temps est compté tant que le codespace tourne :

- arrête-le quand tu as fini (☰ › *Codespaces : Arrêter le codespace actuel*) ; sinon il s'arrête seul après 30 minutes d'inactivité ;
- ton travail est conservé à l'arrêt, et le bouton du cours rouvre **le même** codespace ;
- un codespace inutilisé est supprimé au bout de 30 jours : pousse ton travail sur GitHub.

Suivi de ta consommation : [github.com/settings/billing](https://github.com/settings/billing).

## Ce qui ne marche pas ici

Codespaces n'a pas **systemd**, et Docker y tourne dans un conteneur. Les cours **Linux** (services, pare-feu) et **Docker** (installation, configuration du démon) se font sur la VM du lab : voir [lab/README.md](../../lab/README.md).
