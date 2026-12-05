"""
Uses artists_merged.csv, run merge_data.py before running.
Outputs: overlap_by_museum.csv, match_method.csv, disagreements.csv, overlap_by_museum.png
"""

import matplotlib.pyplot as plt
import pandas as pd

artists = pd.read_csv("clean/artists_merged.csv").convert_dtypes()

shared = artists[artists["museums"] > 1]

in_met = artists["name_met"].notna()
in_moma = artists["name_moma"].notna()
in_nga = artists["name_nga"].notna()

overlap_by_museum = pd.DataFrame({
    "museums": ["Met only", "MoMA only", "NGA only", "Met + MoMA", "Met + NGA", "MoMA + NGA", "Met + MoMA + NGA"],
    "artists": [(in_met & ~in_moma & ~in_nga).sum(),
                (~in_met & in_moma & ~in_nga).sum(),
                (~in_met & ~in_moma & in_nga).sum(),
                (in_met & in_moma & ~in_nga).sum(),
                (in_met & ~in_moma & in_nga).sum(),
                (~in_met & in_moma & in_nga).sum(),
                (in_met & in_moma & in_nga).sum()]})
overlap_by_museum.to_csv("results/overlap_by_museum.csv", index=False)
print(overlap_by_museum.to_string(index=False))

used_name = shared["IntegrationMethod_met_moma"].isin(["link"]) | shared["IntegrationMethod_nga"].isin(["link"])

match_method = pd.DataFrame({
    "match_method": ["ID only", "Name matching"],
    "artists": [len(shared) - used_name.sum(), used_name.sum()]})
match_method.to_csv("results/match_method.csv", index=False)
print(match_method.to_string(index=False))

def compare(field, col_a, col_b):
    both = shared.dropna(subset=[col_a, col_b])
    disagree = (both[col_a] != both[col_b]).sum()
    return {"field": field,
            "museums": col_a + " vs " + col_b,
            "artists_compared": len(both),
            "artists_disagree": disagree,
            "pct_disagree": round(disagree / len(both) * 100, 1)}

disagreements = pd.DataFrame([
    compare("birth_year", "birth_year_met", "birth_year_moma"),
    compare("birth_year", "birth_year_met", "birth_year_nga"),
    compare("birth_year", "birth_year_moma", "birth_year_nga"),
    compare("death_year", "death_year_met", "death_year_moma"),
    compare("death_year", "death_year_met", "death_year_nga"),
    compare("death_year", "death_year_moma", "death_year_nga"),
    compare("nationality", "nationality_met", "nationality_moma"),
    compare("nationality", "nationality_met", "nationality_nga"),
    compare("nationality", "nationality_moma", "nationality_nga"),
    compare("gender", "gender_met", "gender_moma")])
disagreements.to_csv("results/disagreements.csv", index=False)
print(disagreements.to_string(index=False))

shared_combos = overlap_by_museum.iloc[3:]
plt.barh(shared_combos["museums"], shared_combos["artists"])
plt.title("Artists held by more than one museum")
plt.xlabel("Artists")
plt.tight_layout()
plt.savefig("visualizations/overlap_by_museum.png")