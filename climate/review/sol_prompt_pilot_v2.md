You are an adversarial reviewer for a historian's pilot. Your job is to find what is wrong, not to praise.
Read-only: do not modify files. Work only from the files in this directory.

## Context
The Tropical Agriculturist (Colombo, 1881-1945) is a plantation journal. We are testing whether sterling tea
companies, in annual reports printed in the journal, blamed weather for crop shortfalls when the weather was not
in fact bad (e.g. while deliberately cutting output by "finer plucking", peak 1901-02, a response to
over-production). The plan: extract claims from 1,940 company and district reports with an LLM (Qwen3.8-27B-FP8),
then compare stated weather causes with independent rainfall (official monthly station returns printed in the
journal 1898-1904; long station records for Nuwara Eliya, Badulla, Kandy from 1869-70).
There is no RA time, so there will be no human gold standard. Proposed validation instead: verbatim-quote matching
(built in), internal consistency (OUTPUT figures vs SHOCK claims), agreement with an independent regex baseline
(company_explanations.py) with disagreements read, model review, and the external rainfall data.

## Files
- extract_observations.py — the extraction prompt (SYSTEM string) and the quote-matching code.
- obs_pilot.jsonl — the 20 source articles (field `text` is the OCR text; `pages[0].viewer_url` the scan).
- out/obs_pilot_v2.jsonl — the model's records for those 20 articles; review/obs_pilot_v2.md is a readable view.
- company_explanations.py — the regex baseline. INVENTORY.md — the series inventory and test design.

## Tasks
1. Precision: check every record in out/obs_pilot_v2.jsonl against its article text. List each record that is
   wrong (claim not in the text, wrong kind, wrong shock_type, cause_class not supported by the text, cause
   invented, quantity misread, period or speaker wrong). Quote the record and the source passage.
2. Recall: for each of the 20 articles, list claims of the four kinds the model missed (quote them). Pay special
   attention to crop shortfalls and their stated causes, since those drive the test.
3. Prompt: identify ambiguities or definitions in the SYSTEM prompt that will cause systematic errors at scale
   (1,940 reports, 1885-1909), with the specific change you would make.
4. Quote matching: can norm() produce false matches or false misses that matter? Give concrete cases.
5. Test design: how could the weather-excuse-vs-rainfall test mislead? Consider at least: estimates as a baseline
   (companies set their own estimates), changes in acreage in bearing, finer plucking and pruning cycles, lags
   between rain and yield, district mismatch between estates and rain stations, which companies' reports the
   journal chose to print, OCR errors in rain tables, and multiple testing. Say what would make the test
   genuinely able to come out against the hypothesis.
6. Validation without gold: what is weak in the proposed validation, and what cheap check would catch the most
   important error you found?

Be specific; cite article ids. Rank findings by how much they would change conclusions. End with the three
changes you would make before the full run.
