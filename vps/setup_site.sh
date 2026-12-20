#!/usr/bin/env bash
# Stellt die Website pickasim.tech (Startseite, Datenschutz, AGB) auf dem VPS bereit.
# Läuft als kleiner nginx-Container im Netzwerk des Trading-Bot-Caddy.
set -euo pipefail

REF="${1:-main}"
RAW="https://raw.githubusercontent.com/gzimademi3-max/channel-media/$REF/vps/site"
SITE=/root/pickasim-site
CADDY="kraken-trader-caddy-1"
CADDYFILE="/root/kraken-trader/Caddyfile"

read -r -p "Name des Betreibers (steht auf der Website): " OWNER </dev/tty
read -r -p "Kontakt-E-Mail (steht auf der Website): " EMAIL </dev/tty

mkdir -p "$SITE"
for f in index.html privacy.html terms.html style.css; do
  curl -fsSL "$RAW/$f" -o "$SITE/$f"
done
sed -i "s|__OWNER__|$OWNER|g; s|__EMAIL__|$EMAIL|g" "$SITE"/*.html

NET=$(docker inspect "$CADDY" --format '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}' | awk '{print $1}')
docker rm -f pickasim-site >/dev/null 2>&1 || true
docker run -d --name pickasim-site --restart always --network "$NET" \
  -v "$SITE":/usr/share/nginx/html:ro --memory 64m nginx:alpine >/dev/null

if ! grep -q "^pickasim.tech" "$CADDYFILE"; then
  cp "$CADDYFILE" "$CADDYFILE.bak2"
  printf '\npickasim.tech, www.pickasim.tech {\n\treverse_proxy pickasim-site:80\n}\n' >> "$CADDYFILE"
fi
docker restart "$CADDY" >/dev/null
sleep 15
echo "== Fertig. Test:"
curl -s -o /dev/null -w "pickasim.tech -> HTTP %{http_code}\n" https://pickasim.tech/ || echo "Zertifikat noch nicht bereit - in 1 Minute nochmals im Browser testen"
