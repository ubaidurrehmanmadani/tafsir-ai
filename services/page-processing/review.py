"""Generate a private offline contact sheet without remote assets."""
import json
import os
from pathlib import Path

from ingest import PRIVATE, inventory
from pipeline import VERSION, approved

if __name__ == "__main__":
    os.umask(0o077)
    blocks = []
    for i, (digest, source) in enumerate(inventory().items(), 1):
        directory = PRIVATE / f"{VERSION}-{digest}"
        manifest = json.loads((directory / "manifest.json").read_text())
        for n, page in enumerate(manifest["pages"], 1):
            folder = approved(directory / str(n))
            if folder is None:
                blocks.append(f"<section>Document {i} · page {n} · Crop required at http://127.0.0.1:8173/</section>")
                continue
            layout = json.loads((folder / "layout.json").read_text())
            original = source.as_uri() if source.suffix.lower() == ".png" else (folder / "source.png").as_uri()
            overlay = (folder / "overlay.png").as_uri()
            proposed = layout["lines"]
            pairs = sum(line["side"] == "right" for line in proposed)
            heights = [line["processed_box"][3]-line["processed_box"][1] for line in proposed]
            suspect = [str(line["order"]) for line, height in zip(proposed, heights)
                       if height > 1.4*sorted(heights)[len(heights)//2]
                       or height < .6*sorted(heights)[len(heights)//2]]
            blocks.append(f"""<section><h2>Document {i} · page {n} · {len(proposed)} proposals</h2>
            <p>Check {pairs} proposed column pairs. Unusual line heights (possible splits or merges):
            {", ".join(suspect) or "none detected"}.</p>
            <p>Pending review · {layout['unassigned_pixels']} unassigned mask pixels ·
            {', '.join(page['warnings'])}</p>
            <a href="{(folder / "preview_only.png").as_uri()}">Experimental dewarp and denoise preview</a><div><a href="{original}"><img loading="lazy" src="{original}" alt="Original"></a>
            <a href="{overlay}"><img loading="lazy" src="{overlay}" alt="Line overlay"></a></div></section>""")
    html = """<!doctype html><meta charset="utf-8"><title>Tafsir AI | Layout review</title>
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src file:; style-src 'unsafe-inline'">
    <style>body{font:16px system-ui;background:#f5f2eb;margin:3%;color:#153f38}
    div{display:grid;grid-template-columns:1fr 1fr;gap:1rem}img{width:100%}
    section{margin:3rem 0}h2{font-weight:500}</style>
    <h1>Tafsir AI · Layout review</h1><p>Original at left. Green boxes show proposed lines.
    Orange highlights unassigned ink. Click either image for full size.
    Check boundary loss, dots, splits, merges and reading order.</p>"""
    (PRIVATE / "review.html").write_text(html + "".join(blocks))
