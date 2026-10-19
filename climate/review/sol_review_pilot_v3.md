**V3 is not ready for an unattended analytical run.** Filtering by `report_type` and `country`, then dropping flagged records, would still leave consequential errors and conceal omissions.

I used only this directory and modified nothing. Record numbers below are one-based in [out/obs_pilot_v3.jsonl](/home/jic823/tropical/climate/out/obs_pilot_v3.jsonl). Article links point to the source OCR.

**1. The proposed weather classification can produce the wrong conclusion even with perfect extraction.**

[TEST_DESIGN.md](/home/jic823/tropical/climate/TEST_DESIGN.md:69) calls rainfall “harmful” from anomaly thresholds, then treats any qualifying anomaly in the exposure window as support. Three distinctions are missing:

- **Anomaly versus agricultural harm.** In `vol008_tropicalagricult8188ceyl#1888-12#049`, WEATHER R6 preserves the drought as favourable. The source says it “affected us only favourably.” The same dry conditions were damaging elsewhere. An anomaly threshold cannot establish its effect.
- **Matching the claimed mechanism.** A dry month somewhere in the year should not support an explanation specifically blaming wet autumn conditions. Eadella’s cocoa explanation concerns wet weather “blacking off the pods,” while its tea explanation concerns a wet–dry sequence.
- **Compatibility versus causal sufficiency.** Abnormal rainfall can coexist with finer plucking. It does not establish how much of a shortfall weather caused, or exclude rhetorical naturalization.

The statement that **“Weather blamed for 1901 crops is supported”** is therefore premature. An island-wide annual summary does not settle each estate, reporting window, weather mechanism or causal contribution. Nor does it make 1901 unusable for studying joint disclosure of weather and management.

The design can contradict a narrow hypothesis of **frequent rainfall-inconsistent explanations**. It cannot presently falsify “naturalization and delay”: delay is unmeasured, causal substitution is unmeasured, and “mainly” and “rarely” have no numerical decision rules.

**2. Crop-event recall in the retained company reports conceals errors in measurement and classification.**

The two population filters retain ten pilot articles. They contain eight definite numerical shortfall events; all eight have CROP records. There is also one unsupported CROP record, Wanarajah: **8/9 event precision and 8/8 event recall for this narrow subset**. These are not field-accuracy estimates or estimates for the full corpus.

The consequential exceptions are below.

| Article | Record versus source | Effect on analysis |
|---|---|---|
| [`vol016_tropicalagricult1618ceyl#1896-10#014`](/home/jic823/tropical/climate/obs_pilot.jsonl:3), Wanarajah | **R4 CROP:** “Coffee crop was very small.” Source: “as anticipated in last year’s report, proved a very small one.” No missed estimate or previous-period decline is stated. | **New false shortfall**, retained by both filters. R3 also invents a combined `145.5` bushels from parchment and cherry coffee; that total is neither printed nor a demonstrated comparable production measure. |
| [`vol005_tropicalagricult18851886colo#1886-06#004`](/home/jic823/tropical/climate/obs_pilot.jsonl:20) | **R5 CROP:** “Imported Indian seed resulted in mixed, poor quality plants.” Its quote describes mixed varieties, not crop below estimate/previous. The actual missed event remains: “the estimate for crop was inflated far beyond anything reasonable”; “the estimate was never obtained.” | **Old omission remains; new unrelated CROP makes its regression pass.** The source’s strongest example of an endogenous estimate is still absent. |
| [`vol021_tropicalagricult2119ceyl#1902-06#088`](/home/jic823/tropical/climate/obs_pilot.jsonl:2), Sunnygama | **R2:** `actual=276,861`, summary acknowledges another 9,615 lb sold locally. Source prints both components. **R3** separately preserves company total 928,149 against 1,080,000. | **Estate undercount remains.** The company shortfall is recoverable, but using estate records or summing OUTPUT records gives a different result. |
| [`vol022_tropicalagricult2219ceyl#1902-07#082`](/home/jic823/tropical/climate/obs_pilot.jsonl:12), Ouvah | **R1–R6 OUTPUT/SOLD**, including summary “Tea produced from own estates.” Source introduces the table as “receipts from the sale of produce.” **R8** preserves 520 versus 602 lb per acre but labels made tea `HARVESTED`. | Marketed quantities remain mixed with production. The table’s tea components also sum to **1,089,066**, versus printed total **1,098,066**; no inconsistency flag is supplied. |
| [`vol019_tropicalagricult1918ceyl#1899-11#082`](/home/jic823/tropical/climate/obs_pilot.jsonl:9), Consolidated | **R1** preserves actual 1,368,986 and estimate 1,392,500, but labels them `SOLD`. Source explicitly says “Crop of tea—estimate … actual result”. | Simply excluding `basis=SOLD` would discard a usable crop comparison. A basis filter is not sufficient repair. |
| [`vol017_tropicalagricult1718ceyl#1897-08#080`](/home/jic823/tropical/climate/obs_pilot.jsonl:4), Eadella | **R1:** `previous=110,967`. Source prints current 94,560 and decrease 16,407, rather than that previous total. | Arithmetic is correct, but a derived value is presented as a number “as printed.” Derived and transcribed quantities need separate provenance. |
| [`vol010_tropicalagricult1018ceyl#1891-06#061`](/home/jic823/tropical/climate/obs_pilot.jsonl:18) | **R2 CROP:** “Coffee blossom chances ruined…” Source: “ruined the chances for any more blossom”. | This supports damage to prospective flowering, not an observed harvest below estimate/previous. **New subtype drift.** |

The empty quantity fields on CROP records mean that shortfall calculations depend on joining them to OUTPUT through `event`. That join must be specified and validated. Wanarajah repeats the same tea production in R6 and R12 under different event identifiers; records cannot safely be counted as independent observations.

**3. Attribution and management controls remain uneven.**

Some specific v2 errors are resolved:

- **Kelani**, [`vol021_tropicalagricult2119ceyl#1902-06#086`](/home/jic823/tropical/climate/obs_pilot.jsonl:5): R2 retains MANAGEMENT **and** WEATHER; R4 records careful plucking. Source explicitly says the shortfall was “partly due to more careful plucking” and also adverse climatic conditions.
- **Sunnygama R4–R5** retain management-only causation: “the reduction being caused by the finer plucking”.
- **Ouvah R7/R10** retain joint causation and finer plucking.
- **Tyspane**, [`vol022_tropicalagricult2219ceyl#1903-05#103`](/home/jic823/tropical/climate/obs_pilot.jsonl:7): R2 is now CONTEXTUAL, matching “in view of the unfavourable weather … this may be considered satisfactory.”
- **Nilgiri**, [`vol022_tropicalagricult2219ceyl#1903-05#043`](/home/jic823/tropical/climate/obs_pilot.jsonl:19): R3 is now CONJECTURAL, matching “It must be that…”, although its summary still states the inference without a hedge.

Remaining failures matter:

- **Simul Barie**, [`vol023_tropicalagricult2319ceyl#1904-04#088`](/home/jic823/tropical/climate/obs_pilot.jsonl:10), R2 is **EXPLICIT/MANAGEMENT**. Source: **“It seems that”** propagation explains the disappointing yield. The v2 overstatement remains. Separating *Englishman* into `source` fixes publisher/speaker conflation, but not causal strength.
- **Panawal**, [`vol018_tropicalagricult1818ceyl#1899-05#127`](/home/jic823/tropical/climate/obs_pilot.jsonl:8), R5 is **WEATHER/GENERAL/BAD**, quoting only exchange and low prices. This is a **new fabricated weather classification**. A primary selector requiring WEATHER in a CROP’s `cause_class` would avoid it; a weather-record join would not.
- Panawal R4 no longer asserts a £250 realized loss in its summary. Nevertheless, **REALIZED/LABOUR** remains unsupported by a specific shortage, desertion or written-off advance. The source recommends a reserve.
- **1888 finer-plucking recall remains incomplete.** R9 captures low tea pruning, but no PRACTICE captures neighbouring estates “which pluck fine for tea making.” Medium plucking and the annual-versus-18–24-month pruning discussion also disappear. Thus the three company finer-plucking positives are recovered, but practice recall outside outcome-linked passages remains unvalidated.
- PRACTICE precision has expanded into unsuitable material: in [`vol014_tropicalagricult1418ceyl#1895-02#110`](/home/jic823/tropical/climate/obs_pilot.jsonl:17), R2 treats Labouchere’s condemnation of recruiting as a realized estate practice. A commentator’s criticism is not implementation.

The 1888 75,000/100,000 shortfall is now recovered without an invented cause. But R3 leaves the current expectation of **150,000** only in prose while storing **130,000** as estimate. The schema still cannot cleanly represent an original estimate and revised expectation.

**4. Reporting periods and geography do not yet support reproducible rainfall joins.**

Nine retained company articles provide a usable stated report year or period; Wanarajah supplies only `past season`, despite its crop table identifying 1895–6. Exact year-end remains unresolved.

Other problems:

- The 1888 district article’s `doc.reporting_period="year ending 31st Oct., 1888"` is invented. Source describes **“ten months which closed on 31st Oct.”**, alongside other observation periods.
- Consolidated’s estate–district table is omitted. Source maps estates across Dimbula, Kotmale, Kalutara, Matale, Hewaheta and Nilambe. Extracted estate names without these associations cannot establish which rainfall represents the aggregate crop.
- Eadella’s April year-end and Consolidated’s June year-end are now retained. Those v2 timing risks are addressed in the data, provided the analysis uses them.
- The prospectus is excluded by its new type; miscellaneous February 1895 notes are NEWS. But July 1895 miscellaneous notices are still called DISTRICT_REPORT. Simul Barie combines two notices under one `country=Ceylon`, without local evidence establishing the rubber estate’s country.

The pilot demonstrates no clear false inclusion among the ten retained company articles. It does **not** validate eligibility recall: neither country nor reporting-period correctness has a regression check, and uncertain country is silently excluded rather than reviewed.

The current input contains **1,881 selected articles: 1,358 company-labelled and 523 district-labelled**, ending in **1909-11**. It contains no 1910 issues. Moreover, filtering extraction output cannot recover eligible reports missed by the title-based input selector.

**5. The checks can pass while their named errors remain.**

I reproduced **12/16 for v3 and 2/16 for v2**. The totals should not be interpreted as twelve corrected cases.

Specific weaknesses in [regression_checks.py](/home/jic823/tropical/climate/regression_checks.py:29):

- The **1886 test actually passes incorrectly**: any CROP record suffices.
- The **1888 estimate test already passed v2** despite the erroneous forecast summary; deleting every OUTPUT also passes it.
- Tyspane passes if **one** CONTEXTUAL record exists, even alongside contradictory EXPLICIT duplicates.
- Kelani’s practice check accepts any PRACTICE, without checking finer plucking, realization or evidence.
- The High Forest test accepts any PRICE shock in that article.
- The miscellaneous-notes test accepts **MEETING**, which the population filter would include.
- The price regex misses Ouvah’s sales when quotes contain only table labels and numbers. Conversely, it flags High Forest’s legitimate qualitative output statement because its accompanying quote also mentions price.
- No test validates country, period, crop identity, event linkage, quantities, cause relationships or quote matching.
- Failures do not produce a nonzero process exit status. A shell/job can report success with failed checks.

The [missed-paragraph audit](/home/jic823/tropical/climate/audit_missed.py:19) is a search aid, not a recall test:

- Any OUTPUT/SHOCK quote suppresses an estimate paragraph, even if its shortfall is missing.
- Any SHOCK suppresses a practice paragraph, even if no PRACTICE exists.
- In the long 1888 paragraph, existing quotes conceal the omitted finer/medium-plucking claims.
- It iterates **results**, so an entirely absent article is never audited.
- Its substring matching bypasses `found()` boundaries.
- Display truncation at 1,200 characters can hide the relevant passage.
- It has no sample of paragraphs negative under both regexes.

Its 11 listed paragraphs include a real missed shortfall, repetition, financial estimates, headings and already captured practices. There is no defined “audit passes” condition.

**6. Flags and rainfall verification are weaker than the proposed safeguards imply.**

None of the **138 supplied records contains `flags`**. Nor does the supplied output contain the `raw` responses now promised by the extractor. This is not an output artifact from the complete current pipeline.

Applying current parser rules to the stored records **in memory** flags only Panawal’s reserve, Nilgiri’s price and High Forest’s mixed price/output evidence. It misses Wanarajah’s false shortfall, Panawal’s false WEATHER, sales/production confusion, missing practices and unsupported metadata. Dropping flags also cannot create omitted records.

Quotation matching is **135/138**, with **18/18 cause quotations found**. Those counts establish textual presence only. `found("5", norm("5.66"))` still returns true; table relationships and derived fields remain unchecked.

For rainfall, **7.4% and 23.4% are disagreement rates against majority OCR readings**, not independently established error rates against printed truth. Two OCR passes may repeat the same error; two reprints may share it; a reconciled annual total cannot detect swapped months. The official narrative is also not independent of the official observations from which it was composed.

For the six **DECIDE** items, I recommend:

| Item | Recommended answer and reason |
|---|---|
| Rupee companies | **Include, stratify by verified registration; retain UNKNOWN.** Never infer registration merely from reporting currency or meeting location. Pooling should not conceal different reporting practices. |
| Coffee era | **Include separately, classify by crop rather than an approximate 1890 cutoff.** Mixed-crop companies cross that boundary. |
| Minimum shortfall | **Retain every explicitly explained shortfall in the rhetorical analysis; use 5% for separate material-shortfall panels.** Keep estimate and previous-period comparisons separate. Otherwise Consolidated’s explicit explanation disappears by threshold choice. |
| CONTEXTUAL attribution | **EXPLICIT primary; CONTEXTUAL and CONJECTURAL separate.** Also specify how units containing conflicting strengths are handled. |
| Station matching | **Same district, within 1,000 ft, a fixed distance cap—provisionally 20 km—and compatible exposure.** Treat that cap as an operational choice, not validated representativeness. Freeze station ranking before reading outcomes; unresolved multi-estate coverage is indeterminate. |
| Harmful rainfall | **Use draft percentages only as anomaly screens.** Require matching direction, timing and claimed mechanism before calling a claim consistent. Fix the reference climatology, monsoon months and completeness requirement. General “adverse climate” remains indeterminate under rainfall alone. |

Additional decisions must be frozen:

- Explicit denominators: `UNSUPPORTED/(SUPPORTED+UNSUPPORTED)`, indeterminate counts, and bounds assigning indeterminates either way.
- `P(weather blame | anomalous)` versus `P(weather blame | non-anomalous)`, with eligibility and shortfall strata specified.
- A numerical threshold for what would count against the hypothesis, and a rule for insufficient coverage.
- Claim-level adjudication before company-period aggregation, including contradictory claims and multi-estate reports.
- A fixed interpretation of vague periods. “Latter part” does not inherently mean four months.
- A distinction between **no explanation stated**, **no shortfall**, and **extraction unresolved**.

The minimum before scaling is **an adjudication gate**, not another broad rewrite: correct these pilot cases; make regressions assert the intended evidence and fields; audit every relevant estimate/practice passage; and independently code the **30–50-report gold sample already proposed in INVENTORY.md**, including filter-excluded and jointly negative material.

Then version the parser separately, regenerate the pilot artifact, and validate the exact filtered, joined analytical table. V3 can supply candidate records for review; **the present filters and flags cannot make them analysis-ready**.