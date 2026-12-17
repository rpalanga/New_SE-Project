# syntax=docker/dockerfile:1

# ---------- Fase 1: CSS e JS della dashboard (Node) ----------
# "AS assets" dà un nome alla fase, per prenderne i file più sotto
FROM node:24-slim AS assets
WORKDIR /app
# Prima solo i file delle dipendenze: se non cambiano, Docker riusa npm ci dalla cache
COPY package.json package-lock.json ./
RUN npm ci
# Poi il resto: Tailwind legge templates/ e i forms.py per trovare le classi
COPY . .
# copy:js + build:css -> static/js/flowbite.min.js* e static/css/app.css
RUN npm run build

# ---------- Fase 2: immagine finale (Python) ----------
# Di Node qui non resta niente, tranne quello che copiamo con COPY --from
FROM python:3.13-slim
# Niente file .pyc; log stampati subito, così "docker logs" li mostra in tempo reale
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
# Stesso trucco della cache: prima le dipendenze, poi il codice
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# CSS e JS appena costruiti nella fase 1
COPY --from=assets /app/static ./static
# collectstatic dentro la build: il CSS giusto finisce nell'immagine.
# Le settings pretendono queste variabili, ma collectstatic non le usa.
# Valori FINTI: si leggono in "docker history", quindi mai segreti veri qui.
RUN SECRET_KEY=solo-per-la-build \
    DATABASE_URL=sqlite:////tmp/build.sqlite3 \
    CORS_ALLOWED_ORIGINS= \
    ADMIN_EMAIL= \
    DEBUG=False \
    python manage.py collectstatic --noinput
# Utente senza privilegi, con una home (gunicorn ci crea il suo socket di controllo).
# media/ è sua: lì Django salva le foto caricate dalla dashboard.
RUN useradd --create-home django \
    && mkdir -p media \
    && chown django media
USER django
# Solo documentazione: la porta la collega compose
EXPOSE 8000
# 0.0.0.0 = raggiungibile dagli altri container; 3 worker per i 2 vCPU della VPS;
# "-" = log di ogni richiesta a schermo (di default gunicorn non li scrive)
CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]