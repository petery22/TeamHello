"""
Post-integration data quality assessment of the merged artist table.
Checks that integration kept every record exactly once, and measures completeness,
accuracy, and consistency after the museums were combined.
Uses clean/artists_clean.csv and clean/artists_merged.csv, run merge_data.py before running.
Outputs: results/integration_quality.csv
"""

from difflib import SequenceMatcher
import pandas as pd

clean = pd.read_csv("clean/artists_clean.csv", dtype={"wikidata": str, "ulan": str})
merged = pd.read_csv("clean/artists_merged.csv", dtype=str)
MUSEUMS = {"met": "Met", "moma": "MoMA", "nga": "NGA"}
PAIRS = [("met", "moma"), ("met", "nga"), ("moma", "nga")]
results = []

def add(dimension, check, value):
    results.append({"dimension": dimension, "check": check, "value": value})

# ---------- Integrity: every cleaned record ends up in exactly one merged artist ----------
for key, museum in MUSEUMS.items():
    ids = merged[f"{key}_id"].dropna()
    expected = (clean["museum"] == museum).sum()
    add("integrity", f"{museum} records kept / cleaned", f"{len(ids):,} / {expected:,}")
    add("integrity", f"{museum} records used more than once", int(ids.duplicated().sum()))

# ---------- Completeness: does combining museums fill in missing values? ----------
# For each museum's artists: % with a field using only that museum's record (before),
# and % with it using any museum that holds the same artist (after).
shared = merged[merged["museums"].astype(int) > 1]
for field in ["nationality", "gender", "birth_year", "death_year", "wikidata", "ulan"]:
    cols = [f"{field}_{k}" for k in MUSEUMS if f"{field}_{k}" in merged.columns]
    add("completeness", f"% of all artists with {field}", round(merged[cols].notna().any(axis=1).mean() * 100, 1))
    for key, museum in MUSEUMS.items():
        if f"{field}_{key}" not in merged.columns:
            continue
        rows = merged[merged[f"{key}_id"].notna()]
        before = rows[f"{field}_{key}"].notna().mean() * 100
        after = rows[cols].notna().any(axis=1).mean() * 100
        add("completeness", f"{museum} artists with {field}: before -> after", f"{before:.1f}% -> {after:.1f}%")

# ---------- Accuracy: do matched records look like the same person? ----------
def name_similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()

for a, b in PAIRS:
    both = merged.dropna(subset=[f"name_simple_{a}", f"name_simple_{b}"])
    sim = both.apply(lambda r: name_similarity(r[f"name_simple_{a}"], r[f"name_simple_{b}"]), axis=1)
    birth_a = pd.to_numeric(both[f"birth_year_{a}"])
    birth_b = pd.to_numeric(both[f"birth_year_{b}"])
    label = f"{MUSEUMS[a]} + {MUSEUMS[b]}"
    add("accuracy", f"{label}: matched pairs", len(both))
    add("accuracy", f"{label}: very different names (similarity < 0.5)", int((sim < 0.5).sum()))
    add("accuracy", f"{label}: birth years more than 10 years apart", int(((birth_a - birth_b).abs() > 10).sum()))

# Uniqueness: one Wikidata ID on several merged artists means a possible leftover duplicate
# (the same person under two spellings) or a wrong ID (two different people)
wiki = merged[["wikidata_met", "wikidata_moma", "wikidata_nga"]].bfill(axis=1).iloc[:, 0].dropna()
repeated = wiki[wiki.duplicated(keep=False)]
add("accuracy", "Wikidata IDs on more than one merged artist", repeated.nunique())
add("accuracy", "merged artists that may be duplicates", len(repeated) - repeated.nunique())

# ---------- Consistency: for artists in 2+ museums, do the museums agree? ----------
for field in ["birth_year", "death_year", "nationality", "gender"]:
    cols = [f"{field}_{k}" for k in MUSEUMS if f"{field}_{k}" in merged.columns]
    values = shared[cols]
    compared = values.notna().sum(axis=1) > 1
    disagree = values[compared].nunique(axis=1) > 1
    add("consistency", f"{field}: artists compared", int(compared.sum()))
    add("consistency", f"{field}: % where museums disagree", round(disagree.mean() * 100, 1))

report = pd.DataFrame(results)
report.to_csv("results/integration_quality.csv", index=False)
print(report.to_string(index=False))
