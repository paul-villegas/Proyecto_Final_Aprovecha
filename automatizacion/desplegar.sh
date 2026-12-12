#!/bin/bash

set -euo pipefail

cd "$(dirname "$0")/.."

CONFIG="configuracion/servicio.env"

echo "=== DESPLIEGUE AUTOMATIZADO APROVECHA ==="
date

echo "1. Validando configuracion"
docker compose --env-file "$CONFIG" config --quiet

echo "2. Descargando imagen de Aprovecha"
docker compose --env-file "$CONFIG" pull api

echo "3. Desplegando servicios"
docker compose --env-file "$CONFIG" up -d --no-build --wait

echo "4. Actualizando proxy Nginx"
docker compose --env-file "$CONFIG" restart nginx

echo "5. Verificando contenedores"
docker compose --env-file "$CONFIG" ps

echo "6. Verificando disponibilidad"
WEB_PORT=$(grep '^WEB_PORT=' "$CONFIG" | cut -d= -f2)

curl --fail --retry 10 --retry-all-errors \
    --max-time 5 \
    "http://127.0.0.1:${WEB_PORT}/health"

echo

echo "7. Verificando version"
curl --fail "http://127.0.0.1:${WEB_PORT}/"
echo

echo "DESPLIEGUE COMPLETADO CORRECTAMENTE"
