## Data Dictionary

This file describes every column in the data files created by this project. A blank cell always means the value is missing or unknown.

- [Cleaned data: `clean/artists_clean.csv`](#cleaned-data-cleanartists_cleancsv)
- [Merged data: `clean/artists_merged.csv`](#merged-data-cleanartists_mergedcsv)
- [Results files: `results/`](#results-files)
- [Input data: `data/`](#input-data)

## Cleaned data: `clean/artists_clean.csv`

Created by [`scripts/clean_data.py`](../scripts/clean_data.py). One row per artist per museum (94,509 rows).

| Column | Type | Description | Example | Notes |
|---|---|---|---|---|
| `museum` | text | Museum the record comes from | `Met` | `Met`, `MoMA`, or `NGA` |
| `name` | text | Artist name as written by the museum | `Rembrandt (Rembrandt van Rijn)` | Never blank |
| `nationality` | text | First nationality listed | `French` | "American, born Hungary" becomes "American" |
| `gender` | text | Gender, in lowercase | `female` | Met records only `female`; NGA has none |
| `birth_year` | integer | Year of birth (or founding, for companies) | `1606` | Negative = BCE. Placeholders (0, 9999) removed |
| `death_year` | integer | Year of death | `1669` | Often blank for living artists |
| `wikidata` | text | Wikidata ID | `Q5598` | `Q` followed by digits |
| `ulan` | text | Getty ULAN ID | `500011051` | 9 digits |
| `name_simple` | text | Simplified name used for matching | `rembrandt` | Lowercase, no accents or punctuation |

## Merged data: `clean/artists_merged.csv`

Created by [`scripts/merge_data.py`](../scripts/merge_data.py). One row per artist after integration (83,827 rows). See [`integration.md`](integration.md) for the matching method.

### Columns repeated for each museum

Each column below appears three times, ending in `_met`, `_moma`, or `_nga`. They have the same meaning as in the cleaned data and are blank if the artist is not in that museum.

| Column | Type | Description |
|---|---|---|
| `museum_*` | text | Museum name, if the artist is in that museum |
| `name_*` | text | Artist name |
| `name_simple_*` | text | Simplified name |
| `nationality_*` | text | Nationality |
| `gender_*` | text | Gender (`gender_nga` is always blank) |
| `birth_year_*` | integer | Birth year |
| `death_year_*` | integer | Death year |
| `wikidata_*` | text | Wikidata ID |
| `ulan_*` | text | ULAN ID |

### Integration columns

| Column | Type | Description | Values |
|---|---|---|---|
| `artist_id` | integer | Unique ID for each artist | 0 to 83,826 |
| `met_id`, `moma_id`, `nga_id` | integer | Row number in that museum's part of the cleaned data | Blank if not in that museum |
| `IntegrationMethod_met_moma` | text | How the Met and MoMA records were combined | `join` (by ID), `link` (by name), or `append` (no match) |
| `IntegrationMethod_nga` | text | How the NGA record was combined | `join`, `link`, or `append` |
| `museums` | integer | Number of museums holding the artist | `1`, `2`, or `3` |

## Results files

All files are in [`results/`](../results/). Percentages are on a 0–100 scale.

| File | Created by | Columns | What each row is |
|---|---|---|---|
| [`completeness.csv`](../results/completeness.csv) | `assess_data.py` | field; `Met`, `MoMA`, `NGA` | Percent of raw records with a field filled in |
| [`cleaning_log.csv`](../results/cleaning_log.csv) | `clean_data.py` | `step`, `rows_affected` | One cleaning step |
| [`quality_report.csv`](../results/quality_report.csv) | `assess_quality.py` | measure; `Met`, `MoMA`, `NGA` | One pre-integration quality measure |
| [`consistency_report.csv`](../results/consistency_report.csv) | `assess_quality.py` | `field`, `artists_compared`, `artists_disagree`, `pct_disagree` | Disagreement on one field before integration |
| [`integration_quality.csv`](../results/integration_quality.csv) | `assess_integration.py` | `dimension`, `check`, `value` | One post-integration quality check |
| [`overlap.csv`](../results/overlap.csv) | `merge_data.py` | `number_of_museums`, `artists` | Artists held by 1, 2, or 3 museums |
| [`threshold_eval.csv`](../results/threshold_eval.csv) | `merge_data.py` | `threshold`, `precision`, `recall` | Name-matching accuracy at one threshold |
| [`overlap_by_museum.csv`](../results/overlap_by_museum.csv) | `analyze_data.py` | `museums`, `artists` | Artists held by one combination of museums |
| [`match_method.csv`](../results/match_method.csv) | `analyze_data.py` | `match_method`, `artists` | Shared artists matched by ID or by name |
| [`disagreements.csv`](../results/disagreements.csv) | `analyze_data.py` | `field`, `museums`, `artists_compared`, `artists_disagree`, `pct_disagree` | Disagreement on one field for one pair of museums |

## Input data

Columns used from each museum's file:

| Cleaned column | Met (`MetObjects.csv`) | MoMA (`Artists.csv`) | NGA (`constituents.csv`) |
|---|---|---|---|
| `name` | `Artist Display Name` | `DisplayName` | `forwarddisplayname` |
| `nationality` | `Artist Nationality` | `Nationality` | `nationality` |
| `gender` | `Artist Gender` | `Gender` | (none) |
| `birth_year` | `Artist Begin Date` | `BeginDate` | `beginyear` |
| `death_year` | `Artist End Date` | `EndDate` | `endyear` |
| `wikidata` | `Artist Wikidata URL` | `Wiki QID` | `wikidataid` |
| `ulan` | `Artist ULAN URL` | `ULAN` | `ulanid` |

NGA's `constituenttype` and `artistofngaobject` columns are used only to filter out non-artists.