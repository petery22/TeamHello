# Integration

`scripts/merge_data.py` matches artist records across the Met, MoMA, and NGA and combines them into a single table with one row per artist (`clean/artists_merged.csv`). It uses `clean/artists_clean.csv`, so run it after `clean_data.py`:

`python scripts/merge_data.py`

| File | Description |
|---|---|
| `clean/artists_merged.csv` | One row per artist, with every museum's columns included |
| `results/overlap.csv` | The number of artists found in 1, 2, or 3 museums |
| `results/threshold_eval.csv` | Accuracy of name matching at different threshold values |

## Integration Steps

The museums are integrated two different times. First, the Met and MoMA, and then NGA is added to that combined table. Integration was done in three stages:

| Stage | Method | Matched using | Reason |
|---|---|---|---|
| 1a | `join` | Exact match on ULAN ID | IDs identify artists exactly, so they are the most reliable match |
| 1b | `join` | Exact match on Wikidata ID, for records that weren't joined on ULAN ID | Finds matches where only one museum has the ULAN ID, but both have a Wikidata ID |
| 2 | `link` | Record linkage on the remaining records. Same surname and birth year, and a Jaro-Winkler name similarity of at least 0.9 | Many records without an artist's ID have names and birth years. Using Jaro-Winkler allows spelling differences (such as "Rob." vs "Robert") to be matched |
| 3 | `append` | Records that still haven't been matched are recorded as artists found in only one museum | All remaining records are kept and recorded as being in one museum |

After each round of integration, the script checks that every record was joined, linked, or appended exactly once.

Matches are one-to-one, meaning that if a record matches two records in the other museum, only one match is kept.

Before NGA is added, each Met + MoMA artist gets one set of values to match against NGA. MoMA's values are used when available, since its file has one row per artist. If not, the Met's values are used.

## Threshold Evaluation

To choose the name similarity threshold, name matching was tested on records that have a Wikidata ID and the same birth year. Since records with the same Wikidata ID are the same artist, we know the right answer for every pair.

| Threshold | Precision | Recall |
|---|---|---|
| 0.80 | 0.991 | 0.973 |
| 0.85 | 0.992 | 0.964 |
| **0.90** | **0.993** | **0.929** |
| 0.95 | 0.993 | 0.886 |

Precision is the share of name matches that were correct, and recall is the share of true matches that the name matching found. A threshold value of 0.9 ties 0.95 for the highest precision, but it also finds more true matches. Lower thresholds find more matches, but also find more false positives.

## Results

| Round | Joined on ID | Linked by name | Only in first | Only in second |
|---|---|---|---|---|
| Met + MoMA | 1,761 (ULAN 1,658, Wikidata 103) | 1,329 | 59,481 Met | 12,859 MoMA |
| (Met + MoMA) + NGA | 6,034 (ULAN 4,960, Wikidata 1,074) | 1,558 | 67,838 Met/MoMA | 8,397 NGA |

The integrated table has 83,827 artists: 74,843 in one museum, 7,286 in two, and 1,698 in all three. Counting each artist once per museum they appear in gives back all 94,509 cleaned records.

| Museums | Artists |
|---|---:|
| Met only | 54,412 |
| MoMA only | 12,034 |
| NGA only | 8,397 |
| Met + MoMA | 1,392 |
| MoMA + NGA | 825 |
| Met + NGA | 5,069 |
| Met + MoMA + NGA | 1,698 |

## Integration Schema

Each row of `clean/artists_merged.csv` is one artist.

| Column | Description |
|---|---|
| `artist_id` | Unique ID for each artist in the integrated table |
| `name_met`, `name_moma`, `name_nga` | Artist name as recorded by each museum |
| `nationality_*`, `gender_*`, `birth_year_*`, `death_year_*` | Each museum's value for that field |
| `wikidata_*`, `ulan_*` | Each museum's Wikidata and ULAN IDs |
| `name_simple_*` | Each museum's simplified name, used for matching |
| `museum_*` | Museum name, filled in if the artist is in that museum |
| `met_id`, `moma_id`, `nga_id` | Row number of the record in that museum's part of `artists_clean.csv` |
| `IntegrationMethod_met_moma` | How the Met and MoMA records were combined: `join`, `link`, or `append` (blank for NGA-only artists) |
| `IntegrationMethod_nga` | How the NGA record was combined with the Met + MoMA table: `join`, `link`, or `append` |
| `museums` | Number of museums the artist appears in (1 to 3) |