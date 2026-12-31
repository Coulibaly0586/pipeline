## La démarche

Tout ce qu'on a fait à la main aux jalons 1 et 2 tient dans un script qui ne dépend que du bucket. On le rejoue dans un projet Compose à part (`-p essai`, port 5441) : la production n'est jamais touchée, et la durée mesurée est celle d'une vraie reprise.

## Les commandes

```bash
cd ~/ardoise
sed -i 's#"127.0.0.1:5440:5432"#"127.0.0.1:${PORT:-5440}:5432"#' compose.yaml
chmod +x restaurer.sh
./restaurer.sh ardoise 5440 ; echo "code $?"        # refusé : le volume ardoise_ardoise_data existe
./restaurer.sh essai 5441 2>&1 | tee livrables/essai.log
docker compose -p essai down -v
```

```text
./wal/000000010000000000000004: FAILED open or read
attention : le bucket est incomplet (voir ci-dessus)
…
restauration vérifiée : 1200 notes, la plus récente du <hier> 09:58:48+00, en 14 s
```

## Une section Durées possible

```markdown
## Durées

- RTO technique (restaurer.sh, mesuré le <date>) : 14 s, sur une machine avec les images déjà téléchargées.
- RTO réel de l'incident : de l'incendie (hier 14:37 UTC) à la base vérifiée (aujourd'hui 09:41) : 19 h,
  dont l'essentiel à attendre et à chercher, pas à restaurer.
```

## Les erreurs fréquentes

- **Un script qui suppose l'état de la machine** (base déjà démarrée, volume déjà là) : il marche chez soi, jamais le jour J. On le rejoue dans un projet **neuf**.
- **Pas de garde-fou** : `./restaurer.sh ardoise 5440` décompresse la sauvegarde par-dessus la production en service.
- **Oublier de ranger l'essai** : son volume reste, et le prochain essai est refusé (à raison).
- **Donner le seul RTO technique** : 14 s, c'est vrai, mais les écoles ont attendu une nuit. Les deux chiffres disent des choses différentes.
