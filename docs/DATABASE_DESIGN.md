# Logical MySQL schema
Use internal IDs, foreign keys, UTC timestamps and immutable version records.
- users, roles, user_roles and manuscript_members scope access by manuscript.
- writers -> manuscripts -> manuscript_pages (source digest, page index, handwritten label,
  original object key, dimensions). Unique manuscript and index.
- processing_runs -> page_regions -> text_lines carry source page ID, polygon, order,
  language, section and artifact keys. Preserve earlier runs and annotation revisions.
- model_versions -> ocr_predictions per line and run store raw output and confidence.
  corrections reference line, optional prediction, parent revision, author and faithful text.
  verification_records reference exact correction, reviewer, decision and time.
  New edits require new verification. Use optimistic revision checks.
- surahs -> quranic_verses keyed by edition, surah and ayah. verse_matches link line spans
  to candidate verses, scores, number checks and decisions. publication_revisions reference
  faithful revisions, approved edits, rationale and approver.
- tafsir_sections form an ordered tree. section_lines, translation_links and scholarly_references
  link spans across regions. Store visual preferences separately.
- dataset_versions -> dataset_pages (unique version and page, split) -> dataset_samples
  (line, verification, crop checksums). training_jobs link frozen versions and parent models
  to resulting model_versions. evaluation_results record split, metric, denominator and run.
- Append audit_logs for changes, approvals and exports with actor and revision IDs.
