"""Single-worker loopback service for already inventoried documents."""
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path
from threading import Lock

import uvicorn
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse

from ingest import PRIVATE, inventory
from pipeline import VERSION, summary
from crop_ui import router, code

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
busy = Lock()
app.include_router(router)


@app.get("/", response_class=HTMLResponse)
def status():
    return Path(__file__).with_name("status.html").read_text(encoding="utf-8")


@app.post("/documents/{digest}/process")
def process(digest: str, authorization: str = Header(default="")):
    token = os.environ.get("TAFSIR_TOKEN", "")
    if len(token) < 32 or not secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401)
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise HTTPException(400)
    if not busy.acquire(blocking=False):
        raise HTTPException(503)
    try:
        if digest not in inventory():
            raise HTTPException(404)
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("worker.py")), digest],
                                timeout=120, stderr=subprocess.DEVNULL)
        if result.returncode:
            raise HTTPException(422, "Document processing failed")
        return summary(PRIVATE / f"{VERSION}-{digest}")
    except subprocess.TimeoutExpired:
        raise HTTPException(504) from None
    finally:
        busy.release()


if __name__ == "__main__":
    if len(os.environ.get("TAFSIR_TOKEN", "")) < 32:
        raise SystemExit("Set a private TAFSIR_TOKEN of at least 32 characters")
    print("Private crop code:", code, flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8173, access_log=False, proxy_headers=False)
