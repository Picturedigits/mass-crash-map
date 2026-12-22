Pipeline run 2026-12-22 15:33, fresh data downloaded from the portals, 2 min.

### Final dataset: `boston-core/confidence_score/data/boston_core.csv`

| Source | Rows |
|---|---|
| MassDOT | 45,635 |
| Boston Vision Zero | 13,700 |
| Cambridge | 1,944 |
| Somerville | 151 |
| **Total** | **61,430** |

### MassDOT crashes with no coordinates

**No coordinates**: MassDOT rows in `boston_core.csv` with a blank `lat` / `lng` (neither MassDOT nor our geocoding could place them, and no matched city record had a point). Most still have street names, so they are matched to the city's records on time + streets. **Left out of matching**: no usable point and no street names, so they can't be compared at all. Nearly all are among the no-coordinates rows; a few have a MassDOT point outside their own city, which matching ignores as wrong but the final file keeps. Both stay in the final dataset as MassDOT crashes.

| City | No coordinates | Left out of matching (no usable point, no street names) |
|---|---|---|
| Boston | 2,728 | 485 |
| Cambridge | 153 | 25 |
| Somerville | 106 | 41 |

### Rows in each main file

| File | Before | After | Change |
|---|---|---|---|
| `massdot/data/raw/massdot_crashes_raw.csv` | 45,389 | 45,635 | +246 |
| `somerville/data/raw/somerville_crashes_raw.csv` | 3,598 | 3,609 | +11 |
| `cambridge quarterly/data/raw/cambridge_crashes_2021_onward.csv` | 9,029 | 9,029 | +0 |
| `bvz/data/raw/bvz_crashes_raw.csv` | 45,863 | 45,863 | +0 |
| `bvz/data/raw/bvz_fatalities_raw.csv` | 159 | 159 | +0 |
| `massdot/data/clean/massdot_crashes_geocoded.csv` | 45,384 | 45,630 | +246 |
| `somerville/data/clean/somerville_crashes_geocoded.csv` | 2,334 | 2,345 | +11 |
| `cambridge quarterly/data/clean/cambridge_crashes_geocoded.csv` | 9,029 | 9,029 | +0 |
| `bvz/data/clean/bvz_crashes_geocoded.csv` | 20,822 | 20,822 | +0 |
| `bvz/data/clean/bvz_fatalities.csv` | 159 | 159 | +0 |
| `confidence_score/data/somerville_massdot_geocoded_matches.csv` | 2,162 | 2,194 | +32 |
| `confidence_score/data/cambridge_massdot_geocoded_matches.csv` | 7,071 | 7,085 | +14 |
| `confidence_score/data/bvz_massdot_geocoded_matches.csv` | 7,098 | 7,122 | +24 |
| `confidence_score/data/somerville_massdot_merged.csv` | 3,740 | 3,758 | +18 |
| `confidence_score/data/cambridge_massdot_merged.csv` | 10,848 | 10,915 | +67 |
| `confidence_score/data/bvz_massdot_merged.csv` | 46,655 | 46,757 | +102 |
| `confidence_score/data/boston_core.csv` | 61,243 | 61,430 | +187 |

### Charts

- Updated: `boston-core/Boston core data visualization/` (PNGs, summary CSVs, interactive_map.html).

### Checks

- All passed: 13 expected columns, no duplicate crashes, the three merged files add up to the final file, and no main file shrank.
