---
title: Écrire le Dockerfile multi-stage
points: 25
checks:
  - name: "Le Dockerfile contient au moins 3 étapes (FROM)"
    run: |-
      grep -ciE '^FROM[[:space:]]' nextjs/Dockerfile
    expect:
      gt: 2
  - name: "Une étape récupère des fichiers d'une autre (COPY --from=)"
    run: |-
      grep -Eq '^COPY[[:space:]]+(--[a-z]+=[^ ]+[[:space:]]+)*--from=' nextjs/Dockerfile
    expect:
      exit_code: 0
  - name: "La dernière instruction USER désigne un utilisateur non-root"
    run: |-
      grep -iE '^USER[[:space:]]' nextjs/Dockerfile | tail -n 1 | awk '{print $2}' | cut -d: -f1
    expect:
      matches: "^(?!root$|0$)\\S+$"
hints:
  - "Chaque étape commence par `FROM <image> AS <nom>`."
  - "Dans l'étape `runner`, copie `.next/standalone`, `.next/static` et `public` depuis `builder`."
  - "Crée l'utilisateur avec `addgroup -S` / `adduser -S` (syntaxe Alpine), puis `USER nextjs`."
---

Crée `~/nourri/nextjs/Dockerfile`. Lis les commentaires : chaque étape a **un seul rôle**.

```dockerfile
# syntax=docker/dockerfile:1

# ---------- Étape 1 : deps - installation des dépendances -------
FROM node:22-alpine AS deps
# libc6-compat : requis par certains binaires natifs sur Alpine
RUN apk add --no-cache libc6-compat
WORKDIR /app
# Manifestes d'abord => layer en cache (chapitre 12)
COPY package.json package-lock.json ./
RUN npm ci

# ---------- Étape 2 : builder - compilation Next.js -------------
FROM node:22-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .

# ARG : disponible uniquement pendant le build (chapitre 15)
ARG NEXT_PUBLIC_SITE_URL=https://nourri.localhost
ENV NEXT_PUBLIC_SITE_URL=${NEXT_PUBLIC_SITE_URL}
ENV NEXT_TELEMETRY_DISABLED=1

RUN npm run build

# ---------- Étape 3 : runner - image minimale de production -----
FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=3000 \
    HOSTNAME=0.0.0.0

# Utilisateur non-root
RUN addgroup -S -g 1001 nodejs && adduser -S -u 1001 -G nodejs nextjs

# Seuls les artefacts nécessaires sont copiés depuis le builder
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs
EXPOSE 3000
ENTRYPOINT ["node"]
CMD ["server.js"]
```

**Pourquoi `HOSTNAME=0.0.0.0` ?** Sans ça, le serveur Next.js n'écoute que sur l'interface interne du conteneur et n'est pas joignable via `-p`.
