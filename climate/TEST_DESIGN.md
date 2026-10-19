# Test design: weather causes in plantation company reports vs the recorded weather

> Status 19 Oct: the second adversarial review (review/sol_review_pilot_v3.md) found the classification rule
> below too weak: an anomaly is not harm, the claimed mechanism and timing must match, and the decision rules
> need numbers. Its additions are listed at the end of that review and are not yet merged here.

Draft for Jim to edit, 19 October 2026. Fixed **before** the full extraction and before any matching to
rainfall, so the result cannot be shaped after seeing it. Items marked **DECIDE** are research choices that
need a historian's judgment; the drafted default is in brackets.

## Question

When Ceylon plantation companies told shareholders that weather caused a poor crop, did the recorded weather in
their districts and reporting periods support that? Framework idea 4 (naturalization and delay), tested
so it can come out either way.

What the test can and cannot show (from the adversarial review): a mismatch shows an explanation that the
recorded weather does not support **on the chosen measures**. It does not show deception, which would need other
evidence (correspondence, the same company's private records, contemporary criticism). Rainfall is not all of
weather: wind, temperature and the timing of rain within a month also matter.

Already known: 1901 was officially dry island-wide (Surveyor-General, Administration Reports 1901, §5:
Badulla 25 in. and Hakgala 8 in. below average). That makes weather blame for 1901 *plausible*; it does not
settle any particular estate, reporting window, weather mechanism or how much of a shortfall weather caused
(corrected 19 Oct after the second adversarial review). Finer plucking peaked in 1901-02, so 1901 is a year for
studying joint disclosure of weather and management, not a year in which the weather question is closed.

## Population

- Annual reports and shareholders' meetings of plantation companies whose estates are in Ceylon, as printed
  in the journal, for reporting periods ending 1885-1909. Identified from the extraction's article-level fields
  (`report_type` in ANNUAL_REPORT/MEETING, `country` Ceylon), not from titles.
- **Unit: one company × reporting period.** A report and the meeting that discussed it are one unit; if they
  disagree, both statements are kept and the unit is flagged.
- **DECIDE:** include rupee (Colombo-registered) companies as well as sterling (London) companies?
  [yes, with registration recorded, so the two can be compared]
- **DECIDE:** coffee-era reports (before c. 1890) in or out? [in, but analysed separately: the leaf-disease
  years make "weather" carry a different meaning]
- Excluded: prospectuses, news items, district reports (used as context and as a second witness, not as units),
  estates outside Ceylon.

## What is measured in each report

From the v3 records: shortfall (CROP shock) against the estimate, against the previous period, or per acre in
bearing, kept apart because companies set their own estimates (1886-06: an estimate "inflated far beyond
anything reasonable"); stated causes with `attribution` EXPLICIT / CONTEXTUAL / CONJECTURAL; stated practices
(finer plucking, pruning, resting); the reporting period and its end month; estates named.

- **DECIDE:** the minimum shortfall that counts [5% below the estimate or the previous period; the 1899
  Consolidated report's 1.7% is below it]
- **DECIDE:** does CONTEXTUAL attribution ("in view of the unfavourable weather this may be considered
  satisfactory") count as blaming weather? [primary analysis EXPLICIT only; CONTEXTUAL reported separately]

## Recorded weather

Sources, in order of preference, each value accepted only if checked (OCR error on single numeric readings is
7.4-23.4%, see INVENTORY.md):

1. Surveyor-General's annual meteorology reports (Administration Reports 1885-95 with gaps, 1900, 1901, 1905)
   and Blue Books 1900-06 (Internet Archive): station monthly rainfall and the printed narrative of departures
   from average. The narrative is used as an independent qualitative check on the tables.
2. The official monthly station returns printed in the journal (Jan 1899 – Jan 1901).
3. Estates' own rain gauges reported in district reports (a second witness; same institution as the companies,
   so never the sole basis for "normal").

Rule for numbers: a station-month value is used only if two independent readings agree (two printings, two
OCR passes, or the printed total reconciles); otherwise the cell is re-read from the page image or marked
missing.

Matching a company to stations: estates → planting district (historyofceylontea estate index + post town, the
journal's district reports) → the nearest station in the same district and elevation band.

- **DECIDE:** elevation bands and how far a station can be from an estate [same planting district and within
  1,000 ft of the estates' elevation; otherwise INDETERMINATE]
- **DECIDE:** what counts as harmful rainfall [a month in the reporting period below 50% of the station's
  long-run mean for that month during a monsoon month, or two consecutive months below 70%; or a month above
  200% (flood/wet); or the Surveyor-General's narrative naming the district as abnormally dry or wet]
- Exposure window: the reporting period as printed, narrowed when the report names a part of it ("the latter
  part of the year" = the last four months). Crop effects lag rain, so the window is extended one month before
  the period.

## Classification of each unit (decided by script, then read)

| class | weather blamed (EXPLICIT) | recorded weather in window and district |
|---|---|---|
| SUPPORTED | yes | harmful by the rule above |
| UNSUPPORTED | yes | normal on every measure, with checked values from at least one station in band |
| INDETERMINATE | yes | no station in band, period unknown, values unchecked, or the blamed weather is not rainfall (wind, temperature) |
| comparison A | no (management, pests, labour, none) | harmful |
| comparison B | no | normal |

Comparison A and B are what make the test able to fail: if weather is blamed mostly when the record shows
harmful weather, and rarely in normal years, the naturalization reading does not hold for this population.
Reports that disclose finer plucking, with or without weather, are counted separately.

## One primary analysis

Primary: the share of UNSUPPORTED among weather-blaming units, with the counts of SUPPORTED and INDETERMINATE,
and the same shares for comparisons A and B. Everything else (other thresholds, CONTEXTUAL attribution,
station choices, sub-periods) is labelled exploratory and reported in full, including results that go the other
way. Companies appear in many years and share stations, so units are not independent; no significance test is
claimed without accounting for that.

## What would count against the hypothesis

- Weather blamed mainly in years and districts the official record shows as harmful.
- Weather rarely blamed when the record is normal.
- Finer plucking and other management causes disclosed openly, with no added weather blame (Sunnygama
  1902-06 is one such report; Kelani Valley and Ouvah 1902 disclose both).

## Before the full run

1. Jim edits the DECIDE items.
2. Extraction prompt v3 passes the regression checks and the negative audit on the 20-report pilot.
3. Second adversarial review (Sol) of v3 output and of this design.
