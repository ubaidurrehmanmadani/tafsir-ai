#!/bin/sh
set -eu
cd "$(dirname "$0")/services/page-processing"
if [ -z "${TAFSIR_TOKEN:-}" ]; then
    TAFSIR_TOKEN=$(openssl rand -hex 32)
    export TAFSIR_TOKEN
fi
exec .venv/bin/python api.py
