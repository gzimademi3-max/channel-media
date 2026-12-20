#!/usr/bin/env bash
# Installiert Postiz (self-hosted) neben dem Kraken-Trader und hängt es an dessen Caddy.
# Erreichbar danach unter https://postiz.pickasim.tech
# Geheimnisse (JWT, DB-Passwort) werden auf dem Server erzeugt und nur dort gespeichert.
set -euo pipefail

DOMAIN_PZ="postiz.pickasim.tech"
CADDY="kraken-trader-caddy-1"
CADDYFILE="/root/kraken-trader/Caddyfile"

echo "== Prüfe Caddy vom Trading-Bot"
NET=$(docker inspect "$CADDY" --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}' | awk '{print $1}')
MOUNT=$(docker inspect "$CADDY" --format '{{range .Mounts}}{{if eq .Source "'"$CADDYFILE"'"}}{{.Destination}}{{end}}{{end}}')
[ -n "$NET" ]   || { echo "Netzwerk von Caddy nicht gefunden - Abbruch"; exit 1; }
[ -n "$MOUNT" ] || { echo "Caddyfile ist nicht als Datei eingebunden - Abbruch, nichts geändert"; exit 1; }
echo "   Netzwerk: $NET | Caddyfile im Container: $MOUNT"

echo "== Lade Postiz"
cd /root
[ -d postiz ] || git clone --depth 1 https://github.com/gitroomhq/postiz-docker-compose postiz
cd postiz

if [ ! -f .secrets ]; then
  { echo "JWT=$(openssl rand -hex 32)"; echo "PGPW=$(openssl rand -hex 16)"; } > .secrets
  chmod 600 .secrets
fi
. ./.secrets

cat > docker-compose.override.yml <<EOF
services:
  postiz:
    environment:
      MAIN_URL: 'https://$DOMAIN_PZ'
      FRONTEND_URL: 'https://$DOMAIN_PZ'
      NEXT_PUBLIC_BACKEND_URL: 'https://$DOMAIN_PZ/api'
      JWT_SECRET: '$JWT'
      DATABASE_URL: 'postgresql://postiz-user:$PGPW@postiz-postgres:5432/postiz-db-local'
    ports: !reset []
    networks:
      - postiz-network
      - temporal-network
      - caddy
  postiz-postgres:
    environment:
      POSTGRES_PASSWORD: '$PGPW'
  temporal-ui:
    profiles: [debug]
  temporal-admin-tools:
    profiles: [debug]
networks:
  caddy:
    external: true
    name: $NET
EOF

echo "== Starte Postiz (erster Start dauert einige Minuten)"
docker compose pull -q
docker compose up -d

echo "== Trage $DOMAIN_PZ in Caddy ein"
if ! grep -q "$DOMAIN_PZ" "$CADDYFILE"; then
  cp "$CADDYFILE" "$CADDYFILE.bak"
  printf '\n%s {\n\treverse_proxy postiz:5000\n}\n' "$DOMAIN_PZ" >> "$CADDYFILE"
fi
docker restart "$CADDY" >/dev/null  # restart statt reload: Datei-Mount wird sonst evtl. nicht neu gelesen

echo "== Fertig. Status:"
docker compose ps --format "table {{.Name}}\t{{.Status}}"
free -h
echo "Postiz braucht beim ersten Start 3-5 Minuten. Danach: https://$DOMAIN_PZ"
