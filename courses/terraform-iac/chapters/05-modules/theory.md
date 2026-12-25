## Un module

Un **module** est un dossier de fichiers Terraform qu'on appelle avec des paramètres. Chaque configuration est déjà un module (le module **racine**) ; on en extrait d'autres pour **réutiliser** un ensemble de ressources :

```hcl
module "memo" {
  source = "./modules/service"   # un dossier local, un dépôt Git, ou le registre public
  nom    = "memo"                # ses variables d'entrée
}
```

Ses ressources s'appellent alors `module.memo.docker_container.this`, et ses **outputs** sont lus par `module.memo.nom`.

## Bien concevoir un module

- des **entrées** typées et documentées, avec des valeurs par défaut raisonnables ;
- des **sorties** pour ce dont l'appelant a besoin ;
- une seule responsabilité (« un service web avec son volume ») ;
- des comportements optionnels avec `count`, `for_each` et `dynamic` (ici : un volume seulement si on en demande un).

## Refactoriser sans casser : moved

Déplacer une ressource dans un module change son **adresse** : sans précaution, Terraform détruirait l'ancienne et en créerait une nouvelle. Le bloc **`moved`** dit où elle a déménagé :

```hcl
moved {
  from = docker_container.memo
  to   = module.memo.docker_container.this
}
```

Le plan annonce alors « *has moved to* », et **0 to destroy**. La preuve qu'une refactorisation est réussie : `plan -detailed-exitcode` renvoie **0**.

> 💡 Les blocs `import` (adopter une ressource existante) et `removed` (cesser de gérer sans détruire) suivent la même idée : modifier le state par le code, relu en pull request.
