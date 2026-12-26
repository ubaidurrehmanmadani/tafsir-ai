"""Offline processing and atomic publication of immutable proposals."""
import json
import os
import tempfile
import time
from pathlib import Path

import cv2 as cv
import numpy as np

from ingest import PRIVATE, inventory, pages
from layout import suggest, preview, masks, normalize, project, segment

VERSION = "v2"


def save(path, image):
    if not cv.imwrite(str(path), image):
        raise IOError("Image write failed")


def process(image, folder, page_id, points):
    folder.mkdir()
    save(folder / "source.png", image)
    page, matrix, corners, angle, warnings = normalize(image, points)
    ink, red, blue = masks(page)
    overlay = page.copy()
    candidate, offsets = preview(page, ink)
    save(folder / "preview_only.png", candidate)
    inverse = np.linalg.inv(matrix)
    remaining = ink.copy()
    for name, pixels in [("page", page), ("red", red.astype("uint8")*255),
                         ("blue", blue.astype("uint8")*255), ("ink", ink)]:
        save(folder / f"{name}.png", pixels)
    lines = []
    for order, (box, side, kind) in enumerate(segment(ink, red), 1):
        x,y,r,b = box
        polygon = project([[x,y],[r-1,y],[r-1,b-1],[x,b-1]], inverse)
        left, top = np.maximum(0, np.floor(np.min(polygon, axis=0)).astype(int))
        right, bottom = np.ceil(np.max(polygon, axis=0)).astype(int)+1
        crop = image[top:bottom,left:right]
        if not crop.size:
            warnings.append("out_of_bounds")
            continue
        key = f"line_{order:03d}"
        save(folder / f"{key}.png", crop)
        save(folder / f"{key}_processed.png", page[y:b,x:r])
        remaining[y:b,x:r] = 0
        cv.rectangle(overlay, (x,y), (r-1,b-1), (0,170,0), 1)
        cv.putText(overlay, str(order), (x,y+14), cv.FONT_HERSHEY_SIMPLEX,
                   .45, (255,0,255), 1)
        lines.append(dict(line_id=key, region_id=f"region_{order:03d}", order=order,
                          side=side, kind=kind, source_polygon=polygon, processed_box=box,
                          original=f"{key}.png", processed=f"{key}_processed.png"))
    if not lines:
        warnings.append("no_lines")
    if remaining.any():
        warnings.append("unassigned_ink")
    overlay[remaining > 0] = (0,128,255)
    save(folder / "overlay.png", overlay)
    save(folder / "unassigned.png", remaining)
    record = dict(page_id=page_id, source_shape=image.shape, corners=corners, deskew=angle,
                  preview_offsets=offsets, transform=matrix.tolist(), warnings=warnings, lines=lines,
                  unassigned_pixels=cv.countNonZero(remaining), review="pending")
    (folder / "layout.json").write_text(json.dumps(record, indent=2))
    return dict(page_id=page_id, lines=len(lines), warnings=warnings, review="pending")


def run(digest, path, root=PRIVATE):
    start = time.monotonic()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.is_symlink() or root.stat().st_mode & 0o077:
        raise PermissionError("Private output requires mode 0700")
    target = root / f"{VERSION}-{digest}"
    if target.exists():
        return summary(target)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        directory = Path(temp)
        results = []
        for index, image in enumerate(pages(path, digest), 1):
            page_id = f"{digest}-{index:03d}"
            folder = directory / str(index)
            folder.mkdir()
            save(folder / "source.png", image)
            results.append(dict(page_id=page_id, corners=suggest(image), lines=None,
                                warnings=["crop_required"], review="crop_required"))
        manifest = dict(sha256=digest, version=VERSION, pages=results,
                        seconds=round(time.monotonic()-start, 3))
        (directory / "manifest.json").write_text(json.dumps(manifest, indent=2))
        directory.rename(target)
    return manifest


def approved(folder):
    pointer = folder / "current"
    return folder / str(int(pointer.read_text())) if pointer.exists() else None


def summary(target):
    result = json.loads((target / "manifest.json").read_text())
    for index, page in enumerate(result["pages"], 1):
        current = approved(target / str(index))
        if current:
            record = json.loads((current / "layout.json").read_text())
            page.update(corners=record["corners"], lines=len(record["lines"]),
                        warnings=record["warnings"], review="pending")
    return result


def apply_crop(folder, page_id, points):
    image = cv.imread(str(folder / "source.png"))
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        output = Path(tmp) / "result"
        result = process(image, output, page_id, points)
        revision = str(time.time_ns())
        output.rename(folder / revision)
        pointer = Path(tmp) / "current"
        pointer.write_text(revision)
        pointer.replace(folder / "current")
    return result


if __name__ == "__main__":
    import subprocess
    import sys

    os.umask(0o077)
    failed = 0
    for index, digest in enumerate(inventory(), 1):
        try:
            subprocess.run([sys.executable, str(Path(__file__).with_name("worker.py")), digest],
                           check=True, timeout=120, stderr=subprocess.DEVNULL)
            target = PRIVATE / f"{VERSION}-{digest}" / "manifest.json"
            result = summary(target.parent)
            print(index, [p["lines"] if p["lines"] is not None else "crop required" for p in result["pages"]], flush=True)
        except (subprocess.SubprocessError, OSError, ValueError):
            failed += 1
            print(f"Document {index} failed or timed out", file=sys.stderr)
    sys.exit(1 if failed else 0)
