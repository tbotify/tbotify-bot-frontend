#!/usr/bin/env bash
set -e

# Переходим в родительскую директорию (корень проекта) относительно скрипта
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "Пересборка и перезапуск контейнеров в $PROJECT_DIR..."
docker compose up -d --build --remove-orphans

echo "Готово! Текущий статус:"
docker compose ps