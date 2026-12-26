# Release and compatibility evidence, 2026-12-26
- [PHP release API](https://www.php.net/releases/index.php?json&version=8) returned
  8.6.1. [Laravel latest](https://github.com/laravel/framework/releases/tag/v13.49.0)
  and [Packagist](https://repo.packagist.org/p2/laravel/framework.json) agree on
  13.49.0, PHP ^8.3. [Official support table](https://github.com/laravel/docs/blob/13.x/releases.md)
  lists 8.3 through 8.6. Target isolated PHP 8.6.1 and Laravel 13.49.0, refreshing
  patches before setup. Local 8.5.12 is within range. No runtime changed.
- Prefer private [CPython 3.11.18](https://www.python.org/ftp/python/3.11.18/)
  with a dedicated venv. Check interpreter provenance and build availability first.
  [OpenCV headless 5.1.0.95](https://pypi.org/project/opencv-python-headless/5.1.0.95/#files)
  provides macosx_15_0_x86_64 abi3 and requires NumPy >=2 on Python 3.11.
  [NumPy 2.4.6](https://pypi.org/project/numpy/2.4.6/#files) provides cp311 Intel
  wheels. [FastAPI 0.168.5](https://pypi.org/pypi/fastapi/0.168.5/json) and
  [Uvicorn 0.58.0](https://pypi.org/pypi/uvicorn/0.58.0/json) require Python >=3.11.
  These are metadata candidates. Transitive wheels, PDF renderer and runtime tests pending.
- PyPI release listings for [torch](https://pypi.org/pypi/torch/json) and
  [torchvision](https://pypi.org/pypi/torchvision/json) showed latest matching
  CPython 3.11 Intel Mac wheels 2.2.2 and 0.17.2. Both also offer cp312 Intel.
  torchvision 0.17.2 pins torch 2.2.2. Consider only for isolated offline experiments
  with NumPy 1.26.4 after security review. Reject untrusted pickle checkpoints.
  [Kraken 7.3](https://pypi.org/pypi/kraken/7.3/json) requires torch >=2.9.0 and
  <=2.14. Do not force this combination locally.

## Phase 2 research queue
Availability, provenance and rights remain unverified for NUST and CLE Urdu collections,
OUHD-L, UHaT, KHATT, Kraken weights, Arabic TrOCR and local multilingual vision weights.
Record authoritative URL, license, writer overlap, handwriting versus print, line labels,
mark fidelity, permitted training and redistribution before acquisition. Evaluate Kraken
for segmentation and HTR on compatible hardware, eScriptorium for annotation interchange,
TrOCR for cropped lines and offline vision models for mixed layouts. Check omissions,
invented text and mark loss. No model selected. Before Quran ingestion verify Tanzil
edition, checksum, attribution, verbatim use and redistribution terms.
