# syntax=docker/dockerfile:1
# ===============================================================
#  Frontend Next.js - même recette que Nourri (chapitre 13)
#  3 étapes : deps -> builder -> runner
# ===============================================================

# ---------- Étape 1 : deps ---------------------------------------
FROM node:26-alpine AS deps
RUN apk add --no-cache libc6-compat
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# ---------- Étape 2 : builder ------------------------------------
FROM node:26-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

# ---------- Étape 3 : runner -------------------------------------
FROM node:26-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=3000 \
    HOSTNAME=0.0.0.0

# - correctifs de sécurité d'Alpine publiés après l'image de base (ex. BusyBox) ;
# - npm, npx et corepack retirés : inutiles pour `node server.js`, et leurs
#   dépendances embarquées (tar…) remontaient des CVE au scan Trivy de la CI.
RUN apk upgrade --no-cache \
 && rm -rf /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/corepack \
           /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack \
 && addgroup -S -g 1001 nodejs && adduser -S -u 1001 -G nodejs nextjs

COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static
COPY --from=builder --chown=nextjs:nodejs /app/public ./public

# Version affichée dans le pied de page (tag sha-xxxxxxx passé par la CI)
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

USER nextjs
EXPOSE 3000

HEALTHCHECK --interval=15s --timeout=3s --start-period=15s --retries=3 \
  CMD ["wget", "-q", "--spider", "http://127.0.0.1:3000/"]

ENTRYPOINT ["node"]
CMD ["server.js"]
