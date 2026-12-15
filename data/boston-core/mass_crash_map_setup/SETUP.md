# Setting up the boston-core pipeline in mass-crash-map

This guide moves the boston-core pipeline into the `mass-crash-map` repo and turns on its monthly GitHub Actions update. After setup, on the 1st of every month GitHub downloads fresh crash data, rebuilds the deduplicated Boston / Cambridge / Somerville dataset, and opens a pull request with the new data, including `data/boston-core.csv` for the map. You review and merge it; nothing is merged automatically.

Setup takes about 15 minutes. Steps 1 to 3 need someone who can push to the repo; step 4 needs a repo admin.

## Where things end up

```
mass-crash-map/
├── index.html, script.js, style.css
├── .github/workflows/
│   └── boston_core_monthly.yml        ← the monthly update (copied from this folder)
└── data/
    ├── boston-metro.csv, central.csv, ...
    ├── boston-core.csv                ← final dataset, loaded by the map for the "boston-core" region
    └── boston_core/                   ← the whole pipeline (this folder; boston-core in the BU Spark repo)
        ├── run_pipeline.py, requirements.txt, README.md
        ├── massdot/, bvz/, somerville/, cambridge quarterly/   (raw data, cleaning, geocoding)
        ├── confidence_score/           (duplicate matching, merging, boston_core.csv)
        ├── Boston core data visualization/
        └── mass_crash_map_setup/       (this guide and the workflow file)
```

`data/boston-core.csv` is written by `confidence_score/boston-core.ipynb`: when the pipeline sits at `mass-crash-map/data/boston_core/`, it saves a second copy of the final dataset two folders up, in `data/`. It has the columns the map reads: `source, id, muni, date, severity, time, police, cyclist, pedestrian, other, lat, lng, interstate`.

## 1. Copy the pipeline into the repo

With both repos cloned side by side, and from the BU Spark repo's latest `dev` branch:

```bash
# the committed boston-core folder (skips local run logs and other untracked files)
git -C ds-bcu-biking archive dev boston-core | tar -x -C mass-crash-map/data
mv mass-crash-map/data/boston-core mass-crash-map/data/boston_core

# the workflow
mkdir -p mass-crash-map/.github/workflows
cp mass-crash-map/data/boston_core/mass_crash_map_setup/boston_core_monthly.yml mass-crash-map/.github/workflows/

# keep local run logs out of git
echo "data/boston_core/pipeline_runs/" >> mass-crash-map/.gitignore
```

**Copy the `data/` folders too** (the commands above do). Besides the crash data, they hold saved MassGIS address points, OpenStreetMap streets and geocoder results. With them a run takes minutes; without them the first run re-downloads everything and can take hours. The current files are also the baseline the pipeline compares each run against.

## 2. Add the region to the map

In `index.html`, add an option to the region list (and remove the `boston-core-test` option once this works):

```html
<option value="boston-core">Boston core (MassDOT + BVZ + Camb/Somv PD)</option>
```

The map loads `./data/<option value>.csv`, so this option loads `data/boston-core.csv`.

## 3. Create `data/boston-core.csv` the first time

The map file is created whenever the pipeline runs. To have it right away, run the last step locally (about a minute):

```bash
cd mass-crash-map/data/boston_core
pip install -r requirements.txt
python run_pipeline.py --from 4 --no-charts
```

The output should say `Map copy written: .../mass-crash-map/data/boston-core.csv`. Commit everything from steps 1 to 3 and push to `main`.

Alternatively, skip this and run the workflow by hand in step 5; its pull request will include the file.

## 4. Repository settings (repo admin)

* **Settings → Actions → General**
  * Actions must be allowed.
  * *Workflow permissions*: **Read and write permissions**.
  * Tick **Allow GitHub Actions to create and approve pull requests**.
* If the repo belongs to a GitHub organization, the organization's Actions settings can override these; an org admin may need to allow them.
* Optional: **Settings → Secrets and variables → Actions → New repository secret** named `SOCRATA_APP_TOKEN`, with a free app token from data.cambridgema.gov. It avoids Cambridge portal rate limits; the pipeline works without it.

## 5. Test it

1. **Actions** tab → *Boston-core monthly crash data update* → **Run workflow** (leave "Download fresh data" ticked).
2. A run takes about 5 to 15 minutes. When it finishes, a pull request titled *Monthly boston-core crash data update YYYY-MM* opens into `main`.
3. Check the PR description: rows per source, MassDOT crashes left out of matching, before/after row counts for every file, whether the charts were updated, and the checks. Merge it if the numbers look reasonable.

From then on it runs by itself at 06:00 UTC on the 1st of every month. The schedule only works once the workflow file is on `main`.

## What a monthly run does

1. Downloads fresh data from MassDOT, Boston Vision Zero (crash records and fatality records), Cambridge PD and Somerville PD.
2. Cleans and geocodes each source, finds crashes recorded by both MassDOT and a city source (so each crash is counted once), and builds `boston_core.csv` plus the map copy `data/boston-core.csv`.
3. Checks the result: expected columns, no duplicate crashes, row counts add up, and no file shrank by more than 5% (which usually means a portal returned incomplete data).
4. If the checks pass, refreshes the charts in `Boston core data visualization/`.
5. Opens a pull request with the updated files. The executed notebooks, `interactive_map.html` and some diagnostic files are attached to the run as a download for 90 days (Actions → the run → *Artifacts*).

## Updating to a newer version

When the pipeline changes in the BU Spark repo (for example, the December 2026 update that added the Boston Vision Zero fatality records), replace your copy with the new one. Code, data and the workflow change together, so update all three:

```bash
# replace the pipeline folder with the latest version from dev
rm -rf mass-crash-map/data/boston_core
git -C ds-bcu-biking archive dev boston-core | tar -x -C mass-crash-map/data
mv mass-crash-map/data/boston-core mass-crash-map/data/boston_core

# replace the workflow (its list of files to commit may have changed)
cp mass-crash-map/data/boston_core/mass_crash_map_setup/boston_core_monthly.yml mass-crash-map/.github/workflows/
```

Then rebuild the map file as in step 3 (`python run_pipeline.py`, or `--from 4 --no-charts` if only the last steps changed), commit, and push to `main`. Any edits you made inside `data/boston_core/` are replaced, so make them in the BU Spark repo instead, or note them and reapply.

## If something goes wrong

* **A check fails or a notebook errors:** no pull request is opened and the run shows as failed. GitHub emails the person who last edited the `cron:` line in the workflow file, so someone on your team should be the last to edit it. Download the run's artifact to see the executed notebook with the error.
* **The charts fail but the data is fine:** the pull request still opens, and its description says the charts weren't updated. Usually a boundary or basemap download was briefly unavailable; the next run will retry.
* **A portal changed its format:** the clean/geocode notebook for that source will fail. The README in `data/boston_core/` describes every step.

## Things to know

* **Merge the pull requests.** GitHub turns off scheduled workflows in public repos after 60 days without new commits. Merging the monthly PR counts; leaving it open doesn't.
* **Other checks won't start on these PRs.** Pull requests opened by the built-in Actions token don't trigger other workflows. If `main` requires status checks before merging, the workflow needs a personal access token or GitHub App token instead (passed as `token:` to the `create-pull-request` step).
* **Repo and site size.** The pipeline folder adds about 300 MB, and each monthly PR adds a few hundred MB of history per year. Because the repo is published with GitHub Pages, the pipeline files are published with the site too (GitHub Pages sites have a 1 GB limit). The MassDOT raw file is about 63 MB, so GitHub shows a "large file" warning on push; it still goes through (the hard limit is 100 MB per file).
* **The map file is written before the checks run.** In the workflow this doesn't matter, because a failed run opens no pull request. When running locally, check the pipeline's final output says all checks passed before committing `data/boston-core.csv`.
* **Keep the workflow's file list in sync.** If files are added to `MAIN_FILES` in `run_pipeline.py`, add them to `add-paths` in the workflow too.
* **Cost:** free for public repos; a private repo uses a few minutes of its GitHub Actions allowance per month.
