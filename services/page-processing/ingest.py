"""Read bounded local documents without accepting caller-supplied paths."""
import hashlib
import math
import os
from pathlib import Path

import cv2
import numpy as np
import pypdfium2 as pdf
from PIL import Image

SOURCE = Path(__file__).resolve().parents[2] / "datasets"
PRIVATE = Path.home() / "Library/Application Support/TafsirAI"
MAX_BYTES = 64 * 1024**2
MAX_PIXELS = 12_000_000


def inventory():
    docs = {}
    for folder in (SOURCE, SOURCE / "raw"):
        if folder.is_symlink():
            raise ValueError("Unsafe source")
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() not in {".png", ".pdf"}:
                continue
            if path.is_symlink() or not path.is_file():
                raise ValueError("Unsafe file")
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            docs[digest] = path
    return docs


def dimensions(w, h):
    if min(w, h) < 64 or max(w, h) > 8000 or w*h > MAX_PIXELS:
        raise ValueError("Unsupported dimensions")


def pages(path, digest):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Oversized or changed document")
    if path.suffix.lower() == ".png":
        from io import BytesIO
        with Image.open(BytesIO(data), formats=["PNG"]) as image:
            dimensions(*image.size)
            if image.n_frames != 1:
                raise ValueError("Animated PNG")
            rgba = image.convert("RGBA")
            canvas = Image.new("RGB", image.size, "white")
            canvas.paste(rgba, mask=rgba.getchannel("A"))
            yield cv2.cvtColor(np.asarray(canvas), cv2.COLOR_RGB2BGR)
        return
    with pdf.PdfDocument(data) as doc:
        if not 1 <= len(doc) <= 20:
            raise ValueError("Page limit")
        for page in doc:
            try:
                dimensions(*(math.ceil(x*2) for x in page.get_size()))
                bitmap = page.render(scale=2)
                try:
                    yield cv2.cvtColor(np.asarray(bitmap.to_pil().convert("RGB")), cv2.COLOR_RGB2BGR)
                finally:
                    bitmap.close()
            finally:
                page.close()
