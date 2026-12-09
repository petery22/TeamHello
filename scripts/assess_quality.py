"""
Pre-integration data quality assessment of the cleaned artist data.
Covers completeness, accuracy, consistency, and timeliness for each museum.
Uses clean/artists_clean.csv, run clean_data.py before running.
Outputs: results/quality_report.csv, results/consistency_report.csv
"""

import pandas as pd

df = pd.read_csv("clean/artists_clean.csv", dtype={"wikidata": str, "ulan": str}).convert_dtypes()
FIELDS = ["name", "nationality", "gender", "birth_year", "death_year", "wikidata", "ulan"]

rows = {}
for museum, d in df.groupby("museum"):
    r = {"number_of_artists": len(d)}

    # Completeness: percent of artists with each field filled in
    for col in FIELDS:
        r[f"pct_with_{col}"] = round(d[col].notna().mean() * 100, 1)
    r["pct_with_any_id"] = round((d["wikidata"].notna() | d["ulan"].notna()).mean() * 100, 1)

    # Accuracy: guessed dates (exactly 100 years on a round century, like 1800-1900)
    guessed = (d["birth_year"] % 100 == 0) & (d["death_year"] - d["birth_year"] == 100)
    r["guessed_date_ranges"] = int(guessed.sum())
    # Accuracy: birth years of 2010 or later are founding dates of companies and labels, not births
    r["birth_year_2010_or_later"] = int((d["birth_year"] >= 2010).sum())
    # Accuracy: one Wikidata ID on records with different names. Usually the same person spelled
    # two ways (a duplicate that survived cleaning), sometimes a wrong ID (two different people).
    names_per_id = d.dropna(subset=["wikidata"]).groupby("wikidata")["name_simple"].nunique()
    r["wikidata_ids_on_different_names"] = int((names_per_id > 1).sum())

    # Timeliness: how much each collection covers recent (contemporary) artists
    r["pct_born_1950_or_later"] = round((d["birth_year"] >= 1950).sum() / d["birth_year"].notna().sum() * 100, 1)

    rows[museum] = r

quality = pd.DataFrame(rows)
quality.to_csv("results/quality_report.csv")
print(quality.to_string())

# Consistency: for artists in more than one museum (same Wikidata ID), do the museums agree?
shared = df.dropna(subset=["wikidata"]).groupby("wikidata").filter(lambda g: g["museum"].nunique() > 1)
consistency = []
for col in ["name_simple", "birth_year", "death_year", "nationality"]:
    values = shared.dropna(subset=[col]).groupby("wikidata")[col].nunique()
    consistency.append({"field": col, "artists_compared": len(values),
                        "artists_disagree": int((values > 1).sum()),
                        "pct_disagree": round((values > 1).mean() * 100, 1)})
consistency = pd.DataFrame(consistency)
consistency.to_csv("results/consistency_report.csv", index=False)
print(f"\nArtists in more than one museum (same Wikidata ID): {shared['wikidata'].nunique():,}")
print(consistency.to_string(index=False))
