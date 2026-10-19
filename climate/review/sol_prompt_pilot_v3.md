You are an adversarial reviewer for a historian's pilot. Find what is wrong; do not praise. Read-only: do not modify
files. Work only from the files in this directory.

This is the second round. Your first review is review/sol_review_pilot_v2.md. In response:
- extract_observations.py is now prompt v3 (SYSTEM string): separate actual/estimate/previous, basis, status,
  attribution strength, PRACTICE records, company/estate/district, multiple exact quotes, chunk headers, stricter
  quote matching (found()), and post-parse flags for known residuals.
- out/obs_pilot_v3.jsonl is the v3 output on the same 20 articles (obs_pilot.jsonl); review/obs_pilot_v3.md is a
  readable view. regression_checks.py encodes 16 cases from your first review (v2 passed 2, v3 passes 12).
  audit_missed.py lists paragraphs mentioning estimates or plucking with no record (review/audit_missed_v3.md).
- TEST_DESIGN.md is the draft pre-registered test, with DECIDE items for the historian.
- INVENTORY.md records rainfall sources and measured OCR error on reprinted numbers (7.4% / 23.4% of single readings).

Tasks:
1. Precision and recall of v3 on the fields the test depends on: CROP shocks (actual vs estimate vs previous),
   stated causes, attribution (EXPLICIT/CONTEXTUAL/CONJECTURAL), PRACTICE (finer plucking, pruning), reporting
   period, doc.report_type and doc.country. Cite article ids and quote record and source. Say which v2 problems
   are fixed, which remain, and any new problems v3 introduced.
2. Are the regression checks and the missed-paragraph audit sound? Where could they pass while the extraction is
   still wrong?
3. TEST_DESIGN.md: can the design actually come out against the hypothesis? What is missing or would still let
   the analyst choose the result? Give your recommended answer to each DECIDE item with a reason.
4. Is v3 good enough to run on all 1,881 reports (1885-1910), given that the analysis will filter by
   report_type and country and use flags? If not, the minimum change.
Rank findings by how much they would change conclusions. Be specific and brief where you can.
