# Benchmark protocol
Start with ten pages. Before inspecting model output, assign whole pages by layout
and ink diversity, provisionally 6 train, 2 validation and 2 sealed test. Group duplicates
before splitting. Build ground truth manually including hard lines. In Phase 2 use a private
manual manifest before the Phase 3 UI. Keep test labels away from tuning and active learning.
Compare frozen pretrained engines on identical line crops and separately end to end.
Record model revision, license, preprocessing, CPU latency, failures and peak memory.
Select on validation CER with mark errors and reviewer effort as safeguards. Report test once
per frozen comparison with page-level counts. Ten pages cannot establish general accuracy.

Expand to 50–100 reviewed pages. Prioritize uncertain, diverse and rare-mark examples
from the training pool plus random controls. Fine-tune an eligible pretrained model for
this writer only after baseline review. Track seeds, hashes, rollback model and regression
tests. Never self-train on predictions. Cloud NVIDIA runs require explicit approval.

Compute micro CER and WER as summed edit distances divided by reference code points
and whitespace tokens respectively. Primary scoring retains marks and punctuation.
Report normalized scores separately. Align bases and count mark edits per reference mark,
including insertions. Report zero denominators as undefined. Measure verse ID accuracy
on labeled spans, pairwise reading order agreement, region and line precision/recall
at one-to-one polygon IoU >= 0.5, reference span F1 and active review minutes per page.
Report unmatched lines and abstentions. Calibrate confidence only on held-out validation.
