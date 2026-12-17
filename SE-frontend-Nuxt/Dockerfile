# syntax=docker/dockerfile:1

# ---------- Fase 1: build di Nuxt ----------
FROM node:24-slim AS build
WORKDIR /app
# Prima le dipendenze (cache), poi il codice
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# Crea .output/: server Node + file per il browser, già completo di ciò che gli serve
RUN npm run build

# ---------- Fase 2: immagine finale ----------
# Qui non entrano node_modules né i sorgenti: solo .output
FROM node:24-slim
# La documentazione di Nuxt chiede di impostarlo quando si avvia il server
ENV NODE_ENV=production
WORKDIR /app
COPY --from=build /app/.output ./.output
# L'immagine di Node ha già un utente senza privilegi che si chiama "node"
USER node
# Solo documentazione: Nuxt ascolta sulla 3000 e su tutti gli indirizzi (0.0.0.0) di default
EXPOSE 3000
CMD ["node", ".output/server/index.mjs"]