"""Private local crop session. Only enumerated page images are accessible."""
import json
import secrets
from threading import Lock

import cv2 as cv
from fastapi import APIRouter, Depends, Header, HTTPException, Response
from fastapi.responses import FileResponse

from ingest import PRIVATE, inventory
from layout import rectify, suggest
from pipeline import VERSION, apply_crop, approved

code = secrets.token_hex(10)
lock = Lock()


def authorize(authorization: str = Header(default="")):
    if not secrets.compare_digest(authorization.encode(), f"Bearer {code}".encode()):
        raise HTTPException(401)


router = APIRouter(prefix="/crop", dependencies=[Depends(authorize)])
headers = {"Cache-Control": "no-store"}


def entries():
    for index, digest in enumerate(inventory(), 1):
        base = PRIVATE / f"{VERSION}-{digest}"
        if not (base / "manifest.json").exists():
            continue
        for n, page in enumerate(json.loads((base / "manifest.json").read_text())["pages"], 1):
            yield base / str(n), page, f"Document {index} · Page {n}"


def lookup(key):
    for folder, page, _ in entries():
        if key == page["page_id"]:
            return folder
    raise HTTPException(404)


@router.get("")
def listing():
    result = []
    for folder, page, label in entries():
        current = approved(folder)
        corners = json.loads((current / "layout.json").read_text())["corners"] if current else page["corners"]
        result.append(dict(label=label, key=page["page_id"], points=corners, done=bool(current)))
    return result


@router.get("/{key}/{kind}")
def image(key: str, kind: str):
    folder = lookup(key)
    if kind == "auto":
        return suggest(cv.imread(str(folder / "source.png")))
    if kind == "source":
        return FileResponse(folder / "source.png", headers=headers)
    current = approved(folder)
    if current and kind in ("overlay", "page"):
        return FileResponse(current / f"{kind}.png", headers=headers)
    raise HTTPException(404)


@router.post("/{key}/{action}")
def crop(key: str, action: str, points: list[list[int]]):
    folder = lookup(key)
    if action not in ("preview", "confirm"):
        raise HTTPException(404)
    with lock:
        try:
            if action == "preview":
                page, _ = rectify(cv.imread(str(folder / "source.png")), points)
                return Response(cv.imencode(".png", page)[1].tobytes(), media_type="image/png", headers=headers)
            return apply_crop(folder, key, points)
        except (ValueError, OverflowError):
            raise HTTPException(422, "Invalid corners") from None
