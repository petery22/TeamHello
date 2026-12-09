# Data Cleaning and Quality Assessment

Cleaning and quality assessment are split into separate, single-purpose scripts. Run them in this order, from the main project folder:

| Step | Script | Uses | Produces |
|---|---|---|---|
| 1. Profile raw data | [`scripts/assess_data.py`](../scripts/assess_data.py) | `data/` | [`results/completeness.csv`](../results/completeness.csv) |
| 2. Clean | [`scripts/clean_data.py`](../scripts/clean_data.py) | `data/` | [`clean/artists_clean.csv`](../clean/artists_clean.csv), [`results/cleaning_log.csv`](../results/cleaning_log.csv) |
| 3. Pre-integration quality | [`scripts/assess_quality.py`](../scripts/assess_quality.py) | `clean/artists_clean.csv` | [`results/quality_report.csv`](../results/quality_report.csv), [`results/consistency_report.csv`](../results/consistency_report.csv) |
| 4. Integrate | [`scripts/merge_data.py`](../scripts/merge_data.py) | `clean/artists_clean.csv` | `clean/artists_merged.csv` (see [`integration.md`](integration.md)) |
| 5. Post-integration quality | [`scripts/assess_integration.py`](../scripts/assess_integration.py) | `clean/artists_clean.csv`, `clean/artists_merged.csv` | [`results/integration_quality.csv`](../results/integration_quality.csv) |

## Data Quality

We assessed data quality at three points where all the figures below refer to. These three points are on the raw downloads ([`scripts/assess_data.py`](../scripts/assess_data.py) → [`results/completeness.csv`](../results/completeness.csv)), on the cleaned data before integration ([`scripts/assess_quality.py`](../scripts/assess_quality.py) → [`results/quality_report.csv`](../results/quality_report.csv), [`results/consistency_report.csv`](../results/consistency_report.csv)), and on the merged table after integration ([`scripts/assess_integration.py`](../scripts/assess_integration.py) → [`results/integration_quality.csv`](../results/integration_quality.csv)).

### Pre-integration assessment

For completeness, the table below shows the percentage of cleaned artists records with each field filled in.

| Field | Met (62,571) | MoMA (15,949) | NGA (15,989) |
|---|---:|---:|---:|
| Nationality | 84.5% | 83.8% | 98.2% |
| Gender | 4.4% | 79.7% | 0.0% |
| Birth year | 74.9% | 78.7% | 87.6% |
| Death year | 68.8% | 37.5% | 75.5% |
| Wikidata ID | 32.8% | 20.3% | 57.0% |
| ULAN ID | 26.1% | 18.4% | 51.2% |
| Any ID | 35.5% | 20.5% | 65.6% |

NGA is the most complete out of the three sources and MoMA has the fewest identifiers. Gender can only be studied with MoMA because NGA has no gender field and the Met records only “Female”, which leaves every other artist blank. The low “Death year” figure from MoMA makes sense because many of the artists observed are still alive. In the raw data, some missing values were hidden, like MoMA writing 0 for unknown years, and the Met writes 9999 for companies still in business and "(not assigned)" for missing ULAN IDs. Counting these as missing lowered the Met's raw ULAN coverage from 35.1% to 26.1%. 

For accuracy, we found a few likely errors that decrease pre-integration accuracy.
- 3,114 Met artists (also 88 NGA artists and 1 MoMA artist) have a life span of exactly 100 years starting on a round century, which are perceived to be placeholder dates instead of real and accurate dates. 
- 53 Met and 32 MoMA records have a "birth year" of 2010 or later. They are companies and labels, like Vaquera and Denim Tears, and the year recorded is when they were founded. This does not represent the accurate birth year of an artist.
- Some Wikidata IDs appear on records with different names (319 at the Met, 5 at MoMA, 14 at NGA). Most are the same person spelled two ways, like "Ami Huaud" versus "Amy Huaud", but some are wrong, like MoMA giving Dorothea Lange and Russell Lee the same ID.
- For artists known only by when they worked, NGA stores a wide estimate instead of real and accurate life dates. For example, "active 1827" is stored as 1747 to 1887.

For consistency, 6,145 artists already shared a Wikidata ID across museums. For these, the museums disagree on the simplified name for 19.0%, birth year for 11.9%, death year for 8.8%, and nationality for 7.3%. Many birth year differences are about five years apart for older artists, whose exact dates are uncertain. Format inconsistencies between the museums, such as full web links vs. bare IDs, full dates vs. years, and "American, born Hungary" vs. "American", were fixed during cleaning.

For timeliness, all three files were downloaded on November 19, 2026, and are verified with SHA-256 checksums in [`scripts/download_data.py`](../scripts/download_data.py). We know the sources are actively maintained because NGA publishes a new export daily, and the Met and MoMA publish weekly. This means the data is fairly current but a later download will show more recent published additions, so the checksums pin our results to one snapshot. For data content timeliness, MoMA is the most current collection because 31.7% of its artists with a known birth year were born in 1950 or later, compared to 8.8% at NGA and 5.0% at the Met.

For integration feasibility, we know integration is feasible because all three museums record Wikidata and ULAN as the same two global identifiers, which share one format after cleaning. Also 6,145 artists already match exactly on Wikidata.

### Post-integration assessment

For completeness, integration fills gaps by combining the museums. NGA artists with a known gender increased from 0% to 17.1%, MoMA artists with a Wikidata ID increased from 20.3% to 29.2%, and NGA artists with a ULAN ID increased from 51.2% to 56.0%. 

For accuracy, every cleaned record appears in the merged table exactly once, with 62,571 Met, 15,949 MoMA, and 15,989 NGA records kept. Name matching was 99.3% precise at the chosen threshold of 0.9 and tested against artists whose Wikidata IDs confirm the answer in ([`results/threshold_eval.csv`](../results/threshold_eval.csv)). 47 matched pairs have very different names, but these are almost all real matches between a fictional name and a real name, like "Lewis Carroll" and "Charles Lutwidge Dodgson". 251 pairs have birth years more than 10 years apart. All of them were matched on an ID, and most of them are date disagreements between museums. However, a few are wrong IDs, like the Met's Yoshida Hiroshi being matched with his son, Toshi Yoshida. 366 Wikidata IDs also appear on more than one merged artist, so up to 395 artists may be counted twice under different spellings.

For consistency, the museums disagree on birth year for 9.6% of 8,856 compared, death year for 10.7% (7,352), nationality for 7.9% (8,839), and gender for 2.2% (510) for artists held by two or more museums. Pairwise rates are in [`results/disagreements.csv`](../results/disagreements.csv).

For timeliness, the merged table combines three snapshots taken on the same day, so no source is out of date relative to the others. 

We also know that integration succeeded because no records were lost or reused, name matches are 99.3% precise, matched artists agree on dates and nationality about 90% of the time, and merging measurably improved the completeness. The remaining errors are small and traceable to the source data, such as wrong IDs, recorded date differences, and about 0.5% potential duplicates.

## Data Cleaning

Cleaning is done by [`scripts/clean_data.py`](../scripts/clean_data.py), which reads the three raw files and writes one combined table, [`clean/artists_clean.csv`](../clean/artists_clean.csv), with one row per artist per museum. The number of rows each step changed is saved in [`results/cleaning_log.csv`](../results/cleaning_log.csv). The Met is counted once per artwork mentioned, since duplicates are removed in the final step.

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

After cleaning, there are 94,509 records: 62,571 Met, 15,949 MoMA, and 15,989 NGA. Two cleaning decisions answered open questions in our project plan. We removed workshops and unknown artists because they cannot be matched to a person in another museum, and we used Python so cleaning runs automatically as one step. 

We did not "correct" values where museums disagree, such as different birth years for the same artist, because we cannot tell which museum is right. Those differences are kept and reported as findings. Guessed date ranges, such as 1800 to 1900, and company founding years were also kept but flagged in the quality assessment, since removing them would hide how often they occur. Duplicates under different spellings of the same name were not merged during cleaning because this is the main source of the possible 0.5% double counting we discussed earlier.