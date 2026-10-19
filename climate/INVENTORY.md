# Tropical Agriculturist as a climate-history source — series inventory

18 October 2026. Working note for the "Climate, History and AI" framework (draft 3). Counts are from
`../articles/articles.jsonl` (canonical articles only) with the scripts in this folder; each script takes
that file as its one argument. Regex counts measure vocabulary, not events: they are pointers into the
text, and their recall has not been measured.

## Three recurring series

| series | articles | words | years | what it records |
|---|---|---|---|---|
| Company reports (directors' reports, general meetings) | 1,404 | 855k | 1885–1905 (peak 1895–1904: 1,026) | crop vs estimate, causes given to shareholders, dividends, acreage, labour, fuel, manure |
| District / planting reports ("Planting Notes", "Ceylon Upcountry Planting Report", Uva, Badulla, Coorg, Nilgiris, Wynaad…) | 550 | 383k | 1880–1909 | weather, crops, pests, labour, prices, by district, often under a signature or pseudonym |
| Official monthly rain returns (P.W.D. / S.G.O. "Meteorological Observations") | 174 | 217k | 1898–1904 (123); scattered 1882–1939 | station, elevation in feet, observer's name (often an estate: "Hope Estate, Hewaheta, Mr. Bagot (5,000) 16.81"), inches |

Plus Colombo-only series (School of Agriculture 1895–1903, 72; Colombo return 1899–1904, 46) and the
Department's "Meteorological (Report)" 1917–41 (~150).

Series titles by period: `series_titles.py`. Sizes and rain returns by year: `series_sizes.py`.

**Gaps that matter here:** vols 24–25 (Jul 1904–Dec 1905), 29 (Jul–Dec 1907), 36 (Jan–Jun 1911), 46–47
(1916) are not in the corpus. The company-report collapse after 1904 is partly this gap and partly
editorial change; the two cannot yet be separated.

**OCR caveat for the rain returns:** the printed returns are two-column tables and Chandra's cells are
mis-paired in places (1899-04: Negombo's "(8) Nil" lands on the next row). Values must be read against
the page image (`pages[].image_url`) or the pages re-OCR'd before any number is used.

## First test: weather as the explanation to shareholders (framework idea 4)

`company_explanations.py`: sentences in company reports that mention a crop *and* a shortfall, and
whether they give a cause (due to / owing to / in consequence of…).

- 198 of 1,404 reports have such a sentence; 67 give a cause; **58 of the 67 cite weather**. Others:
  market/exchange 12, management (pruning, plucking) 12, disease/pest 4, labour 0.
- Per year (reports / shortfall / weather-caused / finer plucking in the same sentence):
  1899 111/27/6/0 · 1901 99/12/5/1 · **1902 107/26/9/5** · 1903 105/24/5/0 · 1904 75/19/10/0.
- "Finer plucking" peaks 1901 (40 uses) and 1902 (33), and the journal says what it was for: "In dread of
  overproduction I notice everywhere … finer plucking" (1893-07); "efforts are certainly being made to
  bring about a reduction in output, either by finer plucking or by resting …" (1901-07, "Ceylon Tea
  Companies' Results"). Reports such as Yatadeira 1902-04 give "a finer system of plucking and
  unfavourable weather" together.

The question this sets up, and which could come out either way: **when companies told London that the
weather cut the crop, was the weather actually bad?** The 1898–1904 official returns printed in the
same journal give station rainfall in the estate districts for the same months, and long external
records exist for Nuwara Eliya and Badulla (from 1869) and Kandy (from 1870) (per published trend
studies; the data come from the Department of Meteorology — access not yet checked). Where rainfall was
normal and weather was blamed, that is naturalization; where it was anomalous, it is not.

These counts are too small and the regex too narrow to be a finding. They show the test is possible.

## Proposed observation records (not built; awaiting Jim's decision on extraction)

One record per claim, always carrying the article id, the `segments` span and the page image:

| type | content | provenance fields |
|---|---|---|
| WEATHER | rain amount or event (drought, flood, monsoon onset/failure, wind, hail) | observer, place (estate/district → coordinates), observation period vs publication date |
| SHOCK | crop shortfall, pest/disease, epidemic, food price | same |
| EXTRACTION | acres opened/cleared/abandoned, fuel, manure, labour force, rice imported | same + company |
| EXPLANATION | the cause given for a shock, and who gave it to whom (directors → shareholders, correspondent → readers) | speaker, audience, institution |

Pilot: the company and district reports (1.24M words) fit one H100 for about an hour at the NER run's
measured ~460 words/s. A gold set of 30–50 reports read by a person comes before any wider run.

## Other threads (counts per million words by decade, `terms_extraction.py`, `kwic_threads.py`)

- Fuel: firewood/fuel 149 (1880s) → 45 (1930s); coal 84 → 6; 1886-02 "Tea Rolling": ~3.5 lb firewood per
  lb of made tea.
- Nitrogen: artificial manure 71 → 372 (1930s); sulphate of ammonia 12 → 90, "from the ammoniacal
  products of gas works" (1887-10); nitrate of soda from "the rainless regions of Chili and Peru" (1900-03).
- Famine and labour: 1888-04 "moist equatorial lands … not liable to drought and famine, but which need
  Indian labour"; 1897-12 company loss on rice sold to workers "owing to the famine in India".
- Erosion: ~0 before 1905, 707 in 1935–39; "denudation" peaks in the 1880s.
- Reprints "(From the …)": 300–600 per decade 1880s–1910s, 17 in the 1920s — the journal changes character
  around 1920 (ownership change not yet verified).
- 1940–43 rice: Burma paddy, Government rice mills, self-sufficiency (33 passages with rice + shortage/
  rationing terms).

## Rainfall sources found (18 Oct 2026) and how far the OCR'd numbers can be trusted

**Independent official record, 1901:** Ceylon Administration Reports for 1901 (Internet Archive
`india.history.resource.74451`), "Report on the Meteorology of Ceylon for 1901" by P. D. Warren, Acting
Surveyor-General, §5: "The rainfall has been considerably less than the average during the year over the whole
Island. This is due principally to defective rainfall during the south-west monsoon. May, June, August,
September, and December have been abnormally dry … Colombo being 10 inches, Mannar 9 inches, Hakgala 8 inches,
and Badulla as much as 25 inches short of their averages." So the 1901 weather excuses (printed 1902) match the
official record; that year cannot show weather being blamed in place of finer plucking. The test has to rest
on years and districts where the official record says the weather was normal.
On IA: Administration Reports 1869-95 (gaps), 1900, 1901, 1905, 1912-19; Ceylon Blue Books 1900-1906
(`india.history.resource.73661`, `73659`, `73593`, `73596`, `74455`, `73595`). IA's own OCR (`*_djvu.txt`)
garbles the station tables; prose summaries are readable.

**In the journal:** island-wide P.W.D./S.G.O. station returns Jan 1899 – Jan 1901 only (then stop); the
Colombo return (Surveyor-General) monthly 1899-1904, each issue reprinting the previous 5-10 years.

**Numbers vs text (`colombo_rain_check.py`):** because each Colombo value is reprinted in many issues, the
OCR can be checked against itself. Share of single readings that differ from the majority reading:
- tables printed 1901-04 (7 columns): **7.4%** (191 of 2,570 readings; mostly one digit: 3↔8, 0↔6/9, 5↔3,
  plus one column-shifted table, 1903-06);
- tables printed 1899-1900 (11 columns): **23.4%** (285 of 1,220), and one table (1899-05) where the OCR
  repeated a single invented row of numbers down all twelve months.
Printed column totals match the sum of the months in 111 of 213 checks (1901-04) and 37 of 105 (1899-1900).
Compare the entity review: no invented names in 3,086 mentions. Numbers are much less reliable than words,
so a figure read once from a table cannot be used as it stands. It needs a second printing, a second OCR, or a
printed total to check against.
