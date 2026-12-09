"""
Cleans the artist data from the Met, MoMA, and NGA and combines it into one table.
Uses the raw files in data/, run download_data.py before running.
Outputs: clean/artists_clean.csv, results/cleaning_log.csv
"""

import os
import unicodedata
import pandas as pd

log = []  # how many rows each cleaning step changed
# Note: the Met is counted once per artwork mention, since duplicates are removed in the last step.

def record(step, count):
    log.append({"step": step, "rows_affected": int(count)})

# ---------- Load each museum and give the columns the same names ----------
met = pd.read_csv("data/MetObjects.csv", dtype=str, encoding="utf-8-sig").rename(columns={
    "Artist Display Name": "name", "Artist Nationality": "nationality", "Artist Gender": "gender",
    "Artist Begin Date": "birth_year", "Artist End Date": "death_year",
    "Artist Wikidata URL": "wikidata", "Artist ULAN URL": "ulan"})
moma = pd.read_csv("data/Artists.csv", dtype=str, encoding="utf-8-sig").rename(columns={
    "DisplayName": "name", "Nationality": "nationality", "Gender": "gender",
    "BeginDate": "birth_year", "EndDate": "death_year", "Wiki QID": "wikidata", "ULAN": "ulan"})
nga = pd.read_csv("data/constituents.csv", dtype=str).rename(columns={
    "forwarddisplayname": "name", "beginyear": "birth_year", "endyear": "death_year",
    "wikidataid": "wikidata", "ulanid": "ulan"})

FIELDS = ["name", "nationality", "gender", "birth_year", "death_year", "wikidata", "ulan"]

# Met: one row per artwork, with several artists in one cell ("A|B"). Split into one row per artist.
met = met[FIELDS].dropna(subset=["name"]).fillna("")
met = met.apply(lambda col: col.str.split("|")).explode(FIELDS)

# NGA: keep only individual artists (drop donors, companies, couples, funds). NGA has no gender column.
is_artist = (nga["artistofngaobject"] == "1") & (nga["constituenttype"] == "individual")
record("NGA non-artists removed (donors, companies, couples, funds)", (~is_artist).sum())
nga = nga[is_artist].copy()
nga["gender"] = None

met["museum"], moma["museum"], nga["museum"] = "Met", "MoMA", "NGA"
df = pd.concat([met, moma, nga])[["museum"] + FIELDS]
df[FIELDS] = df[FIELDS].apply(lambda col: col.str.strip()).replace("", None)

# ---------- Identifiers: keep just the ID; anything that isn't a real ID becomes blank ----------
for col, pattern in [("wikidata", r"(Q\d+)$"), ("ulan", r"(\d{9})$")]:
    had_value = df[col].notna()
    df[col] = df[col].str.extract(pattern, expand=False)
    record(f"Invalid {col} values blanked (e.g. '(not assigned)')", (had_value & df[col].isna()).sum())

# ---------- Dates: year only; 0 and 9999 mean unknown; impossible pairs blanked ----------
for col in ["birth_year", "death_year"]:
    df[col] = pd.to_numeric(df[col].str.extract(r"^(-?\d+)", expand=False))
    record(f"Placeholder {col} values blanked (0 or 9999)", df[col].isin([0, 9999]).sum())
    df[col] = df[col].replace([0, 9999], None)

bad_dates = (df["death_year"] < df["birth_year"]) | (df["death_year"] - df["birth_year"] > 110)
record("Impossible date pairs blanked (death before birth, or over 110 years)", bad_dates.sum())
df.loc[bad_dates, ["birth_year", "death_year"]] = None
df[["birth_year", "death_year"]] = df[["birth_year", "death_year"]].astype("Int64")

# ---------- Text: same wording across museums ----------
df["gender"] = df["gender"].str.lower()
record("'Nationality unknown' blanked", (df["nationality"] == "Nationality unknown").sum())
df["nationality"] = df["nationality"].replace("Nationality unknown", None)
record("Nationalities shortened to first part (e.g. 'American, born Hungary')",
       df["nationality"].str.contains(",", na=False).sum())
df["nationality"] = df["nationality"].str.split(",").str[0]

def simplify(name):  # "Rembrandt (Rembrandt van Rijn)" -> "rembrandt", "Édouard Manet" -> "edouard manet"
    name = unicodedata.normalize("NFKD", name.split("(")[0]).encode("ascii", "ignore").decode()
    return " ".join("".join(c if c.isalnum() else " " for c in name.lower()).split())

df["name_simple"] = df["name"].fillna("").apply(simplify)

# ---------- Remove records that aren't one identifiable artist, then duplicates ----------
unknown = df["name_simple"].str.contains(r"\b(?:anonymous|unknown|workshop|school|circle of|follower)\b")
blank = df["name_simple"] == ""
record("Anonymous, unknown, and workshop records removed", unknown.sum())
record("Records with no name removed", (blank & ~unknown).sum())
df = df[~unknown & ~blank]

# Same museum + same name + same birth and death years = duplicate. Sort so rows with IDs are kept.
before = len(df)
df = df.sort_values(["wikidata", "ulan"]).drop_duplicates(["museum", "name_simple", "birth_year", "death_year"])
record("Duplicate records removed (mostly the Met listing an artist once per artwork)", before - len(df))

# ---------- Save ----------
os.makedirs("clean", exist_ok=True)
os.makedirs("results", exist_ok=True)
df.to_csv("clean/artists_clean.csv", index=False)
pd.DataFrame(log).to_csv("results/cleaning_log.csv", index=False)

print(pd.DataFrame(log).to_string(index=False))
print(f"\nCleaned records: {len(df):,}")
print(df["museum"].value_counts().to_string())
