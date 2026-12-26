# Page processing

Run locally from services/page-processing. The existing .venv uses managed CPython 3.11.18.
For a fresh checkout create .bootstrap with Python 3.12, install uv==0.14.0 there
and run sh setup.sh. The lock is specific to the audited Intel Mac.

    .venv/bin/python -m unittest -v
    .venv/bin/python pipeline.py
    .venv/bin/python review.py

Place trusted PNG or PDF documents in datasets/raw. Existing top-level datasets
files are supported. Each digest maps to one private directory under
~/Library/Application Support/TafsirAI. Open review.html locally. Do not share
the review file or serve its directory. Check every original against its overlay,
especially clipped marks, duplicate lines and column order. Candidate previews
use vertical profile offsets and bilateral smoothing only for manual comparison.
The normal extraction path never uses those previews. Bump VERSION when changing
extraction logic. Cached results are immutable by convention.

Each manifest references page numbers by one-based directory index. layout.json
uses source pixel polygons and half-open processed boxes. Source crops enclose
the projected polygon. Green rectangles show proposals and orange pixels are
unassigned threshold detections. Each line has a provisional region ID. Side and
heading estimates are heuristics. Page ordering follows input filenames.

For local integration set TAFSIR_TOKEN to a random secret of at least 32 characters
in the process environment. Run .venv/bin/python api.py and POST to
http://127.0.0.1:8173/documents/{sha256}/process with Authorization Bearer authentication.
Only existing local documents are supported. One worker at a time, 120 seconds per
document, 64 MiB input, 20 PDF pages, 144 dpi, 12 MP per page, 8000 pixels per axis.
No OS memory sandbox. Do not ingest untrusted PDFs. No OCR or training.

## Four-corner review (v2)
Run pipeline.py to stage new documents. Start ./start.sh at repository root and
enter the Terminal's private crop code at http://127.0.0.1:8173/. Keep the code local.
Adjust top-left, top-right, bottom-right and bottom-left handles. Preview, then
confirm to process each page. A new server session generates a new code.
The document processing endpoint stages inputs and returns current status. Only
crop confirmation creates line proposals. Re-run review.py to refresh the offline
report after changes. Each confirmation preserves the prior revision.
