#!/usr/bin/env bash
#
# Despliegue de ESTE proyecto en el VPS. Lo ejecuta el despachador
# (/home/ubuntu/bin/deploy.sh) después de traer el código nuevo.
# También a mano. Para probar en otro puerto:  GASOLINA_PORT=8788 ./deploy.sh

set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

export GASOLINA_PORT="${GASOLINA_PORT:-8787}"
export GASOLINA_DATOS="${GASOLINA_DATOS:-/home/ubuntu/apps/datos/gasolina}"

# Si no existe, Docker la crearía como root y el updater no podría escribir.
mkdir -p "$GASOLINA_DATOS/public"

echo "==> docker compose up -d --build"
docker compose up -d --build --remove-orphans --wait --wait-timeout 90
docker compose ps

URL="http://127.0.0.1:$GASOLINA_PORT/"
echo "==> Comprobando $URL"
if ! curl -fsS -m 10 -o /dev/null "$URL"; then
  docker compose logs --tail 25
  echo "ERROR: la web no responde bien en $URL" >&2
  exit 1
fi

echo "==> Logs del arranque"
docker compose logs --tail 25
echo "OK: la web responde en $URL"
