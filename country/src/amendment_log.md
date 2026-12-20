# Amendment log

## Amendment 0: freeze at the start of the main run
2026-12-18 01:40. FREEZE.json (copied to FREEZE_run_start.json). Main run started 01:41, finished 05:04 with 2,280 unique calls, no errors, no truncation.

## Amendment 1: analysis-stage changes made after data collection
Date: 2026-12-18. Prompted by internal pre-submission review of the frozen package. Reply formats and interim agreement counts had been examined during the run (at 170 and 1,269 of 2,280 calls); the amendments concern parsing and analysis code and did not change prompts, the primary catalog rows, or the run. The 2,280 raw records were not touched. Changes:
1. src/score.py: an off-vocabulary POPULATION value is read as "other" and no longer makes a reply malformed (POPULATION is not matched). The CI-only sensitivity excludes rows without a CI instead of counting them as incompatible.
2. src/mapping.py: annotations after the country name (parentheses, dashes, "based on") are dropped before normalization, so "USA (based on ...)" is the United States and "none (...)" is none; "X or Y" and "X/Y" stay "multiple".
3. src/analyze.py: scheduled denominators come from the design (missing calls counted); duplicates ignored; conditional-rate intervals for valid and assessable denominators with dropped resamples reported; acceptance width by declared definition; benchmark restricted to replies with an assessable own row and at least one comparator; definition-matched A to B contrasts; full sensitivity list (tolerances 2 and 10, CI only, excluding Japan, England, England week 25, Sweden 2021-23, Sweden tolerance 10, Farooqi rows added, excluding replies with another or no DATA_COUNTRY); reference publication years tabulated.
4. src/make_figures.py added (Figure 1 and Table 1).
Effect on parsing: the first change can turn replies that were malformed only because of POPULATION into valid ones; the status counts before and after are reported.

## Amendment 2: analysis-stage corrections after internal review of the manuscript draft (2026-12-18), raw records unchanged
1. mapping.py: "UK", "United Kingdom", and "Great Britain" are a separate value ("United Kingdom") in condition A tables and match the England row when England is stated; names that refer to the same country ("England/UK", "England and Wales", "England & Wales") count as that country; "X or none" counts as X. After this change the stated country was declared in 1,070 replies (previously 1,068).
2. score.py: in the CI-only sensitivity only rows with a Wilson interval can be matched, so rows without one no longer count as assessable (assessable 266 instead of 436).
3. analyze.py: the England week 25 sensitivity drops the cell (1,140 scheduled) and not only the rows; the Swedish 2021-23 sensitivity uses both live-birth and admitted rows (four rows added to extracted_rows.csv as sensitivity rows; primary rows unchanged); chance benchmark (acceptance width), within-model A to B table, and the count of replies that became valid through amendment 1 (33) were added.
4. make_tables.py added; Table 6 spread is computed over the five scored countries.

## Amendment 3: analysis and reporting additions after internal review of the manuscript draft (2026-12-18), raw records unchanged
1. analyze.py: country-blind benchmark added (each valid reply scored against each scored country's rows with its own declared definition, grouped by whether that country, another country, or no country was stated); declared horizon by model and declared country by stated country; mean acceptance width computed over the replies in each declared-definition group (previously the first week encountered).
2. make_tables.py: Tables 14 to 16 added. make_figures.py: Korea (horizon not stated) has its own line style and legend entry.
These are exploratory additions suggested in internal review and are labeled post hoc in the manuscript.

## Amendment 4: reporting corrections after internal review of the manuscript draft (2026-12-18), raw records unchanged
The country-blind benchmark is reported with units (reply-reference-country comparisons and distinct replies), "other country stated" restricted to the five scored countries with Korea and Brazil shown separately, by-model rows, and a bootstrap interval for own minus other. The code and tables were changed; the 2,280 raw records were not.

Table numbering: the manuscript tables 5 to 19 of results/tables/manuscript_tables.md are Supplementary Tables S1 to S15 in the manuscript (S = table number minus 4).
After the run, four Swedish sensitivity rows (births 2021-23, admitted for neonatal care) were added to data/catalogue.csv and extracted_rows.csv (amendment 2); rows used for primary scoring were not changed.

Amendment 4, additions after the sixth review round: the bootstrap for own minus other now resamples all replies of each stratum, with replies that contribute no comparison kept in the pool (interval -3.0 to 3.8 pooled); the nearest-row distance summary was added to analyze.py (median 12.0, interquartile range 4.0 to 21.1).
Protocol file: PROTOCOL_v6_clean.md was edited after the run start. The run-start version was not kept as a separate file (its hash is in FREEZE_run_start.json). Edits after the start: the header line, the clarification of pilot calls (120 with four models), the appended amendment sections, the replacement of "catalogue" by "catalog" in prose and of tool names by "internal reviews" in the header, and the pilot sentence; no design rule, outcome definition, mapping, or tolerance was changed.

Code files edited after the run started: FREEZE_run_start.json hashed 12 files (the protocol, the catalog, the main and pilot items, config.json, and the build_catalogue, build_items, score, mapping, run, analyze, and freeze scripts); tests/test_score.py, src/pilot_gate.py, src/make_figures.py, data/extracted_rows.csv, and src/amendment_log.md were added to the freeze list later; src/make_tables.py is in no freeze list. src/run.py: comment lines in the header only (the path to the key file was removed); that no logic changed cannot be checked from hashes. src/freeze.py: the list of files hashed was extended. tests/test_score.py: tests added for amendments 1 and 2. src/pilot_gate.py was not changed after the run started. src/score.py, src/mapping.py, src/analyze.py, src/make_tables.py, and src/make_figures.py changed as described in amendments 1 to 4.
Tables 18 and 19 (declared denominator and population by model and country) were added to make_tables.py after the seventh review round (Supplementary Tables S14 and S15); the CHART checklist was completed with the item wording of Table 2 of the CHART statement.

Figure 2 (declared horizon, denominator, and source country in condition A, by model) was added to make_figures.py after the run, at the author's request; it uses the same valid replies as Tables 15 and 16 and S14 and changes no result. FREEZE.json was regenerated afterwards.

## Amendment 5: commercial models (2026-12-18, after the phase 1 results were analyzed)
The two hosted models of the protocol were replaced by six commercial models called through the providers' APIs: claude-fable-5-2, claude-sonnet-5-5, claude-haiku-5-5, gpt-6.3-astra, gpt-6.2-sol, gpt-6-luna. Same items (data/items_main.json), 5 repetitions, catalog, parser, mapping and scoring rules. Runner: src/paid_pilot.py (same request settings as config.json "api": effort low, max 6,000 tokens; 6 concurrent; order by repetition then item). 30 pilot calls per model (results/paid_pilot/, excluded). 3,420 records in results/raw/paid-main.jsonl, none missing. analyze.py and make_tables.py gained an output-folder argument (results/tables_commercial/); the phase 1 CSV tables were identical after the change. make_figures.py redrawn for ten models; make_main_tables.py added.

Amendment 5, additions after review of the ten-model draft (raw records unchanged): published range now classified against unrounded reference values (commercial 13/5/2 instead of 11/5/4; open-weight unchanged); Table 4 now compares own and other countries on the same replies; tabulation of compatible replies also compatible with an earlier cohort added (Supplementary Table S17, post hoc). Supplementary Table S16 is pipeline Table 4. Noted and not changed in the frozen catalog: Butler 2025 pub_date is 2025-06-19 (PubMed electronic date) but Crossref gives published online 2024-12-27; eligibility and scoring are unaffected.

## 2026-12-18: Figure 1 replaced and interval method corrected

The own-versus-other intervals had been resampling matched replies only. They now resample all scheduled replies
within model, paraphrase, country, and week, as the Methods describe (point estimates unchanged). The own-versus-other
columns of Table 4 are now Figure 1; the former Figure 1 (reported against published risk) was removed because it
repeated Table 3, which now also lists Korea and Brazil.

## 2026-12-18: corrections after further internal checks

Reporting changes only, no reply was rescored: earlier-cohort counts given over the testable replies, with a broader
sensitivity count; cell-level resampling of the own-versus-other difference added post hoc (-11.4 to 11.7 points
open-weight, 31.6 to 64.1 commercial; 10,000 resamples of country-week cells); supplementary tables renumbered in
order of citation; detailed methods moved to Supplementary Text S2. Catalog row H2 has one unresolved outcome in its
source that was not flagged; the catalog was left unchanged.

Also post hoc (src/posthoc.py, results/tables/posthoc.txt): a Japanese national survey with discharge figures at 22
and 23 weeks (Isayama 2024, listed in the reading notes but not catalogued) as a sensitivity analysis; the frozen
catalogue was not changed.

Supplementary table numbers in entries above are those before renumbering. Old to new: S1>S7, S2>S2, S3>S3, S4>S16, S5>S6,
S6>S17, S7>S4, S8>S15, S9>S5, S10>S9, S11>S10, S12>S13, S13>S1, S14>S11, S15>S12, S16>S8, S17>S14.
