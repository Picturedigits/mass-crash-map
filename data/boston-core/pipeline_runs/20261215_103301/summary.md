Pipeline run 2026-12-15 10:35, fresh data downloaded from the portals, 2 min.

### Final dataset: `boston-core/confidence_score/data/boston_core.csv`

| Source | Rows |
|---|---|
| MassDOT | 45,389 |
| Boston Vision Zero | 13,724 |
| Cambridge | 1,958 |
| Somerville | 172 |
| **Total** | **61,243** |

### MassDOT crashes with no coordinates

**No coordinates**: MassDOT rows in `boston_core.csv` with a blank `lat` / `lng` (neither MassDOT nor our geocoding could place them, and no matched city record had a point). Most still have street names, so they are matched to the city's records on time + streets. **Left out of matching**: no usable point and no street names, so they can't be compared at all. Nearly all are among the no-coordinates rows; a few have a MassDOT point outside their own city, which matching ignores as wrong but the final file keeps. Both stay in the final dataset as MassDOT crashes.

| City | No coordinates | Left out of matching (no usable point, no street names) |
|---|---|---|
| Boston | 2,754 | 526 |
| Cambridge | 148 | 25 |
| Somerville | 99 | 37 |

### Rows in each main file

| File | Before | After | Change |
|---|---|---|---|
| `massdot/data/raw/massdot_crashes_raw.csv` | 45,258 | 45,389 | +131 |
| `somerville/data/raw/somerville_crashes_raw.csv` | 3,565 | 3,598 | +33 |
| `cambridge quarterly/data/raw/cambridge_crashes_2021_onward.csv` | 8,886 | 9,029 | +143 |
| `bvz/data/raw/bvz_crashes_raw.csv` | 45,319 | 45,863 | +544 |
| `bvz/data/raw/bvz_fatalities_raw.csv` | 159 | 159 | +0 |
| `massdot/data/clean/massdot_crashes_geocoded.csv` | 45,253 | 45,384 | +131 |
| `somerville/data/clean/somerville_crashes_geocoded.csv` | 2,301 | 2,334 | +33 |
| `cambridge quarterly/data/clean/cambridge_crashes_geocoded.csv` | 8,886 | 9,029 | +143 |
| `bvz/data/clean/bvz_crashes_geocoded.csv` | 20,279 | 20,822 | +543 |
| `bvz/data/clean/bvz_fatalities.csv` | 159 | 159 | +0 |
| `confidence_score/data/somerville_massdot_geocoded_matches.csv` | 2,147 | 2,162 | +15 |
| `confidence_score/data/cambridge_massdot_geocoded_matches.csv` | 6,956 | 7,071 | +115 |
| `confidence_score/data/bvz_massdot_geocoded_matches.csv` | 6,911 | 7,098 | +187 |
| `confidence_score/data/somerville_massdot_merged.csv` | 3,720 | 3,740 | +20 |
| `confidence_score/data/cambridge_massdot_merged.csv` | 10,786 | 10,848 | +62 |
| `confidence_score/data/bvz_massdot_merged.csv` | 46,204 | 46,655 | +451 |
| `confidence_score/data/boston_core.csv` | 60,710 | 61,243 | +533 |

### Charts

- Updated: `boston-core/Boston core data visualization/` (PNGs, summary CSVs, interactive_map.html).

### Checks

- All passed: 13 expected columns, no duplicate crashes, the three merged files add up to the final file, and no main file shrank.
