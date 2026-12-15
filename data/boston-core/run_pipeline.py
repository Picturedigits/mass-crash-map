"""Run the boston-core pipeline end to end and check the result.

    python run_pipeline.py                # reuse the saved raw files (data/raw/...)
    python run_pipeline.py --download     # pull fresh data from all four portals first
    python run_pipeline.py --from 2       # skip cleaning/geocoding, rerun matching -> final file

Steps (the notebooks in a step don't depend on each other, so they run in parallel):
    1. clean + geocode    massdot, somerville, cambridge quarterly, bvz
    2. confidence score   {somerville,cambridge,bvz}_massdot_geocoded_confidence
    3. merge into MassDOT {somerville,cambridge,bvz}_massdot_merged
    4. combine            boston-core.ipynb -> confidence_score/data/boston_core.csv
    5. charts             Boston core data visualization/boston_core_visualization.ipynb (only if the checks
                          pass; a failure here is reported but doesn't fail the run; skip with --no-charts)

The notebooks in the repo are not changed: each is run from a copy, and the executed copy (with all its
output) is saved to --log-dir. Only the data and chart files the notebooks write are updated. The maps in
bvz/data visualization/ and the Demo Day charts are not part of the pipeline; run those notebooks by hand.

After the run, the final file is checked (columns, no duplicate crashes, row counts add up) and every main
file is compared with its row count before the run. If any check fails, the script exits with an error.
"""

import argparse
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import nbformat
import pandas as pd
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError
from nbformat.warnings import MissingIDFieldWarning

warnings.filterwarnings("ignore", category=MissingIDFieldWarning)   # older notebooks without cell ids; harmless

ROOT = Path(__file__).resolve().parent

STEPS = {
    1: ["massdot/massdot_clean_geocode.ipynb",
        "somerville/somerville_clean_geocode.ipynb",
        "cambridge quarterly/cambridge_clean_geocode.ipynb",
        "bvz/bvz_clean_geocode.ipynb"],
    2: ["confidence_score/somerville_massdot_geocoded_confidence.ipynb",
        "confidence_score/cambridge_massdot_geocoded_confidence.ipynb",
        "confidence_score/bvz_massdot_geocoded_confidence.ipynb"],
    3: ["confidence_score/somerville_massdot_merged.ipynb",
        "confidence_score/cambridge_massdot_merged.ipynb",
        "confidence_score/bvz_massdot_merged.ipynb"],
    4: ["confidence_score/boston-core.ipynb"],
}
STEP_NAMES = {1: "clean + geocode", 2: "confidence score", 3: "merge into MassDOT", 4: "combine"}
# Step 5: charts of the final dataset. Runs only after the checks pass, and a failure doesn't fail the run (the
# charts depend on boundary and basemap downloads that can be temporarily unavailable).
CHARTS = "Boston core data visualization/boston_core_visualization.ipynb"

# The main files: what each step hands to the next, plus the final dataset. These are the files the
# monthly GitHub Action commits (keep this list in sync with .github/workflows/boston_core_monthly.yml).
MAIN_FILES = [
    "massdot/data/raw/massdot_crashes_raw.csv",
    "somerville/data/raw/somerville_crashes_raw.csv",
    "cambridge quarterly/data/raw/cambridge_crashes_2021_onward.csv",
    "bvz/data/raw/bvz_crashes_raw.csv",
    "bvz/data/raw/bvz_fatalities_raw.csv",
    "massdot/data/clean/massdot_crashes_geocoded.csv",
    "somerville/data/clean/somerville_crashes_geocoded.csv",
    "cambridge quarterly/data/clean/cambridge_crashes_geocoded.csv",
    "bvz/data/clean/bvz_crashes_geocoded.csv",
    "bvz/data/clean/bvz_fatalities.csv",
    "confidence_score/data/somerville_massdot_geocoded_matches.csv",
    "confidence_score/data/cambridge_massdot_geocoded_matches.csv",
    "confidence_score/data/bvz_massdot_geocoded_matches.csv",
    "confidence_score/data/somerville_massdot_merged.csv",
    "confidence_score/data/cambridge_massdot_merged.csv",
    "confidence_score/data/bvz_massdot_merged.csv",
    "confidence_score/data/boston_core.csv",
]
FINAL = "confidence_score/data/boston_core.csv"
MERGED = {"SOMERVILLE": ("confidence_score/data/somerville_massdot_merged.csv", "Somerville"),
          "CAMBRIDGE": ("confidence_score/data/cambridge_massdot_merged.csv", "Cambridge"),
          "BOSTON": ("confidence_score/data/bvz_massdot_merged.csv", "Boston Vision Zero")}
# MassDOT crashes each confidence notebook leaves out of matching (no point, MassDOT's or ours, and no street names)
UNMATCHABLE = {"Boston": "confidence_score/data/bvz_massdot_unmatchable.csv",
               "Cambridge": "confidence_score/data/cambridge_massdot_unmatchable.csv",
               "Somerville": "confidence_score/data/somerville_massdot_unmatchable.csv"}
FINAL_COLUMNS = ["source", "id", "muni", "date", "severity", "time", "police", "cyclist", "pedestrian",
                 "other", "lat", "lng", "interstate"]
DOWNLOAD_LINE = "DOWNLOAD   = True"      # the setting in each clean_geocode notebook


def row_counts():
    """Rows in each main file that exists (counted without parsing, so it is fast)."""
    counts = {}
    for f in MAIN_FILES:
        p = ROOT / f
        if p.exists():
            counts[f] = len(pd.read_csv(p, usecols=[0], low_memory=False))
    return counts


def run_notebook(rel_path, download, log_dir):
    """Execute one notebook from a copy, in its own folder. Returns (path, seconds)."""
    path = ROOT / rel_path
    nb = nbformat.read(path, as_version=4)
    if rel_path in STEPS[1]:
        settings = [c for c in nb.cells if c.cell_type == "code" and DOWNLOAD_LINE in c.source]
        if len(settings) != 1:
            raise RuntimeError(f"{rel_path}: expected one cell containing '{DOWNLOAD_LINE}', found {len(settings)}")
        settings[0].source = settings[0].source.replace(DOWNLOAD_LINE, f"DOWNLOAD   = {download}", 1)

    out = log_dir / rel_path.replace("/", "__")
    start = time.time()
    print(f"  started  {rel_path}", flush=True)
    client = NotebookClient(nb, timeout=None, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}})
    try:
        client.execute()
    except CellExecutionError as e:
        nbformat.write(nb, out)
        raise RuntimeError(f"{rel_path} failed (executed copy with the error: {out})\n{str(e)[-2000:]}") from None
    nbformat.write(nb, out)
    seconds = time.time() - start
    print(f"  finished {rel_path} in {seconds / 60:.1f} min", flush=True)
    return rel_path, seconds


def check_final(before, after, max_shrink):
    """Checks on the final dataset and on every main file. Returns a list of problems (empty = all good)."""
    problems = []
    final = pd.read_csv(ROOT / FINAL, low_memory=False)

    if list(final.columns) != FINAL_COLUMNS:
        problems.append(f"{FINAL} columns are {list(final.columns)}, expected {FINAL_COLUMNS}")
    dups = final.duplicated(["source", "id"]).sum()
    if dups:
        problems.append(f"{FINAL} has {dups} duplicate (source, id) rows")

    merged_total = 0
    for muni, (f, local_source) in MERGED.items():
        m = pd.read_csv(ROOT / f, low_memory=False)
        merged_total += len(m)
        if set(m["source"]) - {"MassDOT", local_source}:
            problems.append(f"{f} has unexpected sources {sorted(set(m['source']))}")
        if set(m["muni"]) != {muni}:
            problems.append(f"{f} has municipalities {sorted(set(m['muni']))}, expected only {muni}")
    if merged_total != len(final):
        problems.append(f"{FINAL} has {len(final):,} rows but the three merged files add up to {merged_total:,}")

    for f in MAIN_FILES:
        if f not in after:
            problems.append(f"{f} is missing after the run")
        elif f in before and after[f] < before[f] * (1 - max_shrink):
            problems.append(f"{f} shrank from {before[f]:,} to {after[f]:,} rows "
                            f"(more than {max_shrink:.0%}); check the source portal before using this data")
    return problems, final


def summary_markdown(before, after, final, download, minutes, problems, charts):
    lines = [f"Pipeline run {datetime.now():%Y-%m-%d %H:%M}, "
             f"{'fresh data downloaded from the portals' if download else 'saved raw files reused'}, "
             f"{minutes:.0f} min.", ""]
    lines += ["### Final dataset: `boston-core/confidence_score/data/boston_core.csv`", "",
              "| Source | Rows |", "|---|---|"]
    for source, n in final["source"].value_counts().items():
        lines.append(f"| {source} | {n:,} |")
    lines += [f"| **Total** | **{len(final):,}** |", ""]
    lines += ["### MassDOT crashes with no coordinates", "",
              "**No coordinates**: MassDOT rows in `boston_core.csv` with a blank `lat` / `lng` (neither MassDOT nor our "
              "geocoding could place them, and no matched city record had a point). Most still have street names, so "
              "they are matched to the city's records on time + streets. **Left out of matching**: no usable point and "
              "no street names, so they can't be compared at all. Nearly all are among the no-coordinates rows; a few "
              "have a MassDOT point outside their own city, which matching ignores as wrong but the final file keeps. "
              "Both stay in the final dataset as MassDOT crashes.", "",
              "| City | No coordinates | Left out of matching (no usable point, no street names) |", "|---|---|---|"]
    massdot = final[final["source"].eq("MassDOT")]
    no_coords = massdot["lat"].isna() | massdot["lng"].isna()
    for city, f in UNMATCHABLE.items():
        p = ROOT / f
        left_out = f"{len(pd.read_csv(p)):,}" if p.exists() else "not available (matching step not run)"
        lines.append(f"| {city} | {int((no_coords & massdot['muni'].eq(city.upper())).sum()):,} | {left_out} |")
    lines.append("")
    lines += ["### Rows in each main file", "", "| File | Before | After | Change |", "|---|---|---|---|"]
    for f in MAIN_FILES:
        b, a = before.get(f), after.get(f)
        change = f"{a - b:+,}" if a is not None and b is not None else ""
        lines.append(f"| `{f}` | {'' if b is None else f'{b:,}'} | {'' if a is None else f'{a:,}'} | {change} |")
    lines += ["", "### Charts", "", f"- {charts}"]
    lines += ["", "### Checks", ""]
    lines += [f"- FAILED: {p}" for p in problems] or [
        "- All passed: 13 expected columns, no duplicate crashes, the three merged files add up to the final "
        "file, and no main file shrank."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--download", action="store_true",
                    help="pull fresh data from the portals (default: reuse the saved raw files)")
    ap.add_argument("--from", dest="start", type=int, choices=sorted(STEPS), default=1,
                    help="first step to run (default 1)")
    ap.add_argument("--log-dir", default=None,
                    help="where executed notebooks and the summary go (default pipeline_runs/<timestamp>)")
    ap.add_argument("--summary", default=None, help="also write the Markdown summary to this file")
    ap.add_argument("--max-shrink", type=float, default=0.05,
                    help="fail if a main file loses more than this share of its rows (default 0.05)")
    ap.add_argument("--no-charts", action="store_true",
                    help="don't rerun the charts notebook (step 5) after the checks pass")
    ap.add_argument("--workers", type=int, default=4, help="notebooks run at the same time within a step")
    args = ap.parse_args()
    if args.download and args.start > 1:
        ap.error("--download only applies to step 1; leave out --from or use --from 1")

    log_dir = Path(args.log_dir) if args.log_dir else ROOT / "pipeline_runs" / f"{datetime.now():%Y%m%d_%H%M%S}"
    log_dir.mkdir(parents=True, exist_ok=True)
    before = row_counts()
    t0 = time.time()

    for step in range(args.start, max(STEPS) + 1):
        print(f"\nStep {step}: {STEP_NAMES[step]}", flush=True)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run_notebook, nb, args.download, log_dir) for nb in STEPS[step]]
            errors = []
            for fut in futures:
                try:
                    fut.result()
                except Exception as e:
                    errors.append(str(e))
        if errors:
            print("\nPIPELINE FAILED\n" + "\n\n".join(errors), file=sys.stderr)
            sys.exit(1)

    after = row_counts()
    problems, final = check_final(before, after, args.max_shrink)

    if problems:
        charts = "Not updated: the checks failed."
    elif args.no_charts:
        charts = "Not updated (--no-charts)."
    else:
        print("\nStep 5: charts", flush=True)
        try:
            run_notebook(CHARTS, args.download, log_dir)
            charts = f"Updated: `boston-core/{Path(CHARTS).parent}/` (PNGs, summary CSVs, interactive_map.html)."
        except Exception as e:
            print(f"Charts not updated (the data is fine):\n{e}", file=sys.stderr)
            charts = (f"**Not updated: the charts notebook failed** (the data above is fine). "
                      f"Error: `{str(e).splitlines()[0][:300]}`")

    summary = summary_markdown(before, after, final, args.download, (time.time() - t0) / 60, problems, charts)
    (log_dir / "summary.md").write_text(summary)
    if args.summary:
        Path(args.summary).parent.mkdir(parents=True, exist_ok=True)
        Path(args.summary).write_text(summary)
    print("\n" + summary)
    print(f"Executed notebooks: {log_dir}")
    if problems:
        print("CHECKS FAILED", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
