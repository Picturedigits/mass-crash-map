# Boston Core: De-duplicated Crash Dataset

Combines MassDOT crash records with each city's local crash source (Boston Vision Zero, Cambridge Police, Somerville Police) into one table per city, **without double counting crashes that appear in both sources**, then stacks the three city tables into one final dataset, `boston_core.csv`. Covers crashes from 2021-01-01 onward.

**Quick start:** `pip install -r requirements.txt` then `python run_pipeline.py` runs the whole pipeline, rebuilds `boston_core.csv` and refreshes the main charts (section 5). It also updates automatically on the 1st of every month through GitHub Actions.

## 0. Client questions and answers

Answers to the questions in the Fall 2026 Project Description (BCU Labs). All counts are **raw crash counts, not rates**, because there is no reliable walk/bike/car volume data to normalize by. They cover 2021-01-01 to 2026-12-08, and 2026 is a partial year in the local sources (they end between 2026-09-30 and 2026-10-28).

**Priority questions**

* **P1. How do we remove likely duplicates between MassDOT and Boston Vision Zero (BVZ)?**
  
Each plausible pair (within 12 hours and 1,000 m, or sharing the same street or corner) gets a match score from time gap, distance and street-name agreement. The model learns what a coincidence looks like by shifting MassDOT by 1 to 8 whole weeks. Pairs with `p_match >= 0.85` are kept one-to-one, and the MassDOT record is kept (section 6). 6,911 of 20,279 BVZ crashes match MassDOT. The client's 100 m / 6 h rule would have missed 15.5% of the pairs we accept.
* **P2. How do we test on a sample first?**

`confidence_score/confidence_score.ipynb` tests every function on synthetic data with known answers (1,167 true duplicates). Our method reaches precision 0.999 and recall 0.82, against 0.815 and 0.886 for the 100 m / 6 h rule.
* **P3. How do we clean and geocode Cambridge police data and de-duplicate it?**

`cambridge_clean_geocode.ipynb` splits the portal's `location` field into lat/lng and address text, fixes street names, and places crashes with MassGIS address points, the Census geocoder and OpenStreetMap intersections. 96.0% of the 8,886 crashes end up with coordinates (the portal had them for only 56%). 6,956 (78.3%) match MassDOT.
* **P3a. Somerville?**

Same steps, and its data is cleaner: the portal gives a point for all but one crash, and our own points agree with it (median 4 m). 2,147 of 2,301 crashes (93.3%) match MassDOT.
* **P4. How can we create charts that update when the script runs?**

`Boston core data visualization/boston_core_visualization.ipynb` rebuilds the trend charts, neighborhood summary and interactive map every time the pipeline runs (step 5 of section 5).
* **P5. How can we automate running the Python scripts on a monthly basis?**

Implemented with GitHub Actions: `.github/workflows/boston_core_monthly.yml` runs `run_pipeline.py --download` on the 1st of every month and opens a pull request into `dev` for review (section 5).

**Supporting questions**

* **S1. How have crashes changed over time? Where are improvements most needed?**

Total crashes rose from 9,335 in 2021 to a peak of 10,872 in 2023, then fell to 10,178 in 2025. Pedestrian crashes peaked in 2025 (848) and cyclist crashes in 2024 (716). By raw count the top districts are Dorchester (9,335), Roxbury (3,960), Somerville (3,610), Mattapan (3,513) and Downtown (3,141); the densest per km² are Downtown, Chinatown and West End. These counts include interstate crashes.

* **S2. Are there areas with more fatalities or injuries?**

Boston has 129 fatal and 9,138 injury crashes, Cambridge 13 and 2,207, Somerville 3 and 1,159. BVZ does not record injuries, so Boston's injury count is a lower bound.

**MassDOT vs Boston Vision Zero discrepancy**

* 65.9% of BVZ crashes (13,368 of 20,279) have no MassDOT match, and 78.9% of MassDOT's Boston crashes have no BVZ match. Only 6,911 crashes are in both.
* It is concentrated in vulnerable road users: 66.6% of Boston cyclist crashes and 63.4% of pedestrian crashes appear only in BVZ, against 28.9% of all Boston crashes. Fatal crashes are almost all in MassDOT (only 8 of 129 are BVZ-only).
* The BVZ-only share was 78.0% in 2021 and has stayed at about 60-64% since 2022. It is highest in Roxbury (51.2%), Roslindale (49.7%), Mission Hill (44.9%) and Hyde Park (42.7%).
* As agreed with the client, we document the extent and leave the causes to Jack and the Vision Zero staff. Our test finds about 82% of real duplicates, so these local-only counts are an upper bound.

## 1. What this produces

| City | Local source | Output file |
|---|---|---|
| Boston | Boston Vision Zero (BVZ) | `confidence_score/data/bvz_massdot_merged.csv` |
| Cambridge | Cambridge Police crash log | `confidence_score/data/cambridge_massdot_merged.csv` |
| Somerville | Somerville Police crash log | `confidence_score/data/somerville_massdot_merged.csv` |
| **All three** | The three city files above, stacked | **`confidence_score/data/boston_core.csv`** (final dataset) | 

Each city file = every MassDOT crash for that city + the local crashes MassDOT does **not** already have. Crashes found in both sources are kept once, as the MassDOT record, with missing information filled in from the local record. `boston-core.ipynb` stacks the three city files into `boston_core.csv`.

**In the mass-crash-map repo:** when this folder sits at `mass-crash-map/data/boston_core/`, `boston-core.ipynb` also writes a copy of the final dataset to `mass-crash-map/data/boston-core.csv`, the file the map loads for the `boston-core` region (the map reads `./data/<region>.csv`). Anywhere else, such as this repo, it skips the copy.

## 2. Folder map

```
boston-core/
├── massdot/                  MassDOT statewide crash data
│   ├── massdot_clean_geocode.ipynb
│   └── data/raw/ , data/clean/
├── bvz/                      Boston Vision Zero
│   ├── bvz_clean_geocode.ipynb
│   ├── data/raw/ , data/clean/
│   └── data visualization/   BVZ vs MassDOT maps by police district (boston_crash_maps.ipynb + PNGs, interactive map)
├── somerville/               Somerville Police
│   ├── somerville_clean_geocode.ipynb
│   └── data/raw/ , data/clean/
├── cambridge quarterly/      Cambridge Police
│   ├── cambridge_clean_geocode.ipynb
│   └── data/raw/ , data/clean/
├── confidence_score/         duplicate detection + final merge
│   ├── <city>_massdot_geocoded_confidence.ipynb   (finds duplicates)
│   ├── <city>_massdot_merged.ipynb                (builds each city's table)
│   ├── boston-core.ipynb                          (stacks the three city tables)
│   ├── confidence_score.ipynb                     (explains and tests the matching method; not run by the pipeline)
│   └── data/                                      matches + merged CSVs + boston_core.csv
├── Boston core data visualization/   charts and maps of the final dataset
│   ├── boston_core_visualization.ipynb            headline numbers, trends, neighborhood maps (pipeline step 5)
│   ├── 01_headline.png ... 08_top_neighborhoods.png
│   ├── interactive_map.html                       zoomable map of all crashes
│   ├── big_picture_numbers.csv , neighborhood_summary.csv
│   └── demo_day/                                  Demo Day material
│       ├── BCU_Demo_Day_Poster.pptx               final ePoster (40.97 x 23.04 in, Boston police vs EMS, 2021-2025)
│       ├── poster_assets/                         logos, QR code and the map animation (map_video.mp4) used in the poster
│       ├── demo_day_visuals.ipynb                 extra charts: overlap, bike/ped gaps, night deaths, matching quality
│       └── figures/                               the chart PNGs from demo_day_visuals.ipynb
├── mass_crash_map_setup/     moving the pipeline into the mass-crash-map repo: SETUP.md + its version of the workflow
├── run_pipeline.py           runs every pipeline notebook in order and checks the result
└── requirements.txt          packages for the pipeline and the charts
```

The visualization notebooks read the pipeline's output (`confidence_score/data/`). `boston_core_visualization.ipynb` is rerun by `run_pipeline.py` (step 5) and the monthly GitHub Action, so its PNGs, CSVs and `interactive_map.html` follow the data. It groups crashes as Pedestrian, Cyclist, Other vulnerable user or Motor vehicle only. The other two are run by hand: the BVZ police-district maps (`bvz/data visualization/`) and the Demo Day charts, whose numbers, like the poster's, are fixed at the data used for Demo Day (Boston, 2021-2025). They still group crashes as Pedestrian, Cyclist or Vehicle only, so crashes flagged only `other` count as Vehicle only there.

## 3. Data sources and locations

| Dataset | Raw file | Cleaned / geocoded file |
|---|---|---|
| MassDOT (statewide) | `massdot/data/raw/massdot_crashes_raw.csv` | `massdot/data/clean/massdot_crashes_geocoded.csv` |
| Boston Vision Zero | `bvz/data/raw/bvz_crashes_raw.csv` (crash records), `bvz/data/raw/bvz_fatalities_raw.csv` (fatality records) | `bvz/data/clean/bvz_crashes_geocoded.csv`, `bvz/data/clean/bvz_fatalities.csv` (each fatality linked to its crash record) |
| Somerville Police | `somerville/data/raw/somerville_crashes_raw.csv` | `somerville/data/clean/somerville_crashes_geocoded.csv` |
| Cambridge Police | `cambridge quarterly/data/raw/cambridge_crashes_2021_onward.csv` | `cambridge quarterly/data/clean/cambridge_crashes_geocoded.csv` |

Final outputs and the duplicate-match files are in `confidence_score/data/`:
`<city>_massdot_geocoded_matches.csv`, `<city>_massdot_merged.csv`, and the final combined dataset **`boston_core.csv`**. `<city>_massdot_unmatchable.csv` lists the MassDOT crashes left out of matching (section 8).


## 4. Run order

For each city, run in this order, then run `boston-core.ipynb` once all three cities are done:

```
massdot/massdot_clean_geocode.ipynb                      (once, covers all cities)
        ↓
<source>/<source>_clean_geocode.ipynb                    (bvz, somerville, or cambridge)
        ↓
confidence_score/<city>_massdot_geocoded_confidence.ipynb
        ↓
confidence_score/<city>_massdot_merged.ipynb
        ↓   (after all three cities)
confidence_score/boston-core.ipynb                       (final dataset: boston_core.csv)
```

| Step | Reads | Writes |
|---|---|---|
| `massdot_clean_geocode` | MassDOT raw pull | `massdot_crashes_geocoded.csv` |
| `<source>_clean_geocode` | local source raw data | `<source>_crashes_geocoded.csv` |
| `<city>_massdot_geocoded_confidence` | both geocoded files | `data/<city>_massdot_geocoded_matches.csv`, `data/<city>_massdot_unmatchable.csv` |
| `<city>_massdot_merged` | both sources + the matches file | `data/<city>_massdot_merged.csv` |
| `Boston-core` | the three `data/<city>_massdot_merged.csv` files | `data/boston_core.csv` (plus `mass-crash-map/data/boston-core.csv` when inside that repo, section 1) |
| `boston_core_visualization` (optional, charts) | `data/boston_core.csv` | PNGs, CSVs and `interactive_map.html` in `Boston core data visualization/` | 

**Re-run the whole chain after any data refresh.** The matches file stores crash ids, and ids only mean something for the exact files it was built from:

* **Cambridge** has no crash number, so its `id` is the **row number** in `cambridge_crashes_geocoded.csv` (newest crash first). Any new download shifts every row.

The merged notebooks protect against this. Before dropping anything they check that every matched id still points at a crash with the same time as recorded in the matches file, and they stop with an error if not. They also print a WARNING if the matches file is older than the files it was built from, which means crashes added since were not matched.

After re-running any city, re-run `boston-core.ipynb` too, so `boston_core.csv` is not built from an old city file.

## 5. Automated pipeline

The whole process above runs with one command, and runs by itself once a month.

```
                    run_pipeline.py  (the notebooks within a step run in parallel)

Step 1  clean + geocode     massdot | somerville | cambridge quarterly | bvz   *_clean_geocode.ipynb
            ↓               raw files → *_crashes_geocoded.csv
Step 2  confidence score    somerville | cambridge | bvz                      *_massdot_geocoded_confidence.ipynb
            ↓               → confidence_score/data/*_massdot_geocoded_matches.csv
Step 3  merge into MassDOT  somerville | cambridge | bvz                      *_massdot_merged.ipynb
            ↓               → confidence_score/data/*_massdot_merged.csv
Step 4  combine             boston-core.ipynb                                 → confidence_score/data/boston_core.csv
            ↓
Checks  columns, no duplicate crashes, row counts add up, no file shrank > 5%  → summary.md
            ↓               (only if the checks pass)
Step 5  charts              boston_core_visualization.ipynb                   → Boston core data visualization/*.png, *.csv, interactive_map.html
```

**Step 5 (charts) can't block the data.** It runs only after the checks pass, and if it fails (it downloads neighborhood boundaries and basemap tiles, which can be briefly unavailable) the run still succeeds and the summary says the charts weren't updated. The maps notebook in `bvz/data visualization/` and the Demo Day charts are **not** part of the pipeline; run them by hand if you want them updated.

### Run it yourself

From `boston-core/`:

```bash
pip install -r requirements.txt
python run_pipeline.py                # rerun everything on the saved raw files
python run_pipeline.py --download     # pull fresh data from all four portals first
python run_pipeline.py --from 2       # skip cleaning/geocoding: rerun matching, merging and boston_core.csv
```

| Option | What it does |
|---|---|
| `--download` | Fresh data from the portals. Without it, the clean/geocode notebooks run with `DOWNLOAD = False` and reuse `data/raw/`. |
| `--from N` | Start at step N (1-4), reusing the files earlier steps already wrote. Step 5 (charts) runs after any start. |
| `--max-shrink 0.05` | Fail if any main file loses more than this share of its rows (default 5%), which usually means a portal returned incomplete data. |
| `--log-dir DIR` | Where the executed notebooks and `summary.md` go (default `pipeline_runs/<timestamp>/`, ignored by git). |
| `--summary FILE` | Also write the Markdown summary to this file. |
| `--no-charts` | Skip step 5 (the charts). |

* **The notebooks are not changed.** Each one runs from a copy; the executed copy (with all its output) is saved to the log folder, so a failure can be traced to the exact cell.
* **Checks at the end:** `boston_core.csv` has the 13 expected columns, no duplicate `source` + `id`, and as many rows as the three merged files added together; each merged file holds only its own city and sources; no main file shrank by more than 5%. If any check fails, the script exits with an error.
* **Summary:** rows per source in `boston_core.csv`, per city, the MassDOT crashes with no coordinates in `boston_core.csv` and the ones left out of matching (no usable point and no street names; section 8), before/after row counts for every main file, and whether the charts were updated, printed and saved as `summary.md`.
* With the saved MassGIS, OpenStreetMap and geocoder caches, a full run takes a few minutes.

### Monthly automatic update (GitHub Actions)

`.github/workflows/boston_core_monthly.yml` runs `run_pipeline.py --download` at **06:00 UTC on the 1st of every month**, starting from `dev`, and opens a pull request into `dev` titled *Monthly boston-core crash data update YYYY-MM*. The PR description is the run's summary. **Review the counts before merging**; nothing is merged automatically.

| | Files |
|---|---|
| **Committed by the PR (main files)** | the four raw files plus `bvz_fatalities_raw.csv`, the four `*_crashes_geocoded.csv` files plus `bvz_fatalities.csv`, the three `*_massdot_geocoded_matches.csv` files, the three `*_massdot_merged.csv` files, and `boston_core.csv`; plus the charts: the PNGs, `big_picture_numbers.csv` and `neighborhood_summary.csv` in `Boston core data visualization/` |
| **Attached to the run as a download (kept 90 days), not committed** | the executed notebooks and `summary.md`, `*_crashes_clean.csv`, `*_crashes_not_geocoded.csv`, `*_coordinate_disagreements.csv`, `*_street_name_fixes.csv`, `*_massdot_unmatchable.csv`, and `interactive_map.html` (about 13 MB, so it isn't committed every month) |

The copies of the non-committed files in the repo are from the last time someone committed them by hand. The list of main files is in two places that must match: `MAIN_FILES` in `run_pipeline.py` and `add-paths` in the workflow (`add-paths` also lists the chart files, which `MAIN_FILES` doesn't, because they have no row counts to check).

* **If something fails,** no PR is opened, the run shows as failed in the Actions tab, and GitHub emails the person who last changed the schedule. The run's download still has the executed notebooks to see what went wrong.
* **Moving it to another repo:** `mass_crash_map_setup/SETUP.md` explains how to set this up in the mass-crash-map repo, with a ready-made version of the workflow.
* **Run it by hand** from the Actions tab: *Boston-core monthly crash data update → Run workflow*. Untick "Download fresh data" to rerun on the saved raw files.
* **Setup (once):**
  * Scheduled runs only start after the workflow file is on `main`; manual runs work before that.
  * *Settings → Actions → General → Workflow permissions*: *Read and write permissions*, with *Allow GitHub Actions to create and approve pull requests* ticked (may need a repo admin).
  * Optional: a `SOCRATA_APP_TOKEN` repository secret (free from data.cambridgema.gov) to avoid Cambridge portal rate limits.

## 6. How duplicates are found

Each confidence notebook scores every plausible pair (one local crash, one MassDOT crash):

1. **Candidate pairs:** within 12 hours and 1,000 m. With street names enabled, pairs within 12 hours that share the same corner or street set are also kept, even if far apart or missing a point.
2. **Features for each pair:** time gap, distance, and `street_match` (0 no common street, 1 share a street, 2 same corner / street set, 3 same house number on a shared street).
3. **Distance** is the closest of the four combinations of each crash's *original* point and *our own* geocoded point (MassGIS address points / OpenStreetMap intersections).
4. **Learning what a coincidence looks like:** MassDOT is shifted by 1 to 8 whole weeks and candidate pairs are built again. These pairs can only be coincidences. Real pairs are labelled 1 and shifted pairs 0; the 8 shifts together weigh as much as one real copy (each shifted pair has weight 1/8).
5. **Model:** gradient-boosted trees (`HistGradientBoostingClassifier`, depth 3, 150 iterations) with monotonic constraints: a larger time gap or distance can never raise the score and better street agreement can never lower it.
6. **Score:** `p_match = 1 - (1 - p_real) / p_real`, the share of pairs like this one that are not coincidences.
7. **Decision:** pairs with `p_match >= 0.85` are kept **one-to-one**, best score first, each crash used at most once.

Each notebook fits the model three ways (original points only, closest of all points, all points + street names) to show what each change does. The third version is the one saved.

## 7. Final table schema

`source, id, muni, date, severity, time, police, cyclist, pedestrian, other, lat, lng, interstate`

The three city files and `boston_core.csv` all use this schema, so `boston_core.csv` is the three city files stacked with no column changes.

| Column | Values |
|---|---|
| `source` | `MassDOT`, `Boston Vision Zero`, `Cambridge`, `Somerville` |
| `id` | MassDOT `CRASH_NUMB`; BVZ `_id` (9,000,000 + the fatality's id for BVZ fatalities with no crash record); Somerville crash number; Cambridge row id |
| `date` | `01/31/2025` |
| `time` | `2:22 AM` |
| `severity` | `1` any fatal injury, `2` any injury, blank = property damage only or unknown (BVZ rows: `1` if in the BVZ fatality records, otherwise blank) |
| `police` | `Local`, `State`, `MBTA`, `Campus`, or blank |
| `cyclist`, `pedestrian`, `other`, `interstate` | `1` or blank |
| `lat`, `lng` | crash point; blank if no usable point |

MassDOT's `cyclist`, `pedestrian` and `other` follow the Spring 2026 BU team's rules ([mass-crash-map `boston-metro-cleaner.ipynb`](https://github.com/Picturedigits/mass-crash-map/blob/main/data/boston-metro-cleaner.ipynb), "Standardizing Different Types of Vulnerable Roadway Users"). They check both `NON_MTRST_TYPE_CL` (Non-Motorist Type) and `MOST_HRMFL_EVT_CL` (Most Harmful Event), because the two don't always agree:

* `pedestrian`: Non-Motorist Type has Pedestrian, Wheelchair, Electric Personal Assistive Mobility Device, Responder or Worker, or Most Harmful Event has Pedestrian.
* `cyclist`: Non-Motorist Type has Bicyclist, Cyclist, Skater, Skateboarder, Tricyclist, Non-Motorized Scooter Rider or Micromobility, or Most Harmful Event has Cyclist; but not if either column has "Motorized" (e-bikes, motorized scooters).
* `other`: Non-Motorist Type has Other, Motorized Bicyclist, Motorized Scooter Rider, Passenger, Farm or Unknown, or Most Harmful Event has Other Vulnerable or moped. Vulnerable users at higher speeds or outside the two groups above.

The three groups are not exclusive: a crash with a pedestrian and a moped rider is `1` in both. Matching the Spring rules exactly, "Motorized" also matches "Non-Motorized", so a non-motorized scooter rider counts as `other`, not `cyclist`. For the local sources, `other` comes from Somerville's `nonmotoristother`; BVZ doesn't record it and the geocoded Cambridge file doesn't carry it, so it is blank for their own rows.

**BVZ fatality records.** Analyze Boston publishes BVZ fatalities as a separate dataset (*Vision Zero Fatality Records*) with its own ids. `bvz_clean_geocode.ipynb` links each fatality to the nearest BVZ crash record within 60 minutes and 300 m (linked pairs are almost always the same spot, 1-3 minutes apart) and marks that crash as fatal. About 30% of fatalities since 2021 have no crash record; they are added as BVZ crashes of their own (id = 9,000,000 + the fatality's id), so they are geocoded and matched to MassDOT like every other crash. The links are saved in `bvz/data/clean/bvz_fatalities.csv`.

For a crash found in both sources: the MassDOT row is kept; severity is the more severe of the two sources; cyclist, pedestrian and other are `1` if either source says so; blank coordinates are filled from our geocoded point, then from the matched local record's point (existing points are never replaced).

## 8. Known limitations

* **Local-only rows are missing some fields:** BVZ records fatalities but not injuries (so its `severity` is `1` or blank) and has no police type; interstate is blank for all local-only rows; `other` is blank for BVZ and Cambridge rows.
* **Some crashes cannot be matched:** crashes with no time, or with no point (neither the source's nor ours) and no street names. MassDOT crashes like this are listed in `confidence_score/data/<city>_massdot_unmatchable.csv` and counted in the pipeline summary. They are not lost: they stay in the final dataset as MassDOT-only crashes, but if one is really the same crash as a local record, both copies are kept.
* **Matches are only as current as the last run** of the confidence notebook (see the run-order warnings).
* **Counts change with every refresh.** Row counts printed by the notebooks are the source of truth, so none are recorded here.

## 9. Reproducing the work

* Python 3.11+ with the packages in `requirements.txt` (`pip install -r requirements.txt`).
* All four sources are downloaded from their public portals, the geocoding uses the Census geocoder, and the charts download neighborhood boundaries and basemap tiles; these need network access. No API keys are required.
* Either run `python run_pipeline.py` (see section 5), or run the notebooks top to bottom in the order above; each prints its checks (counts, id checks, warnings) as it goes.
