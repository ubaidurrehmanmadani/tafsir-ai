#!/bin/sh
set -eu
cd "$(dirname "$0")"
export UV_PYTHON_INSTALL_DIR="$PWD/.runtime/python" UV_CACHE_DIR="$PWD/.uv-cache"
uv=.bootstrap/bin/uv
"$uv" venv --python 3.11 --managed-python .venv
if [ ! -f requirements.lock ]; then
  "$uv" pip compile requirements.in --only-binary :all: --generate-hashes -o requirements.lock >/dev/null
fi
"$uv" pip sync --dry-run --require-hashes --only-binary :all: requirements.lock
"$uv" pip sync --require-hashes --only-binary :all: requirements.lock
"$uv" pip check
.venv/bin/python -c 'import cv2,numpy,fastapi,pypdfium2; print(cv2.__version__)'
