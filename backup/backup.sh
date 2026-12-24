#!/usr/bin/env bash
# Backup notturno: database e foto su Backblaze B2, cifrati da restic.
# Lo lancia cron come root. Password e chiavi stanno in /root/.saponari-backup.env

# -e: si ferma al primo errore; -u: errore se manca una variabile;
# pipefail: conta anche l'errore a metà di una pipe
set -euo pipefail

# set -a: le variabili lette dal file passano anche a restic
set -a
source /root/.saponari-backup.env
set +a

# I file creati da qui in poi li legge solo root
umask 077
CARTELLA=/var/backups/saponari
FOTO=/var/lib/docker/volumes/saponari-eventi_media/_data
mkdir -p "$CARTELLA"

echo "== Backup del $(date '+%d/%m/%Y %H:%M')"

# 1) Copia del database, da ripristinare con pg_restore.
# Prima un file .tmp: se si interrompe, resta la copia buona di ieri
cd /home/roberto/saponari-eventi
docker compose exec -T db sh -c 'pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$CARTELLA/db.dump.tmp"
mv "$CARTELLA/db.dump.tmp" "$CARTELLA/db.dump"

# 2) Database e foto su Backblaze: restic carica solo le parti nuove
restic backup "$CARTELLA/db.dump" "$FOTO"

# 3) Tiene 7 copie giornaliere e 4 settimanali, il resto lo elimina
restic forget --keep-daily 7 --keep-weekly 4 --prune

echo "== Finito"