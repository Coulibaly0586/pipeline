# Le serveur d'administration : pas de mot de passe, pas de clé permanente, seulement des certificats
FROM alpine:3.23
RUN apk add --no-cache openssh-server sudo && ssh-keygen -A \
  && for u in exploitation consultation; do adduser -D -s /bin/sh "$u" && sed -i "s/^$u:!/$u:*/" /etc/shadow; done \
  && mkdir -p /var/log/akwaba && echo "2026-12-31 08:00 rendez-vous démarré" > /var/log/akwaba/rendezvous.log \
  && printf '#!/bin/sh\necho "rendez-vous redémarré par $(id -un), demandé par ${SUDO_USER:-personne}"\n' > /usr/local/bin/redemarrer-rendezvous && chmod 755 /usr/local/bin/redemarrer-rendezvous
COPY sshd_config /etc/ssh/sshd_config
COPY demarrer.sh /demarrer.sh
CMD ["sh", "/demarrer.sh"]
