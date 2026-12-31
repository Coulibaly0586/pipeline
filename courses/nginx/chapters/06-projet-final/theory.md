## Le bleu/vert

La mise à jour progressive remplace les instances une par une. Le **bleu/vert** fait autrement : la nouvelle version (le groupe **vert**) démarre **entièrement** à côté de l'ancienne (le **bleu**), on la vérifie tranquillement, puis on **bascule** tout le trafic d'un coup. En cas de problème, on rebascule vers le bleu, toujours là : le retour arrière prend une seconde.

```
               ┌─► memo_bleu (2.0.0)   ← l'actif aujourd'hui
client ─► nginx┤
               └─► memo_vert (2.1.0)   ← démarré, vérifié, prêt
```

## La bascule dans nginx

Deux groupes, et un petit fichier qui dit lequel est actif :

```nginx
upstream memo_bleu { server memo1:8080 …; server memo2:8080 …; server memo3:8080 …; }
upstream memo_vert { server memo-vert1:8080 …; server memo-vert2:8080 …; server memo-vert3:8080 …; }

include /etc/nginx/conf.d/actif.inc;      # contient : map $host $actif { default memo_bleu; }

location /api/ {
    rewrite ^/api/(.*)$ /$1 break;        # avec une variable, proxy_pass ne retire pas /api/ tout seul
    proxy_pass http://$actif;
}
```

Basculer, c'est réécrire `actif.inc`, tester, et **recharger** : nginx termine les requêtes en cours avec l'ancien groupe et envoie les nouvelles au nouveau. Aucune connexion n'est coupée.

## Le script de bascule

Une bascule à la main finit un jour par une faute de frappe. Le script de l'équipe, `basculer.sh <bleu|vert>` :

1. **vérifie** que les instances du groupe cible répondent : on ne bascule jamais vers un groupe en panne ;
2. écrit `actif.inc` ;
3. teste la configuration (`nginx -t`), et remet l'ancien fichier si le test échoue ;
4. recharge nginx ;
5. **vérifie** que la version servie est bien celle du groupe cible.

## Mesurer

« Il n'y a pas eu d'erreur » ne vaut rien sans mesure : un client interroge Mémo en continu pendant la bascule, et note chaque code de réponse.
