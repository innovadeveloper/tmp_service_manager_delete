#!/bin/bash
# Compila el proyecto a un binario standalone con PyInstaller.
# Requisito: pip install pyinstaller (o incluido en el entorno virtual)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "→ Instalando dependencias..."
pip install -r <(pip-compile pyproject.toml -q 2>/dev/null || echo "") 2>/dev/null || \
pip install httpx redis filelock pydantic pydantic-settings typer pyinstaller

echo "→ Compilando binario..."
pyinstaller \
  --onefile \
  --name janus-manager \
  --distpath ../dist \
  main.py

echo ""
echo "Binario generado en: ../dist/janus-manager"
echo "Uso: ../dist/janus-manager --help"
