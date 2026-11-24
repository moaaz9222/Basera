#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "============================================================"
echo "  Retina AI - Starting Application (Docker)"
echo "============================================================"

if ! command -v docker >/dev/null 2>&1; then
    echo "[ERROR] Docker is not installed."
    echo "Install Docker Desktop from: https://www.docker.com/products/docker-desktop/"
    exit 1
fi

if ! docker info >/dev/null 2>&1; then
    echo "[ERROR] Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

echo "Building and starting Retina AI (the first run takes a few minutes)..."
docker compose up -d --build

sleep 4
URL="http://localhost:6080"
if command -v open >/dev/null 2>&1; then
    open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL" >/dev/null 2>&1 || true
fi

echo ""
echo "============================================================"
echo "  Retina AI is running!"
echo "  Browser URL : $URL"
echo "  To stop     : docker compose down"
echo "============================================================"
