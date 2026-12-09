## Data Quality

We assessed data quality at three points: on the raw downloads ([`scripts/assess_data.py`](scripts/assess_data.py) → [`results/completeness.csv`](results/completeness.csv)), on the cleaned data before integration ([`scripts/assess_quality.py`](scripts/assess_quality.py) → [`results/quality_report.csv`](results/quality_report.csv), [`results/consistency_report.csv`](results/consistency_report.csv)), and on the merged table after integration ([`scripts/assess_integration.py`](scripts/assess_integration.py) → [`results/integration_quality.csv`](results/integration_quality.csv)). All figures below come from those files.

### Pre-integration assessment

**Completeness.** Percent of cleaned artist records with each field filled in:

| Field | Met (62,571) | MoMA (15,949) | NGA (15,989) |
|---|---:|---:|---:|
| Nationality | 84.5% | 83.8% | 98.2% |
| Gender | 4.4% | 79.7% | 0.0% |
| Birth year | 74.9% | 78.7% | 87.6% |
| Death year | 68.8% | 37.5% | 75.5% |
| Wikidata ID | 32.8% | 20.3% | 57.0% |
| ULAN ID | 26.1% | 18.4% | 51.2% |
| Any ID | 35.5% | 20.5% | 65.6% |

NGA is the most complete source and MoMA has the fewest identifiers. Gender can only be studied with MoMA: NGA has no gender field, and the Met records only "Female," leaving every other artist blank. MoMA's low death-year figure is mostly expected, since many of its artists are alive. Missing values were hidden in the raw data: MoMA writes `0` for unknown years, and the Met writes `9999` for companies still in business and "(not assigned)" for missing ULAN IDs. Counting these as missing lowered the Met's raw ULAN coverage from 35.1% to 26.2%.

**Accuracy.** We found four kinds of likely errors:
- **Guessed dates:** 3,114 Met artists (and 88 NGA, 1 MoMA) have a life span of exactly 100 years starting on a round century, such as 1800–1900. These are placeholders, not real dates.
- **Founding dates recorded as birth years:** 53 Met and 32 MoMA records have a "birth year" of 2010 or later. They are companies and labels (for example, Vaquera and Denim Tears), and the year is when they were founded.
- **Wrong or duplicate IDs:** some Wikidata IDs appear on records with different names (319 at the Met, 5 at MoMA, 14 at NGA). Most are the same person spelled two ways ("Ami Huaud" and "Amy Huaud"), but some are wrong: MoMA gives Dorothea Lange and Russell Lee the same ID.
- **Estimated active periods:** for artists known only by when they worked, NGA stores a wide estimate instead of real life dates ("active 1827" is stored as 1747–1887).

**Consistency.** Before integration, 6,145 artists already shared a Wikidata ID across museums. For these, the museums disagree on the simplified name for 19.0%, birth year for 11.9%, death year for 8.8%, and nationality for 7.3%. Many birth-year differences are about five years apart for older artists, whose exact dates are uncertain (Giorgio Ghisi is born in 1515 at the Met and 1520 at NGA). Format inconsistencies between the museums (full web links vs. bare IDs, full dates vs. years, "American, born Hungary" vs. "American") were fixed during cleaning.

**Timeliness.** All three files were downloaded on November 19, 2026, and are verified with SHA-256 checksums in [`scripts/download_data.py`](scripts/download_data.py). The sources are actively maintained: NGA publishes a new export daily, and the Met and MoMA weekly (last updated November 16 and 17). This makes the data current but means a later download will differ, so the checksums pin our results to one snapshot. In content, MoMA is the most current collection: 31.7% of its artists with a known birth year were born in 1950 or later, compared with 8.8% at NGA and 5.0% at the Met.

**Integration feasibility.** Integration is feasible because all three museums record the same two global identifiers (Wikidata and ULAN), which share one format after cleaning, and 6,145 artists already match exactly on Wikidata. Because 34–80% of artists have no ID, matching must fall back on names and birth years, which cleaning makes comparable through the simplified name.

### Post-integration assessment

**Completeness.** Integration fills gaps by combining museums. NGA artists with a known gender rose from 0% to 17.1%, MoMA artists with a Wikidata ID from 20.3% to 29.2%, and NGA artists with a ULAN ID from 51.2% to 56.0%.

**Accuracy.** Every cleaned record appears in the merged table exactly once (62,571 Met, 15,949 MoMA, and 15,989 NGA records kept; none used twice). Name matching was 99.3% precise at the chosen threshold of 0.9, tested against artists whose Wikidata IDs confirm the answer ([`results/threshold_eval.csv`](results/threshold_eval.csv)). Among matched pairs, 47 have very different names, but these are almost all real matches between a pseudonym and a real name ("Lewis Carroll" and "Charles Lutwidge Dodgson"). 251 pairs have birth years more than 10 years apart. All of them were matched on an ID, and most are date disagreements between museums (Hans Memling: 1465 vs. 1445), but a few are wrong IDs: the Met's Yoshida Hiroshi is matched with his son, Toshi Yoshida. Finally, 366 Wikidata IDs appear on more than one merged artist, so up to 395 artists (0.5%) may be counted twice under different spellings.

**Consistency.** For artists held by two or more museums, the museums disagree on birth year for 9.6% (of 8,856 compared), death year for 10.7% (7,352), nationality for 7.9% (8,839), and gender for 2.2% (510). Pairwise rates are in [`results/disagreements.csv`](results/disagreements.csv).

**Timeliness.** The merged table combines three snapshots taken on the same day, so no source is out of date relative to the others.

**Evidence that integration succeeded.** No records were lost or reused, name matches are 99.3% precise, matched artists agree on dates and nationality about 90% of the time, and merging measurably improved completeness. The remaining errors are small and traceable to the source data: wrong IDs, recorded date differences, and about 0.5% possible duplicates.

## Data Cleaning

Cleaning is done by [`scripts/clean_data.py`](scripts/clean_data.py), which reads the three raw files and writes one combined table, [`clean/artists_clean.csv`](clean/artists_clean.csv), with one row per artist per museum. The number of rows each step changed is saved in [`results/cleaning_log.csv`](results/cleaning_log.csv). The Met is counted once per artwork mention, since duplicates are removed in the final step.

| Operation | Quality issue it addresses | Rows affected |
|---|---|---:|
| Renamed each museum's columns to one shared set of names | Consistency: the same field had different names in each file | — |
| Split Met cells listing several artists (`A\|B`) into one row per artist | Structure: the Met has one row per artwork, not per artist | — |
| Kept only NGA records for individuals who made an artwork | Accuracy: NGA also lists donors, companies, couples, and funds | 11,990 |
| Extracted the bare ID from Wikidata and ULAN values; blanked anything that is not a valid ID | Consistency (the Met stores full web links) and completeness (the Met's "(not assigned)" was counted as a value) | 48,037 |
| Kept only the year from dates | Consistency: some Met dates are full dates such as 1938-05-20 | — |
| Blanked years of `0` and `9999` | Completeness: placeholders for "unknown" were counted as real years | 37,241 |
| Blanked impossible date pairs (death before birth, or over 110 years apart) | Accuracy: errors and NGA's estimated active periods | 14,495 |
| Lowercased gender | Consistency: "Female" (Met) vs. "female" (MoMA) | — |
| Blanked "Nationality unknown"; kept the first part of nationalities with extra detail | Completeness and consistency: "American, born Hungary" vs. "American" | 20,531 |
| Added a simplified name (lowercase, no accents, punctuation, or text in parentheses) | Consistency: the same artist is written differently across museums ("Rembrandt (Rembrandt van Rijn)" becomes "rembrandt") | — |
| Removed anonymous, unknown, workshop, school, "circle of," and "follower" records, plus records with no name | Accuracy: these are not one identifiable person and cannot be matched | 17,052 |
| Removed duplicates: same museum, simplified name, birth year, and death year, keeping the record with IDs | Uniqueness: the Met lists an artist once per artwork (a search for "Rembrandt" returned 505 rows before this step and 4 after) | 399,655 |

The result is 94,509 records: 62,571 Met, 15,949 MoMA, and 15,989 NGA.

Two cleaning decisions answered open questions in our project plan. We removed workshops and unknown artists because they cannot be matched to a person in another museum. We used Python instead of OpenRefine so cleaning runs automatically as one step of the workflow.

We did not "correct" values where museums disagree, such as different birth years for the same artist, because we cannot tell which museum is right. Those differences are kept and reported as findings. Guessed date ranges (such as 1800–1900) and company founding years were also kept but flagged in the quality assessment, since removing them would hide how often they occur. Duplicates under different spellings of the same name were not merged during cleaning; this is the main source of the possible 0.5% double counting noted above.
