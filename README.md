# mass-crash-map

## Live links
- https://picturedigits.github.io/mass-crash-map
- https://labs.bostoncyclistsunion.org/crashes/

Interactive map of crashes involving vulnerable roadway users (pedestrians, cyclists, others) and motorists for various regions in Massachusetts. Python notebooks clean and merge data from public sources in CSV format, which LeafletJS code displays as heatmap clusters or symbol map points.

## Credits
- **Map design** by [Jack Dougherty](https://jackdougherty.org) and [Ilya Ilyankou](https://ilyankou.com) at [Picturedigits Ltd](https://www.picturedigits.com) in collaboration with [BCU Labs](https://labs.bostoncyclistsunion.org) of the [Boston Cyclists Union](https://bostoncyclistsunion.org)
- **Boston-Core Data** (MassDOT + Boston Vision Zero + Cambridge & Somerville Police) cleaning and merging and visualizations, by [Boston University Spark!](https://www.bu.edu/spark/) Fall 2026 team: Justin Lim, Sophie Shan, Jihyeon Yun, John Bestavros, Ethan Borick, Ting-Hung (Jimmy) Lee, Trent Rice. Their original work appears in this [BU Spark! BCU Biking private repo](https://github.com/BU-Spark/ds-bcu-biking), which Jack Dougherty modified and included in the `data/boston-core` folder of this repo. See more detail in the Boston-Core Data section below.
- **MassDOT Regional Data** cleaning and standardization for five areas across the state (boston-metro, central, northeast, southeast, western) by [Boston University Spark!](https://www.bu.edu/spark/) Spring 2026 team: Abby Gualda, Alan Shao, Ethan Freshman, Konstantinos Ilias, Michelle Voong, Nicole Liu, Suhani Kapoor, and Thomas Shin. See their original work in this [BU Spark! BCU Biking private repo](https://github.com/BU-Spark/ds-bcu-biking), which Jack Dougherty modified and migrated to the `data` folder of this repo. See more detail in the MassDOT Regional Data section below.

## Map
- Zooming in automatically shifts display from broad heatmap clusters to street-level symbol points
- Mobile-first design works both on smaller screens (click arrow to expand legend on smartphone) and larger screens
- Copy browser link to share your view of the map (location, zoom level, data layer) with others
- Filter by crash type (involving pedestrians, cyclists & micromobility users, other vulnerable users, or motorists only)
- Filter by date range (2021 onward), severity (with fatalities, or with any injury), and interstate highway (for MassDOT data only)
- Click symbol points for popup info about specific crashes

- [Share your feedback about the Mass Crash Map](https://forms.gle/kLhR3muWdTuQtSz58) with BCU Labs

![](misc/interface.png)

## Data
In collaboration with [BU Spark! data science students](https://www.bu.edu/spark/), we created code to download, clean, and merge data from public sources to make it easier to visualize crash patterns involving vulnerable users, specifically pedestrians, cyclists, and micromobility users.

### Monthly updates
**Crash data last updated on 1 December 2026** from sources below, and will be updated monthly.
<!-- TODO update line above, index (line 40), AND start/end dates in script.js (around line 78) -->

**Boston-Core update reminder**
- navigate terminal to `data/boston-core`
- first time to load Python libraries: `pip install -r requirements.txt`
- monthly pipeline update from external data:  `python run_pipeline.py --download`
- this runs the whole pipeline, rebuilds `boston-core.csv` (hyphen, for map) and `boston_core.csv` (underscore, for internal charts) and refreshes the main charts (section 5)
- Optional: a `SOCRATA_APP_TOKEN` repository secret (free from data.cambridgema.gov) to avoid Cambridge portal rate limits.

**Caution:** Crash reports may appear several weeks (or months) after the actual incident due to time required for police or EMS to complete them (especially for crashes that require police to receive toxicology reports), and lag time for municipal or state authorities to upload these reports into public datasets.

### Sources

| Source | Coverage | API / Endpoint |
|---|---|---|
| [Mass GeoDOT Open Data Portal](https://geodot-massdot.hub.arcgis.com/pages/open-data-portal) | Statewide | [ArcGIS FeatureServer REST API](https://gis.crashdata.dot.mass.gov/arcgis/rest/services/MassDOT) |
| [City of Boston Vision Zero (2 datasets: crashes with possible injuries, and crashes with fatalities)](https://data.boston.gov/organization/vision-zero-boston-program) | Boston | Boston Open Data (CKAN datastore) |
| [Cambridge Police Department Crash Data - Updated (quarterly, more detail)](https://data.cambridgema.gov/Public-Safety/Police-Department-Crash-Data-Updated/gb5w-yva3) | Cambridge | Cambridge Open Data (Socrata) |
| [CPD Crash Log (daily, less detail) ](https://data.cambridgema.gov/Public-Safety/CPD-Crash-Log/h6fp-bp8s/about_data) | Cambridge | Cambridge Open Data (Socrata) |
| [Somerville Police Data Crashes](https://data.somervillema.gov/Public-Safety/Police-Data-Crashes/mtik-28va/about_data) | Somerville | Somerville Open Data (Socrata) |

DISCLAIMER from [MassDOT Impact crash data site](https://apps.crashdata.dot.mass.gov/cdp/home): "MassDOT makes no representation as to the accuracy, adequacy, reliability, availability or completeness of the crash records or the data collected from them and is not responsible for any errors or omissions in such records or data. Under no circumstance will MassDOT have any liability for any loss or damage incurred by any party as a result of the use of the crash records or the data collected from them...In addition, any crash records or data provided for the years after 2022 are subject to change at any time and are not to be considered up-to-date or complete. As such, open years’ of crash data are for informational purposes only and should not be used for analysis..."

### Standardizing Crash Data

- TODO: add `year` into code for boston-core pipeline and data for easier visualizations?
- TODO: standardize one `date` format - currently mm/dd/yyyy for boston-core, but yyyy-mm-dd for MassDOT regional data -- but Leaflet code accepts either format

We blended crash data from different sources into one CSV with the following structure, where each row is an individual crash, and columns show attributes of each crash:

| Column | Values |
|---|---|
| `source` | `MassDOT`, `Boston Vision Zero`, `Cambridge`, `Somerville` |
| `id` | MassDOT `CRASH_NUMB`; BVZ `_id` (9,000,000 + the fatality's id for BVZ fatalities with no crash record); Somerville crash number; Cambridge row id |
| `date` | `01/31/2025` |
| `time` | `2:22 AM` |
| `severity` | `1` any fatal injury, `2` any injury, blank = property damage only or unknown (BVZ rows: `1` if in the BVZ fatality records, otherwise `2` because Boston EMS responds to possible injuries **TODO CORRECT IN CODE**) |
| `police` | `Local`, `State`, `MBTA`, `Campus`, or blank |
| `cyclist`, `pedestrian`, `other`, `interstate` | `1` or blank |
| `lat`, `lng` | crash point; blank if no usable point |

- source: of crash data (MassDOT, BostonVZ, Cambridge, Somerville)
- id: unique identifier of each crash (originals from MassDOT; Cambridge has no crash number so its id=row number in `cambridge_crashes_geocoded.csv` (newest crash first). Any new download shifts every row.
- muni: the municipality where crash was reported (e.g. Boston, Cambridge, Somerville)
- year: in YYYY format (for easier data quality checks)
- date: in yyyy-mm-dd format
- severity: 1 if crash involved a fatality; 2 if crash involved a possible injury of any degree; and blank if neither or not reported. NOTE: When we merged local data (Boston Vision Zero, Cambridge/Somerville Police) into state data (MassDOT), if the local and state severity data did not match, we kept the local severity data. In other words, if BVZ reported injury (severity = 2) and MassDOT did not (severity = blank), our merged record shows severity = 2.
- time: in hh:mm am
- police: type of police agency that reported crash (Local, State, MBTA or Campus), ONLY included from MassDOT data
- pedestrian: 1 if pedestrian (or similar slow-speed vulnerable user) was involved in the crash; 0 or blank if not reported. See definitions further below
- cyclist: 1 if cyclist (or similar medium-speed micromobility user) was involved in the crash; 0 or blank if not reported. See definitions further below
- other: 1 if higher-speed vulnerable user (moped or "motorized bicyclist" or "motorized scooter" as defined by MA General Law), OR "other" type of vulnerable user that does not neatly fit above (e.g. trolley/train passenger) was involved in the crash, 0 or blank if not reported. See definitions further below
- lat: latitude of the location of crash report
- lon: longitude of the location of crash report
- interstate: 1 if the crash occurred on an interstate highway, 0 or blank if not (ONLY in MassDOT data)

### Boston-Core Data
We created a special `boston-core` region -- which we defined as the cities of Boston, Cambridge, Somerville -- to better understand how many crashes really happen in this urban core, by merging and de-duplicating incidents from different state and local crash sources: MassDOT, Boston Vision Zero (drawn from Boston Emergency Medical Services reports), Cambridge Police quarterly reports, Somerville Police daily reports. The code combines the total crashes in each city **without double-counting crashes that appear in both state and local sources** and stacks them into one dataset `boston-core.csv` (with hyphen, for the map) and a duplicate `boston_core.csv` (with underscore, for internal visualizations), from 2021-01-01 onward. See more about our findings in this December 2026 BCU post [How Many Crashes Really Happen in Boston?](https://bostoncyclistsunion.org/how-many-crashes-really-happen-in-boston), also archived in the `data/boston-core/` folder of this repo.

#### How we match likely duplicates
Each confidence notebook scores every plausible pair (one local crash, one MassDOT crash):

1. **Candidate pairs:** within 12 hours and 1,000 m. With street names enabled, pairs within 12 hours that share the same corner or street set are also kept, even if far apart or missing a point.
2. **Features for each pair:** time gap, distance, and `street_match` (0 no common street, 1 share a street, 2 same corner / street set, 3 same house number on a shared street).
3. **Distance** is the closest of the four combinations of each crash's *original* point and *our own* geocoded point (MassGIS address points / OpenStreetMap intersections).
4. **Learning what a coincidence looks like:** MassDOT is shifted by 1 to 8 whole weeks and candidate pairs are built again. These pairs can only be coincidences. Real pairs are labelled 1 and shifted pairs 0; the 8 shifts together weigh as much as one real copy (each shifted pair has weight 1/8).
5. **Model:** gradient-boosted trees (`HistGradientBoostingClassifier`, depth 3, 150 iterations) with monotonic constraints: a larger time gap or distance can never raise the score and better street agreement can never lower it.
6. **Score:** `p_match = 1 - (1 - p_real) / p_real`, the share of pairs like this one that are not coincidences.
7. **Decision:** pairs with `p_match >= 0.85` are kept **one-to-one**, best score first, each crash used at most once.

Each notebook fits the model three ways (original points only, closest of all points, all points + street names) to show what each change does. The third version is the one saved.

### MassDOT Regional Data
In partnership with BU Spark! data science students in Spring 2026, we grouped MA into 5 geographic regions. Since various state agencies define regions in various ways, we carved the state into five areas by re-grouping the 13 Regional Planning Areas acronyms (which appear in the MassDOT crash data) into 5 more commonly-used geographic terms:

```
boston-metro = ['MAPC']
central = ['MRPC','CMRPC']
northeast = ['NMCOG','MVPC']
southeast = ['CCC','MVC','NRPEDC','OCPC','SRPEDD']
western = ['BRPC','FRCOG','PVPC']
```

### Grouping Vulnerable Roadway Users into 3 Broad Categories
In partnership with BU Spark! data science students in Spring 2026, we standardized vulnerable roadway users into three broad categories to make crash reports more meaningful for public use. First, the BU Spark! team wrote Python code notebooks to download and pre-process MassDOT crash data to be displayed in the map. For example, MassDOT collect crash reports filed by state and local police officers across the state, who use forms with more than 20 different labels for various types of vulnerable roadway users. We grouped these labels into three broad categories, based on their general speed relative to each other:

- Slower-speed vulnerable users, such as pedestrians and people in wheelchairs
- Medium-speed vulnerable users, such as bicyclists, skaters, and non-motorized scooters
- Higher-speed vulnerable users, such as "motorized bicyclists" and "motorized scooters" (with a gas motor, as currently defined by MA General Law) and "other" users who do not neatly fit into categories above (such as trolley/train passengers)

The MassDOT crash reports include two columns were police officers may select from a drop-down menu of various types of vulnerable users, or harmful events that involved vulnerable users. However, these two columns are not always internally consistent. For example, a crash report may list "Pedestrian" as a Non-Motorist Type in column 1, but might not include "Collision with pedestrian" as Most Harmful Event in column 2, and vice versa.

- NON_MTRST_TYPE_CL (Non-Motorist Type), shown as column1 below
- MOST_HRMFL_EVT_CL (Most Harmful Event), shown as column2 below

TODO - REFORMAT as table with column1 terms (Bicyclist) vs column2 terms (Collision with Cyclist), etc

Pedestrians - and related users who generally travel at LOW speeds

- Pedestrian in column1, OR Collision with pedestrian in column2
- Electric Personal Assistive Mobility Device User
- Non-Motorized Wheelchair User TODO check for other types of wheelchairs
- Emergency Responder - Outside of vehicle
- Roadway Worker - Outside of vehicle
- Utility Worker - Outside of vehicle

Cyclists - and related micromobility users who generally travel at MEDIUM speeds

- Bicyclist in column1, OR Collision with cyclist (bicycle, tricycle, unicycle, pedal car) in column2
- Hand Cyclist
- Inline Skater
- Non-Motorized Scooter Rider
- Other Micromobility Device User
- Roller Skater
- Skateboarder
- Tricyclist

Other vulnerable users who generally travel at HIGHER speeds OR do not fit either category above OR are unknown

- Other in column1, OR Collision with Other Vulnerable Users in column2
- Motorized Bicyclist in column1, OR Collision with moped in column2
- Motorized Scooter Rider
- Train/Trolley Passenger
- Farm Equipment Operator
- Unknown

We do not intend these columns to be mutually exclusive. For example, if a MassDOT crash recorded both a pedestrian and a cyclist as vulnerable users, both columns would have a value of 1. However, crash records from some local government sources (such as Boston Vision Zero) are mutually exclusive and report only "ped" or "bike" (or "mv" for motor vehicle).


#### TODO UPDATE Known Data Limitations
- **Unreliable timestamps:** Time data across sources varies in reliability. During testing, it may be *possible* that City of Boston Vision Zero data has a 4- or 5-hour time zone shift from Eastern Time to Greenwich Mean Time (UTC). This is why spatial proximity is weighted more heavily than time proximity in the confidence score.
- **Duplicate detection runtime:** The nested-loop duplicate finder is O(n²) in the worst case. It is optimized by sorting on datetime and breaking early, but may be slow on very large datasets.



#### TODO UPDATE -- Jupyter Notebook Dependencies

```
pandas
numpy
requests
matplotlib
```

Install via:
```bash
pip install pandas numpy requests matplotlib
```

Run on local computer:
```bash
pip install jupyterlab
```

Launch on local computer:
```bash   
jupyter lab    
```

### Run map on your local computer
- Requires python3
- Serve the repo as a static site, then open `index.html`.
- Example: type in your terminal:
```bash
python3 -m http.server 8000
```
- Then visit `http://localhost:8000`.
- Note: it will only work by double-clicking if the CSV is located on a remote server, not a local file.

## License

GNU General Public License v3.0
