---
title: "How Many Crashes Really Happen in Boston?"
source: "https://bostoncyclistsunion.org/how-many-crashes-really-happen-in-boston"
author:
  - "[[BCU Labs]]"
published: 2026-12-16
description: "A Collaboration by Boston University Spark! and BCU Labs This partnership began with a puzzle: how many crashes really happen in Boston?"
---
![](cover.png)

## A Collaboration by Boston University Spark! and BCU Labs

This partnership began with a puzzle: how many crashes *really* happen in Boston? The [Labs team of the Boston Cyclists Union](https://labs.bostoncyclistsunion.org/) knew that two different government data sources were designed to answer this question, but their results did not neatly line up. On one hand, state and local police reports on all types of crashes are compiled by the [Massachusetts Department of Transportation (MassDOT)](https://apps.crashdata.dot.mass.gov/cdp/home), around 5,500 per year in Boston. On the other hand, Boston Emergency Medical Services ambulance calls to crashes with possible injuries are published by [City of Boston Vision Zero (BVZ)](https://data.boston.gov/organization/vision-zero-boston-program), around 3,500 per year. Of course, many crashes damage only property and cause no injuries. But looking more closely, many BVZ crash injury reports did not appear in the supposedly more comprehensive MassDOT data, which confused us.

Our confusion led us to ask sharper questions. First, how could we merge the MassDOT and BVZ reports — and remove duplicates — to tell us how many crashes *really* happen? Second, how and why do these two different government datasets paint slightly different pictures of traffic violence in Boston? As advocates for safer streets, we also support government accountability and evidence-based decisionmaking, so **accurately counting crashes matters, especially when it involves injuries or fatalities** of pedestrians, cyclists, and automobile passengers. We take to heart the words of public health and data experts who continually remind us: “[What we choose to measure is a statement of what we value… and who we value](https://data-feminism.mitpress.mit.edu/pub/vi8obxh7/release/4#nxk87mil5kj).” Eventually, we discovered that both the state and city governments significantly undercount the real number of crashes in Boston, and those involving pedestrians and cyclists are less likely to appear in the state’s data.

### BU Spark! & BCU Collaboration

To solve this puzzle, BCU reached out to [Boston University Spark!](https://www.bu.edu/spark/), the outreach program of the Faculty for Computing and Data Sciences. Each semester, BU Spark! creates teams of students and support staff to partner with local organizations to answer data questions like ours, to serve both as a real-world experiential learning exercise and a valuable public service. Our partnership initially began in Spring 2026 by cleaning and standardizing MassDOT data for [BCU’s Massachusetts Crash Map](https://labs.bostoncyclistsunion.org/crashes/), then focused in Fall 2026 on this specific question of merging MassDOT and BVZ crash reports.

![](figure0.jpg)

Fall 2026 collaboration between BU Spark! and BCU Labs: (back row) John Bestavros, Ethan Borick, Trent Rice, Ting-Hung (Jimmy) Lee, Justin Lim, (front row) Jack Dougherty (BCU mentor), Sophie Shan and Jihyeon Yun (project managers).

### Merging and De-Duplicating Crash Data

Our big challenge in merging the crash reports from MassDOT and BVZ was the lack of a common identification number. Police officers filed their crash reports one way on the MassDOT system, while EMS workers logged their calls another way on the BVZ system, and the two are entirely separate. But the data held clues to help us identify likely matches. Each crash record contained a timestamp when the agency was notified, and in most cases, the location of the crash (recorded as a street address, nearest intersection, or geocoordinates), as shown in Figure 1.

![](figure1.jpg)

Using these timestamp and location clues, BU Spark! students wrote code to merge the MassDOT and BVZ crashes and remove likely duplicates. But this step was not as straightforward as it seems. First, police and EMS were not always called at the same time, so timestamps may be close but not identical. Second, about 2 percent (509) of the MassDOT crashes had no useful location data so we could not match them to BVZ data; nearly all of these incomplete reports came from State Police (92 percent), not local Boston police. Third, even when crashes included usable locations, police officers and EMS workers sometimes entered different types of data (such as the street address versus the nearest intersection), which produced proximate but not identical matches. To address all of these issues, the students designed a gradient-boosted confidence scoring model that compared thousands of possible pairs of MassDOT and BVZ crashes to identify the most likely matches. Overall, we have high confidence in our matched pairs, which have a median timestamp gap of 6 minutes, and a median location gap of 7 meters.

### Far More Boston Crashes Than Currently Reported

When we merged over 27,000 MassDOT crashes and over 17,000 BVZ crashes in Boston from 2021 to 2025, and then identified and removed likely duplicates, only 15 percent appeared in both datasets. This surprised us because of the magnitude of what each government agency is missing. Over three-quarters of MassDOT police reports did not appear in BVZ, and over two-thirds of BVZ EMS reports did not appear in MassDOT. When we found likely duplicate crashes, we kept the MassDOT entry in the merged total because the state database contains richer details and is considered the more comprehensive source. But adding 11,758 non-duplicated BVZ EMS reports to the 21,355 non-duplicated MassDOT police reports yielded in a combined total of 38,973 crashes in Boston from 2021 to 2025, or **43 percent more than MassDOT data alone**, as shown in Figures 2 and 3. On their own, neither the state nor the city data shows the full picture of street safety in Boston.

![](figure2.jpg)

![](figure3.jpg)

**Both the state and city data undercount the number of crashes that really happen in Boston.** Each year, BVZ EMS reports over 3,000 crashes, and MassDOT police reports nearly 6,000 crashes inside the city boundaries. But our non-duplicated combined total found around 7,800 crashes per year. Trends in our crash data vary over time depending on your starting point. We began our data collection in 2021 to reduce the impact of the pandemic, so when counting from 2021 to 2025, police-reported MassDOT crashes rose 37 percent while EMS-recorded BVZ crashes fell 13 percent. However, in our conversations with MassDOT and BVZ officials we learned that Boston police crash reporting methods significantly improved beginning around 2022. So if looking solely from 2022 to 2025, both of those trend lines are flatter, as shown in Figure 4.

![](figure4.jpg)

### Who’s Missing in the MassDOT Data?

When looking at the mode of transportation in our merged records, we found most of Boston’s crashes involving cyclists or pedestrians appear only in the BVZ EMS data (71 and 68 percent, respectively), not the MassDOT police data. In other words, MassDOT did not include 1,218 crashes involving cyclists and 1,857 crashes involving pedestrians from 2021 to 2025. In contrast, MassDOT police reports were more likely to count vehicle-only crashes than BVZ data, as shown in Figure 5. The higher share of vehicle-only crashes in MassDOT data makes sense because it includes State Police (who report crashes on interstate and state highways) as well as local Boston police (who report crashes on city streets). Also, we understand that when State Police arrive at vehicle-only crashes with possible injuries on interstate and state highways, they may call a different ambulance service other than Boston EMS. Still, the large gap between cyclist and pedestrian crash reports in BVZ compared to MassDOT is striking.

![](figure5.jpg)

We also examined where EMS-only crash reports tend to be located in Boston, and identified two neighborhoods where geographic patterns stood out. In Roslindale, 54 percent of merged total crashes appear only in EMS data, and in Roxbury that figure was 52 percent. Both of these figures are higher than the citywide total of 43 percent of EMS-only crashes in our merged data, as shown in Figure 6. While it’s possible that other Boston neighborhoods are more likely to include interstate and state highways (where State Police crash reports are more likely to appear in MassDOT than BVZ data), our study did not involve a detailed spatial analysis to test these hypotheses.

![](figure6.jpg)

### Why Two Databases Look Different

Why do MassDOT police reports and BVZ EMS reports present such different pictures of crashes in Boston? While these two public datasets are limited in what they reveal due to individual privacy restrictions, we gained more insights from our conversations with MassDOT and Boston Vision Zero officials who commented on our work, which partially but do not completely explain differences. To be clear, the MassDOT and BVZ datasets were designed with different purposes and are subject to different regulations, the most important being how each defines a “crash.”

MassDOT follows the federal guidelines set by the [Fatality Analysis Reporting System](https://www.nhtsa.gov/crash-data-systems/fatality-analysis-reporting-system) (FARS), which defines a “crash” as involving an operated motor vehicle on a *public* roadway. But the [BVZ Action Plan 2026](https://www.boston.gov/departments/transportation/vision-zero) (pp. 9-10) defines a “crash” more broadly as all documented Boston EMS responses to incidents involving motor vehicles, pedestrians, and cyclists (but currently not e-bikes, mopeds, or motorized scooters), on *all* streets, paths, and parking lots in the city, including those under the jurisdiction of other agencies. Based on our conversations with MassDOT and BVZ officials, we understand that the following scenarios are coded differently:

- If a motor vehicle driver injures a pedestrian in a grocery store parking lot in Boston, and Boston EMS is called to the scene, this incident would NOT appear in MassDOT (because privately-owned parking lots are not public roadways) but it would appear in BVZ.
- If a motor vehicle injures a pedestrian on a state highway, and State Police call an ambulance service other than Boston EMS, this incident would appear in MassDOT, but would NOT appear in BVZ (because only Boston EMS records are counted for non-fatal crashes).
- If a cyclist is injured by being “doored” by a person stepping out of a parked car, or by hitting a pothole in the street, those incidents would NOT appear in MassDOT (because no “operated motor vehicle” was involved) but would appear in BVZ (if Boston EMS responded to the scene).

Overall, we understand that different reporting standards create many unmatched records in the MassDOT and BVZ datasets. Yet we do not believe that these divergent standards fully explain the gap between the two official crash databases. Our primary reason to look more deeply into this issue is because nearly 7 out of 10 of the combined total of cyclist and pedestrian crashes in Boston from 2021 to 2025 appeared only in BVZ EMS responses, not MassDOT police reports. We agree that some of the 1,218 crashes involving cyclists with injuries probably were caused by “dooring” and potholes, but most likely not all. Similarly, some of the 1,857 crashes involving pedestrians with injuries probably happened in privately-owned parking lots, but probably not all. In addition, we wonder how many of the 509 unlocated MassDOT crashes we might have matched if those police reports had contained usable location data. But nearly all (92 percent) of those non-geocoded crashes came from State Police, not local Boston police, so probably few would have been matched with BVZ EMS records.

How many crashes *really* happen in Boston? Based on our semester of work with the best available data for 2021-2025, our non-duplicated combined total of 39,973 crashes is significantly higher than the 27,215 MassDOT or 17,618 BVZ reported separately. Put another way, our process for matching and removing duplicates resulted in 43 percent more crashes than MassDOT data alone. Furthermore, while MassDOT data is believed to be more comprehensive and widely used in roadway planning, it overlooks 11,578 non-duplicated BVZ EMS responses to crash scenes that involved possible injuries. **Correctly counting crashes — especially where emergency medical services are called to the scene — matters for improving street safety for everyone in Boston and beyond.**

*For more details about data and code created by BU Spark! students with BCU Labs mentor Jack Dougherty, see this public GitHub repository* [*https://github.com/picturedigits/mass-crash-map/#data*](https://github.com/picturedigits/mass-crash-map/#data)
