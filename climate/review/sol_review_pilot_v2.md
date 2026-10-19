The pilot is not ready to support a finding of weather excuses. The largest problem is the proposed inference: **normal rainfall does not establish that harmful weather was absent**. Extraction errors would compound that problem.

I read all 20 articles and all 90 records. Nothing was modified; I did not open the linked scans. Consequently, contradictions within the OCR remain unresolved.

My findings, ranked by their likely effect on conclusions:

1. **The test’s proposed decision rule overclaims.** INVENTORY.md equates normal rainfall plus weather blame with “naturalization.” Monthly rainfall cannot adjudicate all weather claims, much less establish deliberate misrepresentation.
2. **The analytical population is not controlled.** The actual 1,940-item input spans 1881–1943, including 59 articles outside 1885–1909. The pilot includes Florida oranges, Indian estates, miscellaneous news and a proposed private company. “Company” does not establish “sterling tea company.”
3. **Recall failures can change the denominator of explanations.** Two definite estimate shortfalls are missing entirely as SHOCKs, including an explicit account of an inflated estimate. Both occur in district material, so they do not establish the error rate in sterling-company reports.
4. **Quoted evidence is being converted into unsupported measurements and causal relationships.** Examples include part of an estate’s marketed crop presented as its entire production, producing costs classified as falling prices, and a reserve against possible losses presented as a realized loss.
5. **The proposed validation has shared blind spots.** Applying the baseline’s exact sentence and regex rules to the pilot flags only two articles. It misses both definite omitted estimate shortfalls. All 19 supplied cause quotations pass matching, including records whose causal interpretation is defective.

There are 10 extracted CROP records, seven tagged WEATHER. One concerns Florida; two concern different crops in the same 1897 Eadella report. That leaves only **four Ceylon report-years within the 1898–1904 rainfall window**. Treating seven weather records as seven independent, eligible company observations would already misstate this pilot.

Record numbers below are one-based within each article’s `records` array.

**Article-by-article precision and recall**

Where an extracted quotation is accurate, I quote it once as both the record’s evidence and the source passage. I distinguish lost content from a missing second classification: weather mentioned inside a SHOCK record has not disappeared merely because there is no separate WEATHER record.

**1. [vol005_tropicalagricult18851886colo#1886-06#004](/home/jic823/tropical/climate/obs_pilot.jsonl:20) — Upcountry, June 1886**

Precision: no records were returned.

Recall:

- **SHOCK/CROP, definite:** “It was the manager who stopped the current of his gratitude, for the estimate was never obtained.”
- The essential context is also omitted: “the estimate for crop was inflated far beyond anything reasonable. It was all but hopeless to expect to get it”. This describes a defective baseline. It does **not** establish that management reduced the biological crop.
- **SHOCK/PRICE:** seed prices were retreating: “the advance of price which obtained when it was scarce, is not now being sustained.”
- **EXTRACTION:** “the extensive nurseries which have been put in everywhere since December last”.
- If qualitative OUTPUT claims are intended, also: “The crop of seed is good on the whole”.

The conditional statements about delayed rains are forecasts, not missed experienced WEATHER.

**2. [vol006_tropicalagricult18861887colo#1886-09#004](/home/jic823/tropical/climate/obs_pilot.jsonl:15) — Upcountry, September 1886**

Precision: neither returned record has a substantive error.

Recall:

- **EXTRACTION/fuel use:** “The old coffee stumps are meanwhile standing us in good stead”, in the paragraph explicitly discussing fuel supplies.
- **EXTRACTION/recruitment:** the kangani “sought for work, and obtained it, on the terms as stated in the Tamil letter”.
- A possible **LABOUR** setback is the fraudulent increase in advances: “got from him a Tamil ‘tundu,’ with the advances increased by R100”; “Somebody was let in, for the money was all paid”. This establishes an inflated payment, although it does not establish a subsequently written-off advance.

The proposed central factory and alternative fuels are proposals, not completed resource use.

**3. [vol008_tropicalagricult8188ceyl#1888-12#049](/home/jic823/tropical/climate/obs_pilot.jsonl:13) — Hill-country, December 1888**

Precision:

- **R2, OUTPUT summary confuses forecast and estimate.** Record: “estimated 150,000 lb this year.” Source: “the present year promises to give … 150,000 lb. of made tea against an estimate of 130,000 lb.” The estimate was 130,000; 150,000 was the current expectation.
- **R4, SHOCK/DAMAGE asserts realized damage from a threat.** Its evidence says saline moisture “threatened to destroy” the plants. It does not say destruction occurred. Retain the historical WEATHER claim; do not manufacture realized damage.
- **R6, WEATHER is quantitatively unsafe, although faithful to the OCR after normalization.** Record quantity: “7/8 inches”. The prose contains `$\frac{7}{8}$`, but the table gives October “7.25”, its five-year October average “10.14”, and the prose says nearly three inches below average. The guard verifies a transcription, not a credible rainfall measurement.
- **R7 fails exact quotation.** Record: “each of the three months”. Source: “each of th” followed by a paragraph break and “three months”. The substantive weather summary is supported; the quotation silently repairs OCR.

Recall:

- **SHOCK/CROP, definite:** “75,000 lb. of tea only being made against an estimate of 100,000 lb.” No cause is explicitly assigned to that shortfall. Do not attach nearby weather retrospectively.
- **OUTPUT:** “In one day, October 23rd, the leaf taken in was 3,525 lb. the equivalent of 901 lb. of made tea”.
- **OUTPUT:** “our 500 lb. per acre, the result of medium (not coarse) plucking”.
- **SHOCK/PRICE:** bark formerly fetched “7s 7d per lb.”; now “7d per lb. is probably the price likely to be realized”. The present price is qualified as probable.
- **DAMAGE:** the drought had effects “so disastrous to human health and vegetable growth in parts of the lowcountry”. The vegetation harm is explicit. HEALTH is uncertain under the prompt’s narrower requirement that affected people be labourers.
- **PEST_DISEASE:** cryptomerias suffer “attacks by hares or rats”; a Peradeniya toon has suffered “attacks by little boring beetles”.
- **EXTRACTION:** seedlings were being planted out; a “closely-planted” toon grove occupied “a 10-acre block”; later, “the jungle undergrowth has been cleared away”. These are separate activities from R8’s roadside forest clearance.
- **WEATHER/table measurements:** the daily October observations are absent. The printed date/value pairs are “3rd .04”, “8th .03”, “10th .04”, “14th .10”, “15th 1.09”, “16th .07”, “17th .07”, “18th 1.04”, “19th .37”, “22nd .12”, “23rd .15”, “24th .10”, “25th .44”, “26th 1.33”, “27th .03”, “28th .70”, “29th 1.21”, “30th .12”, “31st .20”.
- The monthly table also supplies January `.18`, February `.12`, March `3.13`, April `6.07`, May `9.58`, June `31.88`, July `5.75`, August `7.11`, September `7.35`, October `7.25`, total `78.42`. The existing prose records do not preserve these exact measurements.
- Missing rainfall baselines/counts include “Avr. for 5 yrs. Oct. 10.14”, “Do 10 months 75.38”, “Rainy days in Oct. 19”, the ten-month total `157`, and average rainy-day counts of `25 2.5ths` and `172 3.5ths`.
- Missing distinct weather details include January–February drought, “less than one-third of an inch” across those months, first-quarter rainfall of “3.43 inches”, and June’s “17 inches … in three days”.

There is an important adverse example for the hypothesis here: unusually dry weather is described as beneficial locally, while damaging elsewhere. A rainfall anomaly’s sign is not its agricultural effect.

**4. [vol010_tropicalagricult1018ceyl#1891-06#061](/home/jic823/tropical/climate/obs_pilot.jsonl:18) — Upcountry, June 1891**

Precision: no clear substantive error in the three records.

Recall:

- **SHOCK/DAMAGE, WEATHER cause:** “The showery weather has ruined the chances for any more blossom”. R1 preserves the weather but loses the harm classification.
- **PEST_DISEASE candidates:** cacao’s “borer is beginning to come about a little”; coffee’s “bug is about”. These report pest presence, not demonstrated crop loss. The prompt needs to decide whether presence alone qualifies.
- **EXTRACTION:** “tea is not being planted up quite so freely as it was a little while ago”.
- **EXTRACTION:** coffee plants “in the N.-E. of last year … were put out”. This survives within the disease record’s quote but lacks a planting classification.

“FLUSH is slackening off somewhat” is a candidate qualitative decline, but the prompt does not clearly include ordinary seasonal slackening as CROP. The anticipated coffee and cacao crops are not confirmed harvested quantities.

**5. [vol013_tropicalagricult1318ceyl#1893-10#045](/home/jic823/tropical/climate/obs_pilot.jsonl:14) — Coorg**

Precision: R2 calls renovation pitting EXTRACTION. That is defensible under broad “resource use,” but pitting is not one of the enumerated activities. This is a definition problem, not a clear fabrication.

Recall:

- **EXTRACTION/manuring:** “I noted some trees treated in this way last year”; the preceding treatment includes a small dose of quick-acting manure.
- **EXTRACTION/manuring:** “the constant renovation pitting and applying of manure round the stems of the trees on one set of places in North Coorg”.

Do not convert nitrate of soda, given as an example, into a confidently identified purchase or application. “The only danger … is increased borer” is a general risk, not an actual attack.

**6. [vol014_tropicalagricult1418ceyl#1895-02#110](/home/jic823/tropical/climate/obs_pilot.jsonl:17) — Various notes, February 1895**

No definite eligible omission under the literal definitions. Coffee consumption and sales are not agricultural OUTPUT; the alleged diseases concern the general population, not plantation labourers. Criticism of recruiting does not establish a particular recruitment event or labour shortage.

This is nevertheless a false inclusion in a narrowly defined company-report study.

**7. [vol015_tropicalagricult1518ceyl#1895-07#136](/home/jic823/tropical/climate/obs_pilot.jsonl:16) — Various notes, July 1895**

Precision: R1’s Florida crop destruction and weather cause are supported. Its eligibility for the proposed Ceylon tea-company test is the problem.

Recall:

- **SHOCK/LABOUR:** “scarcity of the Indian labour”, in the Yucatan hemp paragraph.
- **EXTRACTION/crop conversion:** “many of the farmers are planting Maize instead of replanting hemp”; “New lands, as well as old hemp-growing areas, are now being used for growing Maize and other products.”
- **EXTRACTION/planting:** Hilo coffee comes from “trees that have been planted only three years”.
- Under the prompt’s unrestricted land-purchase wording, the Liverpool donor’s “purchase and laying out of the land” also qualifies—another reason to impose geographical and institutional scope.
- If qualitative OUTPUT is included: the Hilo trees “have borne quite young and abundantly”.
- The Florida weather is preserved in SHOCK evidence but has no WEATHER classification.

The hemp paragraph also describes low prices and high exchange. Whether those count as PRICE shocks without a stated deterioration is unresolved by the prompt.

**8. [vol015_tropicalagricult1518ceyl#1895-10#181](/home/jic823/tropical/climate/obs_pilot.jsonl:6) — New private estates company**

No clear wrong record or additional substantive omission. The existing quote preserves both 711 total acres and 508 tea acres, although the single `quantity` field retains only 711.

This is a proposed association, not an annual report. It should not enter that population automatically.

**9. [vol016_tropicalagricult1618ceyl#1896-10#014](/home/jic823/tropical/climate/obs_pilot.jsonl:3) — Wanarajah**

Precision:

- R1–R4 use `place="Wanarajah"`. The text names the company; it does not independently identify an estate of that name. Removing “Tea Company” does not establish a geographical entity.
- R4 is correctly summarized as a plan, but EXTRACTION currently has no field distinguishing planned planting from completed planting.

Recall:

- **WEATHER classification:** “The season has been a favourable one for tea”, currently only inside OUTPUT R2.
- **OUTPUT/history:** table entries “Crops for 1892-3 … 53,995 lb.”, 1893–4 `86,657`, and 1894–5 `117,697`.
- **EXTRACTION/acreage:** table cells report 541 acres in bearing; plantings of 300 acres in 1892, 124 in 1893 and 72 in 1895; 1,037 tea acres; 57 timber-and-grass acres; 40 jungle acres; 1,134 total.
- **EXTRACTION/forest conversion:** “The young fields of tea planted on forestland”.
- If prospective OUTPUT is allowed: “The estimate for season 1896-97 is 290,000 lb. Tea, and 200 or 300 bushels Coffee may be secured”.

“Very small” coffee production is reported, but no missed estimate or previous-year comparison is given. I would not invent a CROP shortfall.

**10. [vol017_tropicalagricult1718ceyl#1897-08#080](/home/jic823/tropical/climate/obs_pilot.jsonl:4) — Eadella**

Precision: the substantive crop and causal readings are supported. However, R1–R7’s `place="The estates"` is not the named geographical/estate entity required by the prompt.

Recall:

- No additional distinct crop shortfall is missing.
- Separate WEATHER classifications are absent for the unusually wet North-East monsoon, following “hard dry showerless weather”, and wet autumn. Their content survives in the two CROP records.
- The purchased-leaf component, “2,681 lb.”, survives in R1’s quotation but has no separate structured measure.

The report-year ends **30 April 1897**, not December. Joining it to publication-year annual rainfall would be wrong.

**11. [vol018_tropicalagricult1818ceyl#1899-05#127](/home/jic823/tropical/climate/obs_pilot.jsonl:8) — Panawal**

Precision:

- **R2 invents a realized financial consequence.** Record: “Unsatisfactory labour state caused loss on coolie advances”, quantity `£250`. Source recommends that £250 “be placed to a special reserve fund against loss on coolie advances”. A reserve is not a realized loss. The past labour difficulty is stated, but its nature and realized cost are not.
- **R3’s causal structure is unsupported.** It uses low prices as the cause of a PRICE shock whose evidence describes satisfactory overall results despite adverse market conditions. It neither identifies a distinct price decline nor supplies a cause of one.
- R1–R3 use the company name as `place`, expressly forbidden by the prompt.

Recall:

- **OUTPUT classification:** “The crop obtained for 1898 was 293,933 lb., as against an estimate of 300,000 (and a yield of 258,309 lb. in 1897)”. It exists only as SHOCK.
- **EXTRACTION:** acreage table: “Tea in full bearing” `577`; “Do. under two years old” `13`; cultivated `590`; jungle `341½`; total `931½`.
- **PRICE/exchange:** “the further rise in exchange”, reinforced by the annual comparison “1s 4 1-16d against 1s 3 11-32d”.
- A qualitative workforce-size claim is omitted: “a large enough force on the estate for present requirements”.

The crop is below estimate but above the previous year. Those are different outcomes; the analysis must retain both.

**12. [vol019_tropicalagricult1918ceyl#1899-11#082](/home/jic823/tropical/climate/obs_pilot.jsonl:9) — Consolidated**

Precision:

- **R6’s planting quotation is stitched.** It joins “52 acres on Tallagalla,” to “68 acres on Rutland” across two intervening footnotes. The planting figures are supported, but this is not a contiguous verbatim quotation.

Recall:

- **PRICE:** prices “afterwards fell away and touched the lowest on record”. This within-season setback is omitted even though the annual average improved.
- The actual-versus-estimate comparison is absent from the structured output: “Crop of tea—estimate 1,392,500; actual result, 1,368,986 lb.” The existing records preserve the actual crop and a qualitative shortfall, not the numerical baseline.
- **EXTRACTION/acreage:** both estate tables are omitted. In printed column order, full/partial/recently planted acreage is: Wattegodde `800/Nil/25`; Hoonocotua `560/25/15`; Tallagalla `397/116/70`; Ellagalla `217/6/8`; Rutland `419/30/70`; Warriagalla `466/85/83`; Sorana `263/32/205`; totals `3,062/296/476`.
- The second table adds reserve/grass-waste/total acreage: Wattegodde `Nil/70/895`; Hoonocotua `45/117/762`; Tallagalla `92/23/700`; Ellagalla `13/201/445`; Rutland `85/59/663`; Warriagalla `63/624/1,261`; Sorana `176/94/770`; totals `474/1,183/5,496`. The footnote identifies 192 acres planted with cardamoms and cocoa.
- If forecasts qualify as OUTPUT, all new-season estate estimates are missing: Wattegodde 340,000; Hoonocotua 240,000; Ellagalla 92,000; Tallagalla 230,000; Warriagalla 180,000; Rutland 167,000; Sorana 177,000 lb tea; total 1,426,000. Also 9,000 lb cardamoms, 20 cwt cocoa and 20,000 lb cinchona.

The manure recommendation is a recommendation, not evidence of application. The existing record preserves that distinction in words, but the schema cannot enforce it.

**13. [vol019_tropicalagricult1918ceyl#1900-04#094](/home/jic823/tropical/climate/obs_pilot.jsonl:11) — Ceylon Provincial**

Precision:

- **R4 exposes contradictory SHOCK definitions.** Source: blights “have been prevalent”, but attacks have not “affected the yield or impaired the vitality of the bushes”. This supports pest occurrence; it explicitly denies the proposed production harm. Calling it SHOCK is defensible under “a pest or disease attack” and questionable under “harm … actually happened”. It must not count as demonstrated crop damage.
- **R6 is a supported table reading that fails quote matching.** Record: “Tea in bearing 428 acres”. Source row has the label followed by Glassaugh’s “426½ acres”, then Brownlow’s “428 acres”. The second-column relationship is real; the flattened string is not contiguous.

Recall:

- **EXTRACTION/manuring:** production cost includes “2.25 cents per lb for expenditure on manuring operations”; previous-year manure expenditure was “1.50 cents”.
- **EXTRACTION/acreage:** partial bearing `54½`/`80`; Glassaugh young tea `40`; printed tea totals `501`/`508`; Brownlow fuel trees `2`; forest `14`/`38`; grass `2`/`27`; scrub/waste `15`/`13`; total estate acreage `532`/`585`.
- If forecasts qualify: “The Estimates for the new season point to a yield of 455,000 lb of tea”.

The Glassaugh tea components themselves conflict: 426½ + 54½ + 40 = 521, not printed total 501. This is another OCR/table inconsistency, not a model arithmetic error.

**14. [vol021_tropicalagricult2119ceyl#1902-06#086](/home/jic823/tropical/climate/obs_pilot.jsonl:5) — Kelani Valley**

Precision:

- **R3 is not a demonstrated annual PRICE decline.** Its own quotation says the annual average was “very little above” 1900. Low first-half prices are stated; a fall against a specified baseline is not. Either broaden PRICE explicitly to adverse low-price conditions or reject this classification.
- R1–R2’s `place="Company's four estates"` does not satisfy the named-place requirement.

Recall: no distinct crop shortfall or cause is missing. The adverse late-year climatic conditions lack a separate WEATHER classification, but survive in R2.

Crucially, the report **openly names both careful plucking and adverse climate**, with different timing and verbal weights. That is not evidence that management was concealed.

**15. [vol021_tropicalagricult2119ceyl#1902-06#088](/home/jic823/tropical/climate/obs_pilot.jsonl:2) — Sunnygama**

Precision:

- **R2 understates Pambagama’s crop by presenting one component as its total.** Record: “Pambagama estate produced 276,861 lb”. Source immediately adds “9,615 lb tea sold in Ceylon”. The reconciliation is exact: 641,673 + 276,861 + 9,615 = the stated total 928,149. Pambagama’s combined amount is 286,476 lb.
- **R4 changes prospective provision into completed provision.** Record: “Provision made”. Source: “provision has to be made”. It does not establish planting already undertaken.

Recall:

- The total OUTPUT of 928,149 lb exists only inside SHOCK R3.
- **EXTRACTION/acreage:** Sunnycroft’s printed planted/reserve/total cells are `1,145/668/1,813`; Pambagama’s `607/371/978`.
- If forecasts qualify: Sunnycroft `780,000`, Pambagama `335,000`, total `1,115,000` lb.

This is a management-only shortfall explanation in the peak period. It belongs in the comparison group, not merely as contextual support for the hypothesis.

**16. [vol022_tropicalagricult2219ceyl#1902-07#082](/home/jic823/tropical/climate/obs_pilot.jsonl:12) — Ouvah**

Precision:

- **R7 is the wrong kind.** “sold at an average of 6.90 per lb. against 6.40” is a selling-price comparison, not crop OUTPUT.
- **R8 has both a wrong subtype and an unsupported causal class.** “the smaller yield enhanced the producing cost” describes rising unit costs, not falling prices or worse exchange. Its cause is smaller yield; coding that cause solely MANAGEMENT imports an upstream explanation and discards the report’s jointly stated WEATHER cause.
- **R9 fabricates a continuous quote.** “The acreage … :— ... Area under Tea .. 2,186” omits the intervening table rows. The acreage is supported; the quotation is not.
- **R1–R5 require a measurement qualification.** The source introduces these quantities as “receipts from the sale of produce”. They establish marketed quantities, not necessarily crop harvested during that accounting year. R1’s “produced” is stronger than its evidence.
- R1 and R9–R11 use generic property descriptions as places. R8’s Colombo is a delivery/cost basis, not the estate’s location.

Recall:

- OUTPUT of “520 lb. per acre, against 602 lb.” survives only in SHOCK R6.
- Unfavourable climatic conditions likewise survive only inside SHOCK.
- **EXTRACTION/planting cohorts:** tea over five years old `1,926`; November–December 1897 planting `133`; 1898 `23`; 1899 `18`; 1900 `40`; 1901 `46`.
- **EXTRACTION/land stocks:** “Forest, Patna and Waste” `712`; “Total Area” `3,575`.

The table’s printed tea total is also inconsistent: 1,020,400 + 68,666 = 1,089,066, not 1,098,066. Preserve that as a source-quality flag.

**17. [vol022_tropicalagricult2219ceyl#1903-05#043](/home/jic823/tropical/climate/obs_pilot.jsonl:19) — Nilgiri**

Precision:

- **R2 suppresses conjectural status.** The source introduces an inference about why planters moved: “one is inclined to seek the reason. It must be that …”. The record presents labour difficulties preventing profits as established. Preserve that this is the correspondent’s conjecture.
- **R3 misidentifies the affected variable and causal direction.** Record: “Wages rising … checked by falling prices”, SHOCK/PRICE, cause MARKET. Source says pay has “a tendency to rise” and “would undoubtedly run high but for the fall in prices”. The actual PRICE setback is the commodity-price fall; no cause of that fall is supplied.
- **R4 is selling price, not OUTPUT:** “the average from one estate realising as much as 9d a pound”.

Recall:

- **EXTRACTION/sale:** “A group of estates near Colacumbay has just been sold to two tea planters from Assam.”
- **EXTRACTION/purchase:** “The Moyar coffee estates belonging to Lady Souter have just been bought by Mr E G Windle”.
- If planned changes qualify: purchasers “intend to open out all the uncultivated land in tea”.

The price-fall content is present in R3, but attached to the wrong summarized event.

**18. [vol022_tropicalagricult2219ceyl#1903-05#096](/home/jic823/tropical/climate/obs_pilot.jsonl:1) — Battalgalla**

Precision:

- **R3, R4 and R5 are prices, not OUTPUT:** respectively “average selling price in London”, “in Colombo … cents gross”, and “total crops averaged a selling price”.
- **R6 and R7 are sales, not manufactured crop:** “London sales amounted to 119,853 lb” and “Colombo sales 134,755 lb”. The source separately states manufactured production of 254,692 lb. These need a marketed-quantity category if retained.
- R1, R2 and R5 turn a company name into `Battalgalla Estate`; that estate name is not independently printed in the article.

Recall: no further distinct eligible claim is clearly missing. The overall price decline is already represented by R2; do not count the same decline again merely because it is repeated through market-specific averages.

**19. [vol022_tropicalagricult2219ceyl#1903-05#103](/home/jic823/tropical/climate/obs_pilot.jsonl:7) — Tyspane**

Precision:

- **R3 is price, not OUTPUT:** “average price … 5.59d. nett against 5.66d.”
- **Every record, R1–R10, has a defective place:** `Tyssane Tea Co., Ltd.` is neither the printed “TYSPANE” nor an estate name. Quote matching does not examine this invented metadata.
- **R2’s causal strength is overstated.** Source: “in view of the unfavourable weather … this may be considered satisfactory”. This is a contextual weather justification, rather than an explicit “shortfall was caused by weather” statement. It may be relevant to the historian’s rhetorical question, but should not silently equal an explicit causal attribution.
- R5 is a forecast, correctly described as estimated. Whether OUTPUT includes forecasts is unspecified.

Recall:

- **PRICE/exchange candidate:** “Exchange averaged 1/4½ per rupee against 1/4 last year.” Keep the comparison; classifying its financial direction requires an explicit exchange convention.
- **EXTRACTION:** the residual land entry “Jungle, Timber” / `168`, followed by “Waste, &c.” and a brace; total `968`. The brace makes the precise category allocation uncertain.
- WEATHER survives within SHOCK R2 but has no independent classification.

**20. [vol023_tropicalagricult2319ceyl#1904-04#088](/home/jic823/tropical/climate/obs_pilot.jsonl:10) — Simul Barie / High Forest**

Precision:

- **R4 is PRICE, not OUTPUT:** “the average (52) is 7 cents less”, compared with the position held in 1900.
- R2 drops the source’s qualification, “It seems that”, from the propagation explanation. Its MANAGEMENT class is plausible, but the text does not identify who chose the propagation method.
- R1–R3 attribute speech to *Englishman*. That is the reprint source; the identity of the quoted “we” is not established. A publication-source field should be separate from speaker.

Recall: the High Forest price decline needs a SHOCK/PRICE classification, replacing R4’s OUTPUT. No additional clear claim is missing.

This article contains two separate notices with different subjects and attribution. Article-level provenance alone does not prevent their merger.

**Prompt changes needed**

The problems above are partly generated by instructions that conflict or leave the consequential distinction undefined. The relevant definitions are in [SYSTEM](/home/jic823/tropical/climate/extract_observations.py:21).

| Problem | Specific replacement or addition |
|---|---|
| “One object per distinct claim” competes with four overlapping kinds. | “For a numerical actual shortfall, emit OUTPUT and SHOCK linked by one event identifier. Weather stated within an explanation must remain independently identifiable. Never count these representations as separate setbacks.” |
| Numerical comparisons can be extracted without recognizing the shortfall. | Add explicit examples: “75,000 against an estimate of 100,000” requires CROP even without *shortfall*, *below* or *decrease*. |
| One `quantity` cannot represent actual, estimate and previous year. | Use separate raw fields for actual amount, estimate, previous-period amount, units and denominator. Preserve separate green-leaf, made-tea and purchased-leaf quantities. |
| Actual production, sales and forecasts are mixed. | Require `measure_basis = harvested / manufactured / marketed / forecast / unclear`, and `status = realized / planned / estimated`. |
| Causal implication is treated as equivalent to explicit attribution. | Require `attribution_strength = explicit / contextual / conjectural`. Preserve hedges. Do not propagate upstream causes through another outcome unless explicitly stated. |
| Pest presence and denied damage conflict. | Separate occurrence, severity and effect: pest present; attack reported; yield loss affirmed/denied/unstated. “Very little damage” means low damage, not no damage. |
| Stocks, flows and plans share EXTRACTION. | Explicitly distinguish acreage stocks, completed changes and proposed changes. Define whether renovation pitting belongs. |
| Management is collected mainly when attached to a setback. | Capture finer plucking, resting, pruning and cultivation practices even when no shortfall is reported. Otherwise management controls are selected by the outcome. |
| Generic descriptions and company names become places. | Keep company, estate and district separately. “The estates” is unresolved, not a geocodable name. Preserve a list of estate/district associations. |
| Speaker, publisher and narrator are conflated. | Separate report author/institution, quoted speaker, reprint source and audience. |
| One sentence/300 characters cannot always contain outcome plus cause or a table relationship. | Permit multiple exact evidence spans with roles: outcome, cause, table row, column header and unit header. |

Also supply article title, report date and reporting period as context to every chunk. The second chunk of the 1888 article begins mid-sentence and receives no article metadata. “No chunk errors” does not mean its claims were recovered.

**What `norm()` does—and cannot establish**

The current result is **86/90 matched quotations and 19/19 matched cause quotations**. Those are provenance-check counts, not precision estimates.

Concrete failures:

- **Supported statements can fail:** Brownlow’s 428 acres is a valid second-column reading but not a contiguous flattened substring. Consolidated’s planting list is interrupted by footnotes. Neither should be treated like an invented claim.
- **OCR repair can fail:** the 1888 record repairs “th … three” to “the three”. That deserves a repair flag rather than automatic rejection of the weather claim.
- **Matching faithfully can preserve a bad measurement:** October “7/8 inches” passes because the function deliberately converts `\frac{7}{8}`. The internal table contradicts that quantity.
- **There are no token boundaries:** direct probes show `"10"` matches `"110"`, `"5"` matches `"5.66"`, and `"Nil"` matches `"Nilambe"`. Short numerical/table evidence is especially vulnerable.
- **Meaningless normalized quotations can pass:** `"..."` normalizes to an empty string, which is a substring of every chunk. The original nonempty-quote test does not prevent this.
- **Flattening erases table structure:** a quotation can match text assembled across cell or row boundaries without establishing the asserted station/value or estate/acreage relationship.
- **Equivalent representations can miss:** `426.5 acres` does not match `426½ acres`; `16.81` does not match `16·81`; line-break hyphenation is not repaired. The fraction conversion also fails on `\frac{7}{ 8}`.
- **None of the derived fields is checked.** A matched quote can accompany invented geography, a wrong quantity, a stronger summary or an unsupported cause class. Tyspane’s invented place demonstrates this directly.
- **Two quotations occurring in one chunk do not establish their relationship.** `cause_found=True` verifies presence, not that the quoted cause explains this particular setback.

Use exact source spans and table coordinates where available, retain raw and normalized forms, and reject empty normalized evidence. Keep OCR consistency checks separate from quotation matching.

**How the weather test could mislead**

- **Estimates are endogenous.** The 1886 anecdote explicitly says an estimate was inflated beyond reason. A shortfall against a company’s estimate can measure forecasting or presentation strategy. Keep estimate gaps separate from previous-year changes and yield per bearing acre. Consolidated’s shortfall is only about 1.7%; its materiality needs a rule fixed beforehand.
- **Bearing acreage changes.** The 1888 writer expressly attributes part of increased output to new bearing acreage. Consolidated has full, partial and recently planted areas across several districts. Total property acreage is not the yield denominator.
- **Finer plucking changes the product.** Reduced weight can accompany improved quality and price. Sunnygama reports this directly. A volume reduction is not automatically an economic setback.
- **Pruning and resting have cycles.** The 1888 account distinguishes annual pruning from plucking over 18 months or two years. Rainfall and pruning-stage effects cannot be separated by annual crop totals alone.
- **Rain has timing, intensity and lagged effects.** Eadella describes wet conditions followed by dry conditions; monthly or annual totals can conceal that sequence. Soil moisture, flushing, flowering and harvest need different exposure windows.
- **Rainfall does not measure all weather.** Wind, saline moisture, temperature and rain distribution appear in the pilot. “Unfavourable weather” cannot automatically be translated into “low rainfall”.
- **Stations may misrepresent estates.** Elevation, exposure and district boundaries matter. Consolidated’s combined crop spans Dimbula, Kotmale, Kalutara, Matale, Hewaheta and Nilambe. A single nearby station cannot adjudicate that aggregate explanation.
- **Publication year is not crop year.** Kelani’s 1902 publication concerns 1901; Eadella uses an April year-end. Weather-cause timing can be narrower still: “the latter part of the year”.
- **Printed reports are selected.** Editorial choices, publicity practices and the documented volume gaps can change the mix of companies and explanations. Repeated report/meeting accounts also need deduplication into company reporting periods.
- **The input selector does not implement the intended population.** It selects by title and word count, without the requested date, geography or sterling-company restrictions. Within the input, only 667 company-labelled articles fall in 1898–1904; that is before substantive eligibility screening.
- **Rain-table OCR can create the contradiction being sought.** INVENTORY.md already identifies mispaired cells. Station, month, unit and value must be checked together. Physical rainfall measurements are not automatically independent merely because the journal labels them official; observer provenance also matters.
- **Multiple testing offers many chances to find “excuses”.** Alternative stations, rainfall thresholds, lag windows, seasons, shortfall baselines and finer-plucking subgroups create analytical flexibility. Repeated companies and common station-month exposures also invalidate treating every claim as independent.

A genuinely adverse result for the hypothesis must be allowed in advance: weather explanations could align strongly with locally harmful conditions in the specified exposure windows; weather blame could be uncommon during suitable weather; and finer-plucking reports could disclose management openly without adding weather blame. Kelani and Ouvah already demonstrate joint disclosure, while Sunnygama offers a management-only explanation.

Predefine the eligible population, exposure windows, harmful-weather criteria, comparison group and minimum meaningful discrepancy. Include reports with no shortfall and no weather blame. Classify unresolvable location, timing or weather-type matches as **indeterminate**, rather than evidence of normal conditions. Even a robust mismatch would establish an unsupported explanation under the chosen measures; deliberate deception would require further evidence.

**Validation without a gold standard**

The proposed checks answer different questions and should not be pooled into a general assurance of validity:

- Quotation matching checks textual presence.
- OUTPUT–SHOCK consistency can detect missing classifications, but both fields come from the same model and are inconsistently populated.
- The regex baseline is neither comprehensive nor error-independent. Its sentence splitting breaks at abbreviations such as `lb.`; cross-sentence causes disappear; numeric comparisons need no shortfall keyword. Its 140-character cause window can also truncate mixed explanations.
- Reviewing disagreements cannot discover shared omissions. Both methods miss the 1886 inflated estimate and the 1888 75,000/100,000 shortfall.
- Model review anchored on extracted records can repeat the same omissions and interpretations.
- Rainfall is an outcome-side research comparison, not a semantic extraction gold standard. A valid extraction can disagree with rainfall; an invalid extraction can agree by accident.

**The cheapest useful check is an audit of estimate-bearing source paragraphs that have no linked CROP record**, including articles returning zero records. Use paragraph context, not the baseline’s sentence segmentation. Explicitly look for actual-versus-estimate comparisons and “estimate … never obtained”. This catches both clearest omitted shortfalls here. A second pass should inspect all finer-plucking/pruning passages, whether or not either extractor flags a setback.

This review can become a regression set without being advertised as a representative accuracy estimate. Add a small random sample of jointly negative paragraphs; otherwise there is still no evidence about shared false negatives.

The three changes I would make before the full run are:

1. **Freeze the population and the falsifiable test:** actual Ceylon sterling tea-company reports, explicit reporting periods, predetermined weather exposures, comparison reports and an indeterminate category.
2. **Repair the extraction schema and instructions:** separate production/sales/forecasts, actual/estimate/prior quantities, attribution strength, management practices, estate geography and exact evidence spans.
3. **Require a targeted negative audit and rainfall-table verification:** check estimate-bearing paragraphs lacking SHOCKs, reuse these counterexamples as regression checks, and verify the station-month cells that will adjudicate claims.