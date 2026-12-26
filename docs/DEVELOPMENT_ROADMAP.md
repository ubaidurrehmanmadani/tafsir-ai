# Delivery gates
## Phase 0
Inventory existing assets and runtimes, verify upstream constraints, initialize Git,
test privacy controls and document unresolved risks. Stop for approval.

## Phase 1 authorized, manual review pending
1. Resolve isolated Python 3.11 and binary dependencies with a dry run. Lock hashes,
   run pip check, import and CPU smoke tests. Reject incompatible builds. Record MPS
   as untested until a compatible isolated torch probe can run availability and tensor tests.
2. Inventory ten originals by SHA-256. Build offline CLI ingestion for PNG and bounded
   PDF rasterization after renderer review. Test multipage, malformed and oversized inputs.
   Require unchanged original digests, deterministic IDs and no writes under the source.
3. Save color originals, red and blue masks, page corners, perspective and deskew transforms.
   Gate denoise and dewarp on visual review. Fall back to original when uncertain.
   Require synthetic fiducial round trip within two pixels and preserved dot fixtures.
4. Detect headings, paired columns, full-width blocks, marginal notes and RTL lines.
   Emit original-coordinate polygons, ordering, color crops, overlays and failure flags.
   Test paired columns and overlapping marks against labeled synthetic fixtures.
5. Wrap the same pipeline in authenticated loopback FastAPI. Reject path traversal and
   unauthorized requests. Re-run Apache privacy probes. Process all ten locally, compare
   overlays to originals for missing marks, merges, splits and order. Require ten review
   records, no silent omissions, readable JSON and flagged failures before sign-off.
   Record elapsed time and memory. No OCR, training or remote calls in this phase.

## Subsequent acceptance gates
- 2. Resolve rights, manually label lines and benchmark eligible pretrained engines on
  fixed splits. Publish measured errors and abstentions internally before selection.
- 3. Laravel, MySQL and Vue annotation workflow. Prove role isolation, revision history,
  rejection of unverified lines, Unicode export round trips and zero cross-split pages.
- 4. Compare writer adaptation to frozen baseline. Promote only on documented validation
  gains without unacceptable mark regressions. Retain reproducible model history.
- 5. Validate exact, partial, ambiguous and incorrect-number verse fixtures, citations
  and semantic links. Prove canonical matches cannot overwrite manuscript text.
- 6. Test RTL editing, paired translations, typography, undo and revision recovery.
- 7. Check all four publication formats, privacy, restore drills and security regressions.
  Deployment requires separate approval.
