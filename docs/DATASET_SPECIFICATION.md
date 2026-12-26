# Line sample contract
One UTF-8 JSON record per line. Required fields are original_page_id, writer_id,
manuscript_id, page_number, region_id, line_id, polygon, original_line_image,
processed_line_image (nullable), language (ar, ur, mixed), section_type,
raw_prediction (nullable), faithful_ground_truth, verification_status, reviewer_id,
verified_at, dataset_version and split (train, validation, test). Use source pixel
coordinates from top left, ordered vertices and a saved inverse transform or warp map.
Record reading order, image checksums, run ID and revision ID. Keep unknown marks flagged.

Draft -> corrected -> verified or rejected. A reviewer must compare against original pixels.
Unresolved, rejected, superseded or unreviewed lines cannot enter training. Freeze approved
revisions with checksums. All derivatives inherit the page split, including duplicates.
Export lossless page_001_line_001.png and page_001_line_001.gt.txt in manuscript namespaces.
Preserve exact Unicode without trimming marks. Include a JSON manifest. Validate PAGE XML
and ALTO XML against pinned schemas and retain unmapped metadata in JSON.

Count code points, base plus mark sequences, rare forms, Urdu and Arabic inventories
and shared characters. Derive contextual forms from Unicode Joining_Type on both sides,
skipping transparent marks and honoring ZWJ and ZWNJ. Report candidate ligature sequences
separately from visually confirmed glyphs. Align predictions to verified text for confusions.
