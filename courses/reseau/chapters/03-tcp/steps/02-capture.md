---
title: Une connexion capturée
points: 40
checks:
  - name: "captures/poignee.pcap contient la poignée de main (SYN et SYN-ACK)"
    run: |-
      docker compose cp captures/poignee.pcap outils:/tmp/verif.pcap > /dev/null 2>&1 && docker compose exec -T outils tcpdump -nn -r /tmp/verif.pcap 'tcp[tcpflags] & tcp-syn != 0' 2>/dev/null | wc -l
    expect:
      gt: 1
  - name: "… et la fermeture (FIN)"
    run: |-
      docker compose cp captures/poignee.pcap outils:/tmp/verif.pcap > /dev/null 2>&1 && docker compose exec -T outils tcpdump -nn -r /tmp/verif.pcap 'tcp[tcpflags] & tcp-fin != 0' 2>/dev/null | wc -l
    expect:
      gt: 0
  - name: "… et la requête HTTP elle-même"
    run: |-
      docker compose cp captures/poignee.pcap outils:/tmp/verif.pcap > /dev/null 2>&1 && docker compose exec -T outils tcpdump -nn -A -r /tmp/verif.pcap 2>/dev/null | grep -c "GET / HTTP/1.1"
    expect:
      gt: 0
hints:
  - "-p : pas de mode promiscuité, inutile ici. -U écrit chaque paquet aussitôt : sans lui, tcpdump garde les paquets en mémoire et le fichier peut rester vide."
  - "docker compose cp copie un fichier entre un conteneur et ta machine, dans les deux sens."
---

`tcpdump` tourne dans `outils` (les capacités nécessaires sont accordées par défaut aux conteneurs) : il enregistre ce qui passe sur le port 80, pendant une requête vers le proxy.

```bash
cd ~/memo-reseau && mkdir -p captures
docker compose exec -d outils tcpdump -i eth0 -p -U -w /tmp/poignee.pcap 'tcp port 80'
sleep 2
docker compose exec outils curl -s -o /dev/null -w '%{http_code}\n' http://10.10.1.10/
sleep 1
docker compose exec outils pkill tcpdump
docker compose cp outils:/tmp/poignee.pcap captures/poignee.pcap
```

Lis la capture :

```bash
docker compose exec outils tcpdump -nn -r /tmp/poignee.pcap
```

Repère, dans la colonne `Flags` : `[S]` (SYN), `[S.]` (SYN, ACK), `[.]` (ACK), `[P.]` (des données, la requête puis la réponse), `[F.]` (FIN). Le contenu HTTP passe **en clair** :

```bash
docker compose exec outils tcpdump -nn -A -r /tmp/poignee.pcap | grep -A3 "GET /"
```

N'importe qui sur le chemin peut lire ces données : c'est ce que TLS corrigera au chapitre 5.

> 💡 Le fichier `captures/poignee.pcap` s'ouvre aussi dans Wireshark, sur ta machine.
