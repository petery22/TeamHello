# Linking Artist Records Across Three U.S. Museum Collections

## Contributors

-  Andy McCann
-  Rob Vieira
-  Peter Youn

## Summary

Three of the largest museums in the United States, the Metropolitan Museum of Art (Met), the Museum of Modern Art (MoMA), and the National Gallery of Art (NGA), all have their data openly available on GitHub. All three release it under a CC0 license, so anyone can reuse and combine it freely. Each museum describes its artists differently, including different identifier, date, and name formats. If someone wanted to combine these collections, they would have to figure out which records describe the same person. This project looks to see how well that can be done and what it shows about the three collections.

Our research questions were:
- How many artists appear in more than one of the three museums, and how many appear in all three?
- How well can artist records be matched across museums using Wikidata and ULAN identifiers, and how much does matching by name add in the case that the identifiers are missing?
- For artists held by more than one museum, how often do the museums disagree about birth year, death year, nationality, and gender?
- How complete are each museum’s artist records, and which museum has the best identifier coverage?

To answer these questions, we built a pipeline in four stages:
1. **Acquisition:** downloaded each museum’s artist data and verified it with SHA-256 checksums ([scripts/download_data.py](scripts/download_data.py)).
2. **Quality and cleaning:** assessed the data’s quality and cleaned it into a single table of 94,509 artist records: 62,571 from the Met, 15,949 from MoMA, and 15,989 from NGA ([scripts/clean_data.py](scripts/clean_data.py), [clean/artists_clean.csv](clean/artists_clean.csv)).
3. **Integration:** combined the museums in two rounds. First, the Met and MoMA, then NGA ([scripts/merge_data.py](scripts/merge_data.py)). Each round joined the records on ULAN and Wikidata IDs, linked the rest of the records by name and birth year using record linkage, and appended everything left unmatched. The full method is in [docs/integration.md](docs/integration.md).
4. **Analysis:** measured the overlap between museums and how often they disagree about shared artists ([scripts/analyze_data.py](scripts/analyze_data.py)).

**Findings:**
- **Overlap:** The integrated data ([clean/artists_merged.csv](clean/artists_merged.csv)) has 83,827 unique artists. Out of these, 8,984 (10.7%) are held by more than one museum, and 7,286 held by two while only 1,698 by all three. The Met and NGA share the most artists, which makes sense because of their shared focus on European and American art.
- **Identifier coverage:** NGA has the best coverage, with 65.6% of its artists having either a Wikidata or ULAN ID. MoMA has the worst, with only 20.4% ([results/completeness.csv](results/completeness.csv)). Because most artists don’t have an ID, identifiers alone were not enough. 31% of shared artists were found only through name matching.
- **Name matching accuracy:** When tested against artists with known Wikidata IDs, name matching was correct 99.3% of the time ([results/threshold_eval.csv](results/threshold_eval.csv)).
- **Disagreements:** The museums mostly agree about shared artists, except the Met and NGA when considering birth year (12.2% disagree) and death year (11.4%).

Overall, the three collections overlap less than we expected, and combining them relies on not only matching identifiers, but also names. Records from different museums can also disagree on basic facts such as dates, so people shouldn’t assume that a specific collection is correct.

## Data profile

This project uses three open datasets published by three major U.S. art museums: the Metropolitan Museum of Art (the Met), the Museum of Modern Art (MoMA), and the National Gallery of Art (NGA). Each museum publicly releases its collection data on GitHub for us to access. The main similarity among the three datasets is that they describe the people who created the works in each collection, so the artist is the natural unit for comparison. All three of the files were downloaded on November 19, 2026, and are verified with SHA-256 checksums by [scripts/download_data.py](scripts/download_data.py).  Because the museums update their files often, we chose to use these exact copies rather than the latest version so our results could be reproduced.

| | Met | MoMA | NGA |
|---|---|---|---|
| File | `MetObjects.csv` | `Artists.csv` | `constituents.csv` |
| Location in repository | `data/MetObjects.csv` (downloaded from [Box](https://uofi.box.com/s/qn3fcy0344l24yxtj5mz1u6pexfsx9lo) by the workflow) | [data/Artists.csv](data/Artists.csv) | [data/constituents.csv](data/constituents.csv) |
| Source | [metmuseum/openaccess](https://github.com/metmuseum/openaccess) | [MuseumofModernArt/collection](https://github.com/MuseumofModernArt/collection) | [NationalGalleryOfArt/opendata](https://github.com/NationalGalleryOfArt/opendata) |
| Size | 341 MB | 1.1 MB | 4.5 MB |
| Rows | 503,378 | 16,018 | 27,993 |
| Columns | 54 | 9 | 15 |
| One row per | Artwork | Artist | Person or organization linked to an artwork |
| License | CC0 | CC0 | CC0 |

The Met file is too large to store on GitHub, so we kept it in a public Box folder. Running [run_all.py](run_all.py) downloads it into `data/MetObjects.csv` automatically. The MoMA and NGA files are committed directly to the repository.

### Dataset 1: The Metropolitan Museum of Art

Structure: MetObjects.csv has one row for every object in the Met’s collection, which includes 503,378 objects across 19 different museum departments. The largest ones are Drawings and Prints, European Sculpture and Decorative Arts, Photographs, Asian Art, and Greek and Roman Art. Most of the 54 columns describe the object itself, for example, its title, date, medium, dimensions, and where it was made. However, nine columns describe the artist: Constituent ID, Artist Display Name, Artist Alpha Sort, Artist Nationality, Artist Begin Date, Artist End Date, Artist Gender, Artist ULAN URL, and Artist Wikidata URL.

Content: Most of the objects within the dataset name at least one artist. The rest are mostly ancient or anonymous works, such as Egyptian or Greek objects with no known creator. The collection spans thousands of years and many cultures as well. The most common nationalities for the art are American, French, British, Italian, and German.

Characteristics: Since each row is an object, the same artist appears once per work, so a separate artist table must be built before comparing the Met with the other museums. Objects with several artists, list them in one cell, using ‘|’ to separate. Also, Wikidata and ULAN IDs are stored as full web links rather than bare IDs. The gender column only records “Female,” leaving all other artists blank. The Met’s Constituent ID column is unusable due to the fact that IDs are run together for multi-artist objects and sometimes shared by different people. There are also things like placeholders; for example, some dates are represented as 9999.

### Dataset 2: The Museum of Modern Art

Structure: Artists.csv has one row per artist, with 16,018 total. There are 9 columns: ConstituentID, DisplayName, ArtistBio, Nationality, Gender, BeginDate, EndDate, Wiki QID, and ULAN. Since each ConstituentID appears only once, every row is a distinct record.

Content: MoMA focuses on modern and contemporary art from the late 1800s to today. Its artists are a lot more recent than those of the other two museums. American artists make up about a third of the collection, followed by German, French, British, Italian, and Japanese artists.

Characteristics: MoMA has the most complete gender information of the three museums with 10,163 artists recorded as male and 2,541 as female. There are some other values for gender as well. Other than that, though, there are some issues. It has the lowest identifier coverage, with only like 20% of artists having a Wikidata or ULAN ID. Unknown birth and death dates are recorded as 0 instead of being left blank, and some of the artists’ nationalities are recorded as unknown. Since many MoMA artists are still alive, there is a low share of death dates.

### Dataset 3: The National Gallery of Art

Structure: constituents.csv has 27,993 rows and 15 columns. This dataset is a little different as it lists every person or organization connected to an NGA object, not just the artists. The constituenttype column labels each record as an individual (23,789), corporation (3,079), couple (608), anonymous entry (310), or purchase fund (207). Some other columns include names in several forms (preferreddisplayname, forwarddisplayname, lastname), birth and death years, nationality, and Wikidata and ULAN identifiers.

Content: NGA’s collection focuses on European and American art. American artists are the largest group (7,444), followed by French, Italian, German, British, and Dutch artists. 

Characteristics: NGA has the best identifier coverage of all the datasets, with about 66% of artists having a Wikidata or ULAN ID. There is no gender column at all in this dataset. Also, for artists known only by when they worked, NGA recognizes a wide estimated range instead of the real birth and death years. Finally, NGA publishes an updated file every day, which is the most frequent of all the museums.

### How the Datasets Relate to Our Questions

Our questions ask how many artists appear in more than one museum, how well they can be matched, and where museums disagree about the same person. The three datasets fit these questions because all of them describe artists and share the same linkage fields:

- Wikidata and ULAN IDs appear in all three museums and serve as the main keys for matching artists.
- Names and birth and death years allow name-based matching for artists without an ID.
- Nationality, gender, and life dates can be compared to find where museums disagree.

The datasets also complement each other. The Met covers thousands of years of world art, MoMA covers modern and contemporary art, and NGA covers European and American art. As we mentioned before, NGA has the most identifiers, MoMA has the only usable gender data, and the Met has the most artists.

### Ethical and Legal Constraints

Licensing: All three datasets are released under CC0, so we were able to freely copy, combine, and share them, including storing them in both our repository and on Box. As each museum requests, we do not suggest that any museum supports or approves our project and we make sure to credit the datasets in our References. CC0 only covers data and not images, so our project does not use any.

Data is provided as is: All three museums state that their data may be incomplete or contain errors. Because of this, we assess data quality before drawing any conclusions and simply only report differences in the museums instead of assuming that one is correct.

Labels assigned by staff: Gender and nationality are recorded by the museum staff and not the artists themselves, so they may be inaccurate or simplified. Gender can be sensitive, and some artists are still alive; we only report it as overall counts. Also, comparisons are limited anyway since the Met records only “Female,” and NGA doesn’t even record gender.

Representation: All three collections focus on Western art and on documented artists. Artists without a recorded name are mostly missing from the data or were removed during cleaning, so our results reflect what these museums have recorded, not the full history of art.

A full description of every column in the data files created by this project is in the [data dictionary](docs/data_dictionary.md). Machine-readable metadata describing the project, in Schema.org format, is in [metadata.json](metadata.json).

## Data Quality

We assessed data quality at three points where all the figures below refer to. These three points are on the raw downloads ([scripts/assess_data.py](scripts/assess_data.py) → [results/completeness.csv](results/completeness.csv)), on the cleaned data before integration ([scripts/assess_quality.py](scripts/assess_quality.py) → [results/quality_report.csv](results/quality_report.csv), [results/consistency_report.csv](results/consistency_report.csv)), and on the merged table after integration ([scripts/assess_integration.py](scripts/assess_integration.py) → [results/integration_quality.csv](results/integration_quality.csv)).
 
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

NGA is the most complete out of the three sources and MoMA has the fewest identifiers. Gender can only be studied with MoMA because NGA has no gender field and the Met records only “Female”, which leaves every other artist blank. The low “Death year” figure from MoMA makes sense because many of the artists observed are still alive. In the raw data, some missing values were hidden, like MoMA writing 0 for unknown years, and the Met writes 9999 for companies still in business and "(not assigned)" for missing ULAN IDs. Counting these as missing lowered the Met's raw ULAN coverage from 35.1% to 26.2%. 

For accuracy, we found a few likely errors that decrease pre-integration accuracy.

- 3,114 Met artists (also 88 NGA artists and 1 MoMA artist) have a life span of exactly 100 years starting on a round century, which are perceived to be placeholder dates instead of real and accurate dates.
- 53 Met and 32 MoMA records have a "birth year" of 2010 or later. They are companies and labels, like Vaquera and Denim Tears, and the year recorded is when they were founded. This does not represent the accurate birth year of an artist.
- Some Wikidata IDs appear on records with different names (319 at the Met, 5 at MoMA, 14 at NGA). Most are the same person spelled two ways, like "Ami Huaud" versus "Amy Huaud", but some are wrong, like MoMA giving Dorothea Lange and Russell Lee the same ID.
- For artists known only by when they worked, NGA stores a wide estimate instead of real and accurate life dates. For example, "active 1827" is stored as 1747 to 1887.

For consistency, 6,145 artists already shared a Wikidata ID across museums. For these, the museums disagree on the simplified name for 19.0%, birth year for 11.9%, death year for 8.8%, and nationality for 7.3%. Many birth year differences are about five years apart for older artists, whose exact dates are uncertain. Format inconsistencies between the museums, such as full web links vs. bare IDs, full dates vs. years, and "American, born Hungary" vs. "American", were fixed during cleaning.

For timeliness, all three files were downloaded on November 19, 2026, and are verified with SHA-256 checksums in [scripts/download_data.py](scripts/download_data.py). We know the sources are actively maintained because NGA publishes a new export daily, and the Met and MoMA publish weekly. This means the data is fairly current but a later download will show more recent published additions, so the checksums pin our results to one snapshot. For data content timeliness, MoMA is the most current collection because 31.7% of its artists with a known birth year were born in 1950 or later, compared to 8.8% at NGA and 5.0% at the Met.

For integration feasibility, we know integration is feasible because all three museums record Wikidata and ULAN as the same two global identifiers, which share one format after cleaning. Also 6,145 artists already match exactly on Wikidata.

### Post-integration assessment

For completeness, integration fills gaps by combining the museums. NGA artists with a known gender increased from 0% to 17.1%, MoMA artists with a Wikidata ID increased from 20.3% to 29.2%, and NGA artists with a ULAN ID increased from 51.2% to 56.0%. 

For accuracy, every cleaned record appears in the merged table exactly once, with 62,571 Met, 15,949 MoMA, and 15,989 NGA records kept. Name matching was 99.3% precise at the chosen threshold of 0.9 and tested against artists whose Wikidata IDs confirm the answer ([results/threshold_eval.csv](results/threshold_eval.csv)). 47 matched pairs have very different names, but these are almost all real matches between a fictional name and a real name, like "Lewis Carroll" and "Charles Lutwidge Dodgson". 251 pairs have birth years more than 10 years apart. All of them were matched on an ID, and most of them are date disagreements between museums. However, a few are wrong IDs, like the Met's Yoshida Hiroshi being matched with his son, Toshi Yoshida. 366 Wikidata IDs also appear on more than one merged artist, so up to 395 artists may be counted twice under different spellings.

For consistency, the museums disagree on birth year for 9.6% of 8,856 compared, death year for 10.7% (7,352), nationality for 7.9% (8,839), and gender for 2.2% (510) for artists held by two or more museums. Pairwise rates are in [results/disagreements.csv](results/disagreements.csv). 

For timeliness, the merged table combines three snapshots taken on the same day, so no source is out of date relative to the others. 

We also know that integration succeeded because no records were lost or reused, name matches are 99.3% precise, matched artists agree on dates and nationality about 90% of the time, and merging measurably improved the completeness. The remaining errors are small and traceable to the source data, such as wrong IDs, recorded date differences, and about 0.5% potential duplicates.

## Data Cleaning

Cleaning is done by [scripts/clean_data.py](scripts/clean_data.py), which reads the three raw files and writes one combined table ([clean/artists_clean.csv](clean/artists_clean.csv)) with one row per artist per museum. The number of rows each step changed is saved in [results/cleaning_log.csv](results/cleaning_log.csv). The Met is counted once per artwork mentioned, since duplicates are removed in the final step. 

| Operation | Quality issue it addresses | Rows affected |
|---|---|---:|
| Renamed each museum's columns to one shared set of names | Consistency: the same field had different names in each file | — |
| Split Met cells listing several artists (`A\|B`) into one row per artist | Structure: the Met has one row per artwork, not per artist | — |
| Kept only NGA records for individuals who made an artwork | Accuracy: NGA also lists donors, companies, couples, and funds | 11,990 |
| Extracted the bare ID from Wikidata and ULAN values; blanked anything that is not a valid ID | Consistency (the Met stores full web links) and completeness (the Met's "(not assigned)" was counted as a value) | 48,037 |
| Kept only the year from dates | Consistency: some Met dates are full dates such as 1938-05-20 | — |
| Blanked years of 0 and 9999 | Completeness: placeholders for "unknown" were counted as real years | 37,241 |
| Blanked impossible date pairs (death before birth, or over 110 years apart) | Accuracy: errors and NGA's estimated active periods | 14,495 |
| Lowercased gender | Consistency: "Female" (Met) vs. "female" (MoMA) | — |
| Blanked "Nationality unknown"; kept the first part of nationalities with extra detail | Completeness and consistency: "American, born Hungary" vs. "American" | 20,531 |
| Added a simplified name (lowercase, no accents, punctuation, or text in parentheses) | Consistency: the same artist is written differently across museums ("Rembrandt (Rembrandt van Rijn)" becomes "rembrandt") | — |
| Removed anonymous, unknown, workshop, school, "circle of," and "follower" records, plus records with no name | Accuracy: these are not one identifiable person and cannot be matched | 17,052 |
| Removed duplicates: same museum, simplified name, birth year, and death year, keeping the record with IDs | Uniqueness: the Met lists an artist once per artwork (a search for "Rembrandt" returned 505 rows before this step and 4 after) | 399,655 |

After cleaning, there are 94,509 records: 62,571 Met, 15,949 MoMA, and 15,989 NGA. Two cleaning decisions answered open questions in our project plan. We removed workshops and unknown artists because they cannot be matched to a person in another museum, and we used Python so cleaning runs automatically as one step. 

We did not "correct" values where museums disagree, such as different birth years for the same artist, because we cannot tell which museum is right. Those differences are kept and reported as findings. Guessed date ranges, such as 1800 to 1900, and company founding years were also kept but flagged in the quality assessment, since removing them would hide how often they occur. Duplicates under different spellings of the same name were not merged during cleaning. This is the main source of the possible 0.5% double counting we discussed earlier.

## Findings

All results are produced by [scripts/merge_data.py](scripts/merge_data.py) and [scripts/analyze_data.py](scripts/analyze_data.py) from the integrated data in [clean/artists_merged.csv](clean/artists_merged.csv).

### Overlap

The 94,509 cleaned records belong to 83,827 distinct artists ([results/overlap.csv](results/overlap.csv)):

- **One museum:** 74,843 artists
- **Two museums:** 7,286 artists
- **All three museums:** 1,698 artists

The breakdown by museums is in [results/overlap_by_museum.csv](results/overlap_by_museum.csv). Of the artists held by more than one museum, 5,069 are shared only by the Met and NGA, 1,392 by the Met and MoMA, 825 by MoMA and NGA, and 1,698 shared by all three.

![Artists held by more than one museum](visualizations/overlap_by_museum.png)

The Met and NGA share more artists than any other pair, which fits their shared focus on European and American art. MoMA, with many modern and contemporary artists that don’t typically appear in older collections, shares the fewest. 

### Identifier vs. Name Matching

Of the 8,984 artists held by more than one museum, 6,191 were matched using only ULAN or Wikidata IDs. The other 2,793 (31%) required name matching ([results/match_method.csv](results/match_method.csv)). Without name matching, we would have missed almost a third of the overlap.

We are also confident that the name matching was accurate. We tested it on pairs of records whose Wikidata IDs were known ([results/threshold_eval.csv](results/threshold_eval.csv)). At the threshold we used (0.9), it was correct 99.3% of the time and found 92.9% of the true matches.

### Completeness and Identifier Coverage

NGA has the most complete artist records and the best identifier coverage. 65.6% of its artists have a Wikidata or ULAN ID, compared with 35.5% at the Met and 20.5% at MoMA ([results/quality_report.csv](results/quality_report.csv)). NGA also records nationality for 98.2% of its artists and birth year for 87.6%. MoMA is the only museum with usable gender data (79.7%), while the Met records only "Female" and NGA records no gender at all.

Integration helped fill some of these gaps. Once artists were matched, NGA artists with a known gender rose from 0% to 17.1%, and MoMA artists with a Wikidata ID rose from 20.3% to 29.2% ([results/integration_quality.csv](results/integration_quality.csv)). Combining the collections makes each museum's records more complete, not just larger.

### Disagreements Between Museums

For artists held by more than one museum, we compared each pair of museums wherever both had a value ([results/disagreements.csv](results/disagreements.csv)):

| Field | Met vs MoMA | Met vs NGA | MoMA vs NGA |
|---|---|---|---|
| Birth year | 1.5% | 12.2% | 2.4% |
| Death year | 3.6% | 11.4% | 5.1% |
| Nationality | 6.3% | 7.8% | 5.3% |
| Gender | 2.2% | - | - |

The Met and NGA disagree on dates much more often than any other pair. 812 of 6,658 shared artists disagree on birth year and 693 of 6,084 shared artists disagree on death year. Most of these are artists born before 1800, whose exact dates are uncertain, so the two museums recorded different estimates. Nationality disagreements are more even across pairs and often come from different naming conventions for the same place, such as “British” and “English.” Gender could only be compared between the Met and MoMA, as NGA had no gender data.

## Future Work

### Lessons Learned

The biggest thing we learned was that relying solely on identifiers wasn’t enough. At the beginning of the project, we expected that most of the artists would be able to be matched with each other using Wikidata and ULAN IDs. However, most artists don’t have either a Wikidata or a ULAN ID. Name matching ended up finding 31% of the shared artists, so if we did this again, we would plan for name matching to be one of the main methods rather than a backup.

Using exact birth year for name matches was a trade-off. It made sure that our matches were accurate (99.3% correct), but it also meant that artists whose birth years were different between museums were missed unless they were matched by ID. The Met and NGA disagreed on the birth year for 12.2% of their shared artists, suggesting that we probably missed some real matches due to that.

We also learned that checking the data by eye matters as much as running summary statistics. Several of our most important quality issues, like MoMA’s `0` years, the Met’s `9999` years and "(not assigned)" IDs, and the Met’s unusable Constituent IDs, only showed up when we looked at unusual values directly. At first, our completeness numbers counted these placeholders as real data, which made the museums look more complete than they actually were. 

We also learned about how often open data can change. The museums update their files regularly, so we had to keep a copy of our exact files on Box. Using those files and checksums is what makes our results reproducible. If not, someone running our workflow would get different results due to updated information.

### Potential Future Work

The first thing we would improve is the birth year rule. Allowing name matches where the birth year is off by a year or two and using death year as another potential check could help us find new matches that we missed in this project.

Our ID matching assumes that every ID in the datasets is correct, but that isn’t always true. For example, MoMA gives Dorothea Lange and Russell Lee the same Wikidata ID. A wrong ID could join two different people, which would then show up as a disagreement between museums since the records being compared are completely different people. Flagging ID matches where the names or dates are very different would catch these.

We could also remove the remaining duplicates. Up to 395 artists in our merged table may be counted twice because the same person is spelled two different ways within one museum, such as "Ami Huaud" and "Amy Huaud." Since many of these records share a Wikidata ID, grouping records by ID before integration would merge most of them and make our overlap counts more precise. 

We could also improve name handling. Names ending in “Jr.” or “Sr.” can break surname blocking. Finding a way to get their actual surname could increase the number of matches we get from name matching.

We could also standardize the nationality columns. Many of the nationality disagreements between the museums aren’t actually because they recorded the nationalities wrong, but because they used different names to indicate the same place, such as “British” and “English.” Standardizing these labels to a single one or mapping them to a shared list would help show the actual number of disagreements these museums have.

## Challenges

Our main challenges came from the data itself, from matching artists across museums and keeping the project reproducible.

Unreliable identifiers: The Met’s file has one row per artwork, so we first had to build an artist table from over 300,000 objects. The Met’s Constituent ID could not be used to tell artists apart, because IDs were run together when an artwork had several artists and the same ID was sometimes given to different people. Instead, we decided to identify Met artists by name and life dates instead. Some shared Wikidata IDs had errors as well, but since we could not fully fix these errors, we measured and reported them.

Hidden missing values: Each one of the museums has different ways of marking missing information. For example, MoMA uses 0 for unknown years, and the Met uses 9999 for companies still in business and “not assigned” for missing ULAN IDs. Our scripts first counted these as real values, which ended up making the data look way more complete than it actually was. We caught these by inspecting the unusual values.

Matching artists without identifiers: About two-thirds of artists have no Wikidata or ULAN ID, so many of the matches had to be made by names. The same person is usually different across museums while others also shared names. We decided to simplify names and started to match based on birth years. We tested it on artists with IDs that could confirm the answer. A threshold of 0.9 ended up giving 99.3% precision, but some matches were still missed, and about half of a percent of merged artists may still be counted twice.

Constantly Changing Data: NGA updates its file daily and the Met and MoMA update weekly, so a new download a few days later never matched our SHA-256 checksums. To make our results reproducible, we saved our November 19 copies (the original download date). Making the Box file downloadable by a script took a few tries, since we didn’t originally realize that the link was only available to U of I students. Instead, we changed it so anyone with the link could download and it ended up working.

Building the workflow: Our workflow had to be built from separate single-purpose scripts (such as [download_data.py](scripts/download_data.py), [clean_data.py](scripts/clean_data.py), [assess_quality.py](scripts/assess_quality.py), [merge_data.py](scripts/merge_data.py), and [analyze_data.py](scripts/analyze_data.py)). To do this, we had to split our original cleaning script, which originally also checked data quality, and split it into two different scripts. We also had to be careful when coordinating everyone’s work since people’s changes had to be combined without overwriting other members’ work. 

## Reproducing

These steps will rerun the full project from data acquisition to analysis on a new computer. The whole workflow should take around 5 minutes due to download time on the files. Things that are required to run the project include Python 3.11 or newer, Git, and a stable internet connection to download the files.

**1. Clone the repository and check out the final release:**

```bash
git clone https://github.com/petery22/TeamHello.git
cd TeamHello
git checkout final-project
```

**2. Create an environment and install the packages.**

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows (PowerShell):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

[requirements.txt](requirements.txt) lists the exact package versions we used. [pip_freeze.txt](pip_freeze.txt) records every package installed in our environment, including dependencies.

**3. Run the workflow:**

```bash
python run_all.py
```

[run_all.py](run_all.py) runs seven scripts in order and stops if any step fails. Below is a table explaining the process.

| Step | Script | What it does | Main outputs |
|---|---|---|---|
| 1 | [scripts/download_data.py](scripts/download_data.py) | Downloads the Met file from Box and verifies all three files with SHA-256 checksums | `data/MetObjects.csv` |
| 2 | [scripts/assess_data.py](scripts/assess_data.py) | Measures completeness of the raw data | [results/completeness.csv](results/completeness.csv) |
| 3 | [scripts/clean_data.py](scripts/clean_data.py) | Cleans, normalizes, and combines the three datasets | [clean/artists_clean.csv](clean/artists_clean.csv), [results/cleaning_log.csv](results/cleaning_log.csv) |
| 4 | [scripts/assess_quality.py](scripts/assess_quality.py) | Assesses data quality before integration | [results/quality_report.csv](results/quality_report.csv), [results/consistency_report.csv](results/consistency_report.csv) |
| 5 | [scripts/merge_data.py](scripts/merge_data.py) | Matches artists across the three museums | [clean/artists_merged.csv](clean/artists_merged.csv), [results/overlap.csv](results/overlap.csv), [results/threshold_eval.csv](results/threshold_eval.csv) |
| 6 | [scripts/assess_integration.py](scripts/assess_integration.py) | Assesses data quality after integration | [results/integration_quality.csv](results/integration_quality.csv) |
| 7 | [scripts/analyze_data.py](scripts/analyze_data.py) | Measures overlap and disagreements and creates the visualization | [results/match_method.csv](results/match_method.csv), [results/overlap_by_museum.csv](results/overlap_by_museum.csv), [results/disagreements.csv](results/disagreements.csv), [visualizations/overlap_by_museum.png](visualizations/overlap_by_museum.png) |

You can tell the run is successful if it prints "checksum OK" for all three files and ends with "Workflow complete."

For input data, MoMA ([data/Artists.csv](data/Artists.csv)) and NGA ([data/constituents.csv](data/constituents.csv)) are included in the repository. The Met (`MetObjects.csv`, 341 MB) is too large for GitHub and is stored on Box: [Met data on Box](https://uofi.box.com/s/qn3fcy0344l24yxtj5mz1u6pexfsx9lo). The first step listed above downloads it automatically to `data/MetObjects.csv`. For our specific project, all three files are the versions downloaded from the museums on November 19, 2026. The museums update their data very often, so the workflow uses these saved copies instead of the latest versions. If the automatic download fails, download `MetObjects.csv` from the Box link above, save it as `data/MetObjects.csv`, and run `python run_all.py` again.

If the workflow ran correctly, it reproduces 94,509 cleaned artist records (62,571 Met, 15,949 MoMA, 15,989 NGA), 83,827 artists after integration, and 1,698 artists held by all three museums. If a checksum does not match, the file is not the version from November 19th. Delete it from `data/` and run the workflow again. If the workflow stops at a step, the message names the script that failed. Each script can also be run on its own as long as the steps before it have been run. Also, if a "DtypeWarning" appears, it is harmless and does not affect the results.


## License
- **Code** (`run_all.py` and `scripts/`): [MIT License](LICENSE)
- **Data** (input data from the museums and the files in `clean/` and `results/`): [CC0 1.0](LICENSE-DATA.md)

## References

### Datasets

- National Gallery of Art. (2026). *National Gallery of Art Open Data Program* [Data set]. GitHub. Retrieved November 19, 2026, from https://github.com/NationalGalleryOfArt/opendata
- The Metropolitan Museum of Art. (2026). *The Metropolitan Museum of Art Open Access CSV* [Data set]. GitHub. Retrieved November 19, 2026, from https://github.com/metmuseum/openaccess
- The Museum of Modern Art. (2026). *The Museum of Modern Art (MoMA) Collection* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24967539. Retrieved November 19, 2026, from https://github.com/MuseumofModernArt/collection

### Identifier Sources

- Getty Research Institute. (n.d.). *Union List of Artist Names (ULAN)*. Retrieved December 9, 2026, from https://www.getty.edu/research/tools/vocabularies/ulan/
- Vrandečić, D., & Krötzsch, M. (2014). Wikidata: A free collaborative knowledgebase. *Communications of the ACM, 57*(10), 78–85. https://doi.org/10.1145/2629489

### Software

- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55
- Python Software Foundation. (2024). *Python* (Version 3.13) [Computer software]. https://www.python.org
- The pandas development team. (2025). *pandas* (Version 2.3.3) [Computer software]. https://pandas.pydata.org
- de Bruin, J. (2023). *Python Record Linkage Toolkit* (Version 0.16) [Computer software]. https://github.com/J535D165/recordlinkage
