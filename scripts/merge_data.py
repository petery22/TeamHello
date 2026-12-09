"""
Uses artists_clean.csv, run clean_data.py before running.
Outputs: artists_merged.csv, overlap.csv, threshold_eval.csv
"""

import pandas as pd
import recordlinkage as rl

NAME_THRESHOLD = 0.9

df = pd.read_csv("clean/artists_clean.csv", dtype={"wikidata": str, "ulan": str}).convert_dtypes() # Read IDs as text so ULANs aren't turned into numbers

df["surname"] = df["name_simple"].str.split().str[-1]

met_df = df[df["museum"] == "Met"].reset_index(drop=True)
moma_df = df[df["museum"] == "MoMA"].reset_index(drop=True)
nga_df = df[df["museum"] == "NGA"].reset_index(drop=True)

met_df["met_id"] = met_df.index
moma_df["moma_id"] = moma_df.index
nga_df["nga_id"] = nga_df.index

# Merge Met + MoMA first
met_ulan = met_df.dropna(subset=["ulan"]).drop_duplicates(subset="ulan")
moma_ulan = moma_df.dropna(subset=["ulan"]).drop_duplicates(subset="ulan")
joined_ulan = pd.merge(met_ulan, moma_ulan, on="ulan", how="inner", suffixes=["_met", "_moma"])

met_left = met_df[~met_df["met_id"].isin(joined_ulan["met_id"])]
moma_left = moma_df[~moma_df["moma_id"].isin(joined_ulan["moma_id"])]

met_wiki = met_left.dropna(subset=["wikidata"]).drop_duplicates(subset="wikidata")
moma_wiki = moma_left.dropna(subset=["wikidata"]).drop_duplicates(subset="wikidata")
joined_wiki = pd.merge(met_wiki, moma_wiki, on="wikidata", how="inner", suffixes=["_met", "_moma"])

met_unmatched = met_left[~met_left["met_id"].isin(joined_wiki["met_id"])]
moma_unmatched = moma_left[~moma_left["moma_id"].isin(joined_wiki["moma_id"])]

indexer = rl.Index()
indexer.block(["surname", "birth_year"])
pairs = indexer.index(met_unmatched, moma_unmatched)

compare = rl.Compare()
compare.string("name_simple", "name_simple", method="jarowinkler", threshold=NAME_THRESHOLD, label="name_sim")
features = compare.compute(pairs, met_unmatched, moma_unmatched)

candidates = features[features.sum(axis=1) == 1]

match_pairs = candidates.index.to_frame(index=False)
match_pairs.columns = ["met_id", "moma_id"]
match_pairs = match_pairs.drop_duplicates(subset="met_id").drop_duplicates(subset="moma_id")

linked = (match_pairs
          .merge(met_unmatched, on="met_id")
          .merge(moma_unmatched, on="moma_id", suffixes=["_met", "_moma"]))

met_append = met_unmatched[~met_unmatched["met_id"].isin(linked["met_id"])]
moma_append = moma_unmatched[~moma_unmatched["moma_id"].isin(linked["moma_id"])]

# Check that every Met and MoMA record was used only once
assert len(met_df) == len(joined_ulan) + len(joined_wiki) + len(linked) + len(met_append)
assert len(moma_df) == len(joined_ulan) + len(joined_wiki) + len(linked) + len(moma_append)

# Combine the Met + MoMA results into one table
joined_ulan["ulan_met"] = joined_ulan["ulan"]
joined_ulan["ulan_moma"] = joined_ulan["ulan"]
joined_wiki["wikidata_met"] = joined_wiki["wikidata"]
joined_wiki["wikidata_moma"] = joined_wiki["wikidata"]
met_append = met_append.add_suffix("_met").rename(columns={"met_id_met": "met_id"})
moma_append = moma_append.add_suffix("_moma").rename(columns={"moma_id_moma": "moma_id"})

joined_ulan["IntegrationMethod"] = "join"
joined_wiki["IntegrationMethod"] = "join"
linked["IntegrationMethod"] = "link"
met_append["IntegrationMethod"] = "append"
moma_append["IntegrationMethod"] = "append"

met_moma = pd.concat([joined_ulan, joined_wiki, linked, met_append, moma_append], ignore_index=True)
met_moma = met_moma.drop(columns=["ulan", "wikidata"])

met_moma["ulan"] = met_moma["ulan_moma"].fillna(met_moma["ulan_met"])
met_moma["wikidata"] = met_moma["wikidata_moma"].fillna(met_moma["wikidata_met"])
met_moma["name_simple"] = met_moma["name_simple_moma"].fillna(met_moma["name_simple_met"])
met_moma["surname"] = met_moma["surname_moma"].fillna(met_moma["surname_met"])
met_moma["birth_year"] = met_moma["birth_year_moma"].fillna(met_moma["birth_year_met"])

met_moma["mm_id"] = met_moma.index

# Merge NGA with the Met + MoMA results
nga = nga_df.add_suffix("_nga").rename(columns={"nga_id_nga": "nga_id"})

mm_ulan = met_moma.dropna(subset=["ulan"]).drop_duplicates(subset="ulan")
nga_ulan = nga.dropna(subset=["ulan_nga"]).drop_duplicates(subset="ulan_nga")
joined_ulan_nga = pd.merge(mm_ulan, nga_ulan, left_on="ulan", right_on="ulan_nga", how="inner")

mm_left = met_moma[~met_moma["mm_id"].isin(joined_ulan_nga["mm_id"])]
nga_left = nga[~nga["nga_id"].isin(joined_ulan_nga["nga_id"])]

mm_wiki = mm_left.dropna(subset=["wikidata"]).drop_duplicates(subset="wikidata")
nga_wiki = nga_left.dropna(subset=["wikidata_nga"]).drop_duplicates(subset="wikidata_nga")
joined_wiki_nga = pd.merge(mm_wiki, nga_wiki, left_on="wikidata", right_on="wikidata_nga", how="inner")

mm_unmatched = mm_left[~mm_left["mm_id"].isin(joined_wiki_nga["mm_id"])]
nga_unmatched = nga_left[~nga_left["nga_id"].isin(joined_wiki_nga["nga_id"])]

indexer = rl.Index()
indexer.block(left_on=["surname", "birth_year"], right_on=["surname_nga", "birth_year_nga"])
pairs = indexer.index(mm_unmatched, nga_unmatched)

compare = rl.Compare()
compare.string("name_simple", "name_simple_nga", method="jarowinkler", threshold=NAME_THRESHOLD, label="name_sim")
features = compare.compute(pairs, mm_unmatched, nga_unmatched)

candidates = features[features.sum(axis=1) == 1]

match_pairs = candidates.index.to_frame(index=False)
match_pairs.columns = ["mm_id", "nga_id"]
match_pairs = match_pairs.drop_duplicates(subset="mm_id").drop_duplicates(subset="nga_id")

linked_nga = match_pairs.merge(mm_unmatched, on="mm_id").merge(nga_unmatched, on="nga_id")

mm_append = mm_unmatched[~mm_unmatched["mm_id"].isin(linked_nga["mm_id"])].copy()
nga_append = nga_unmatched[~nga_unmatched["nga_id"].isin(linked_nga["nga_id"])].copy()
 
# Check that every Met/MoMA artist and NGA record was used only once
assert len(met_moma) == len(joined_ulan_nga) + len(joined_wiki_nga) + len(linked_nga) + len(mm_append)
assert len(nga) == len(joined_ulan_nga) + len(joined_wiki_nga) + len(linked_nga) + len(nga_append)

# Combine all the results into one table
joined_ulan_nga["IntegrationMethod_nga"] = "join"
joined_wiki_nga["IntegrationMethod_nga"] = "join"
linked_nga["IntegrationMethod_nga"] = "link"
mm_append["IntegrationMethod_nga"] = "append"
nga_append["IntegrationMethod_nga"] = "append"

artists = pd.concat([joined_ulan_nga, joined_wiki_nga, linked_nga, mm_append, nga_append], ignore_index=True)

artists = artists.rename(columns={"IntegrationMethod": "IntegrationMethod_met_moma"})

artists = artists.drop(columns=["mm_id", "ulan", "wikidata", "name_simple", "surname", "birth_year",
                                "surname_met", "surname_moma", "surname_nga"])
artists["artist_id"] = artists.index

# Number of museums each artist appears in
artists["museums"] = artists[["name_met", "name_moma", "name_nga"]].notna().sum(axis=1)

artists.to_csv("clean/artists_merged.csv", index=False)

overlap = artists["museums"].value_counts().sort_index()
overlap.index.name = "number_of_museums"
overlap.name = "artists"
overlap.to_csv("results/overlap.csv")
print(f"\nArtists: {len(artists):,}")
print(overlap.to_string())

# Threshold test for name-matching (vs Wikidata)
indexer = rl.Index()
indexer.block("ulan")
indexer.block("wikidata")
indexer.block(["surname", "birth_year"])
test_pairs = indexer.index(df)

# Keep only pairs from different museums
# get_level_values(0) and (1) give the first and second records of each pair
museum = df["museum"]
test_pairs = test_pairs[museum[test_pairs.get_level_values(0)].values
                        != museum[test_pairs.get_level_values(1)].values]

compare = rl.Compare()
compare.exact("wikidata", "wikidata", label="same_wikidata")
compare.string("name_simple", "name_simple", method="jarowinkler", label="name_sim")
compare.exact("birth_year", "birth_year", label="same_birth")
test_features = compare.compute(test_pairs, df)

has_wiki = df["wikidata"].notna()
labeled = test_features[has_wiki[test_features.index.get_level_values(0)].values
                        & has_wiki[test_features.index.get_level_values(1)].values
                        & (test_features["same_birth"] == 1)]

# Threshold testing for name matching vs Wikidata
# Threshold value of 0.9 ties 0.95 for highest precision (0.993), but finds has a higher recall (0.929 vs 0.886)
# Higher recall = more true matches found, but lower precision = more false matches; we chose to prioritze fewer false matches rather than more true matches
rows = []
true_matches = (labeled["same_wikidata"] == 1).sum()
for t in [0.80, 0.85, 0.90, 0.95]:
    predicted = labeled[labeled["name_sim"] >= t]
    correct = (predicted["same_wikidata"] == 1).sum()
    rows.append({"threshold": t,
                 "precision": round(correct / len(predicted), 3),
                 "recall": round(correct / true_matches, 3)})
threshold_eval = pd.DataFrame(rows)
threshold_eval.to_csv("results/threshold_eval.csv", index=False)
print(threshold_eval.to_string(index=False))