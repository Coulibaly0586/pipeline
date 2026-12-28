# Étape 1 : le service, son nom dans la zone, son certificat
# (le service stats est ajouté à compose.yaml avant « networks: », voir compose-stats.yaml)
docker compose up -d --build stats

# Le nom : un alias du proxy, et un numéro de série qui augmente
echo "stats   IN CNAME proxy" >> dns/memo.lab.zone
python3 - <<'PY'
import re
p = "dns/memo.lab.zone"
s = open(p, encoding="utf-8").read()
s = re.sub(r"(admin\.memo\.lab\. )(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), s)
open(p, "w", encoding="utf-8").write(s)
PY

# Le certificat : une clé (600), une demande, la signature par l'AC du lab pour 90 jours
cd tls
umask 077
openssl req -newkey rsa:2048 -nodes -keyout stats.key -out stats.csr -subj "/CN=stats.memo.lab"
umask 022
openssl x509 -req -in stats.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out stats.crt -days 90 -extfile stats.ext
openssl verify -CAfile ca.crt stats.crt
