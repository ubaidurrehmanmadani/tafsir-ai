# Verification log, 2026-12-26
- Inspected directory, aggregate file counts, tool paths, extensions, ini resolution,
  system profile and release metadata. Ten PNGs, approximately 31 MiB. No OCR evaluation.
- Apache was initially offline. After owner startup, apachectl -t returned Syntax OK
  with two unrelated document-root warnings. HEAD requests for /tafsir-ai/,
  .git/config and one existing datasets PNG relative to the project returned 403
  for both localhost and 127.0.0.1 over HTTP and HTTPS (12/12). TLS trust was
  skipped locally. This does not test other host aliases or alternative servers.
- git check-ignore matched all ten PNGs and representative environment, model,
  private storage, training text and virtual environment paths. Inspect git status
  --short -uall before every commit. Never force-add private assets.
- Repeat these checks after web configuration changes. For later phases add synthetic
  mark, coordinate, RTL order, leakage, revision and access tests from the roadmap.

## Repository layout revision
All 15 root README links resolve. Git ignores all ten PNGs and both planned service .venv/ paths.

## Phase 1 CPU run, 2026-12-26
- uv pip check passed for 21 packages. Six unittest cases passed including multipage PDF,
  malformed input, limits, symlink rejection, auth, path rejection, synthetic RTL columns,
  skew, dots and perspective round trip. TestClient warns about future httpx deprecation.
- Initial real-page run revealed flat OpenCV 5 Hough output. Reshaped to four coordinates
  and added a skew regression. First successful batch took 12.09 seconds wall time,
  379793408 bytes peak RSS before moving CLI execution into bounded subprocesses.
  Repeated worker CLI run reused the cache. Private output about 166 MiB.
- Ten 1080x1440 originals had unchanged aggregate hashes and pixel-identical source
  PNG exports. Verified 286 original and processed crop pairs and ten JSON layouts.
  Line proposals by input order were 27,29,28,31,26,29,29,30,26,31.
  Full-frame boundary fallback on all ten. Unassigned threshold pixels on documents
  4,9,10 were 1,759,101 respectively. Counts do not establish recall or accuracy.
- Live loopback POST rejected missing credentials and returned 200 with a valid token
  on cached input. Server stopped. All 16 Apache HEAD checks returned 403 including
  service source, a PNG, root and Git configuration on both hostnames and protocols.
- Manual mark, merge, split, boundary and reading order checks outstanding. No OCR metrics.

Launcher passed sh -n. Seven unittest cases passed including GET / returning HTML 200 and processing auth checks.

Eight unittest cases passed. The new synthetic test verifies crop authentication,
invalid corner rejection, exclusion of the red surround, no overlay on preview,
and persistence on confirmation. JS syntax passed node --check. Browser gestures
were not manually tested. Original aggregate SHA-256 remained unchanged.

Auto crop generated valid rectified images on all ten local inputs. Edge accuracy
remains unverified. Added auto endpoint and preview assertions to the crop gate test.
