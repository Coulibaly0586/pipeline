---
title: Une zone memo.lab avec CoreDNS
points: 40
checks:
  - name: "CoreDNS fait autorité sur memo.lab (réponse avec le drapeau aa)"
    run: |-
      docker compose exec -T outils dig @10.10.1.53 memo.lab SOA | grep -c "flags:.* aa"
    expect:
      equals: "1"
  - name: "www.memo.lab est un alias du proxy (10.10.1.10)"
    run: |-
      docker compose exec -T outils dig +short www.memo.lab | tr '\n' ' '
    expect:
      equals: "proxy.memo.lab. 10.10.1.10 "
  - name: "Les réponses de la zone ont un TTL de 60 secondes"
    run: |-
      docker compose exec -T outils dig @10.10.1.53 +noall +answer proxy.memo.lab | awk '{print $2}'
    expect:
      equals: "60"
  - name: "Les noms des services Docker se résolvent toujours"
    run: |-
      docker compose exec -T outils dig +short proxy
    expect:
      equals: "10.10.1.10"
hints:
  - "dig @10.10.1.53 interroge CoreDNS directement ; sans @, la question passe par le DNS intégré de Docker."
  - "docker compose logs dns : une erreur dans le fichier de zone s'y affiche."
  - "Les noms se terminent par un point dans la zone (proxy.memo.lab.) : sans lui, l'origine est ajoutée."
---

La configuration de CoreDNS, `dns/Corefile` : il fait autorité sur `memo.lab`, et transmet le reste au DNS intégré de Docker.

```bash
cd ~/memo-reseau && mkdir -p dns
```

```text
memo.lab {
    file /etc/coredns/memo.lab.zone {
        reload 5s
    }
    log
    errors
}

. {
    forward . 127.0.0.11
    errors
}
```

La zone, `dns/memo.lab.zone` :

```text
$ORIGIN memo.lab.
$TTL 60
@       IN SOA  ns.memo.lab. admin.memo.lab. 2026122701 3600 600 86400 60
@       IN NS   ns.memo.lab.
@       IN TXT  "v=spf1 -all"
ns      IN A    10.10.1.53
proxy   IN A    10.10.1.10
www     IN CNAME proxy
```

Le service, dans `compose.yaml` (avant `networks:` en fin de fichier), relié aux deux réseaux :

```yaml
  dns:
    image: coredns/coredns:1.15.0
    command: ["-conf", "/etc/coredns/Corefile"]
    volumes:
      - ./dns:/etc/coredns:ro
    networks:
      front:
        ipv4_address: 10.10.1.53
      back:
        ipv4_address: 10.10.2.53
    restart: unless-stopped
```

Et dans le service `outils`, sous `image:`, la ligne qui indique à Docker où envoyer les questions qu'il ne sait pas résoudre :

```yaml
    dns: [10.10.1.53]
```

```bash
docker compose up -d
docker compose exec outils dig @10.10.1.53 memo.lab SOA      # flags: qr aa : réponse qui fait autorité
docker compose exec outils dig www.memo.lab                  # CNAME, puis A
docker compose exec outils dig +short proxy                  # un nom de service : le DNS de Docker
docker compose exec outils cat /etc/resolv.conf              # nameserver 127.0.0.11
```
