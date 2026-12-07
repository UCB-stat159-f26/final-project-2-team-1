# Field dictionary for the frozen sources

BPD did not attach field descriptions to these items (see [README.md](README.md)). This dictionary therefore separates three kinds of statements:

- **Documented** — meaning fixed by an external specification cited in the row.
- **Label** — the field name or value is self-describing; we use only its literal wording.
- **Observed** — format and values seen in the 2026-12-07 snapshot; not a statement of BPD's intent.

Only fields used by the project are described in detail. Category meanings that are not documented are not inferred.

## Stops — `stops_2024_current.csv.gz`

One row per **person** stopped. California's Racial and Identity Profiling Act (RIPA, AB 953) requires these stop data; the data elements are defined in California Code of Regulations, title 11, § 999.226. 58 columns; the last header is empty and the column is entirely empty (a trailing comma).

| Field | Basis | Meaning / format |
| --- | --- | --- |
| `LEA_Record_ID` | Documented (RIPA stop identifier) + observed | Identifies the stop; shared by every person in the same stop. Text such as `B00000000024`. 10,650 distinct values. |
| `PersonNum` | Documented (person number within a stop) + observed | `1` for the first person, `2`, `3`, … for additional people in the same stop. |
| `StopDate` | Documented + observed | Date of stop, `MM/DD/YYYY`. No unparseable values in the snapshot. |
| `StopTime` | Documented + observed | Time of stop, `HH:MM`, 24-hour. |
| `TypeOfStopDesc` | Label | `Vehicular Stop` (7,603 rows), `Pedestrian Stop` (3,167), `Bicycle Stop` (161). |
| `LocationType` | Label + observed | How the location was recorded: `LatLonPt` (10,844), `BlkNumber` (47), `HighwayAndExit` (24), `Intersection` (15), `Other` (1). |
| `Latitude`, `Longitude` | Observed | Decimal degrees (WGS 84 assumed, the ArcGIS default). **Published with at most 3 decimal places (≈110 m north–south, ≈90 m east–west); trailing zeros are dropped, so `37.87` means `37.870`.** Missing for 87 rows. |
| `BlockNumber`, `StreetName`, `CrossStreet1`, `CrossStreet2`, `Highway`, `ClosestExit`, `OtherLocationDesc` | Label | Text location components, used only when coordinates are absent. |
| `City` | Label + observed | City of the stop location: `BERKELEY` for 10,492 rows; others include `EMERYVILLE`, `OAKLAND`, `ALBANY`. |

Not used: stop duration, call-for-service and welfare-check flags, school fields, perceived demographics, residence, violation, basis, search, seizure, force, and result fields.

## Collisions — `collisions_2011_current.geojson.gz`

One GeoJSON feature per row of the BPD collision layer (`cleaned_traffic_data`). Whether a row is one collision or one party is examined during event cleaning, not assumed here.

| Field | Basis | Meaning / format |
| --- | --- | --- |
| `ObjectId` | Observed | Layer object identifier, unique. |
| `DateTime` | Observed | Epoch milliseconds (UTC instant); agrees with `Date` and `Time` read as Pacific local time. |
| `Date`, `Time` | Observed | Local date `YYYY-MM-DD` and time `HH:MM:SS`. |
| `Month`, `Year`, `Day_of_Week`, `Hour` | Observed | Numeric parts of the date and time, stored as decimals. |
| `Accident_Location` | Label | Text location, usually `Street & Street`. |
| geometry | Observed | Point in WGS 84 (EPSG:4326), requested explicitly at download. |
| `PCF_Description`, `PCF_Category` | Label | Primary collision factor (California Vehicle Code section and category), as published. |
| `Involved_Objects`, `Party_at_Fault` | Label | Parties as published, e.g. `1 Car, 1 Parked Vehicle`; `Driver`, `Bicyclist`, `Pedestrian`, `Other`, `Object`. |
| `Suspected_Serious_Injury`, `Suspected_Minor_Injury`, `Suspected_Possible_Injury`, `Injury_Severity` | Label | Injury counts and severity label (`No Injury`, `Unspecified Injury`, `Minor Injury`, `Possible Injury`, `Serious Injury`, `Fatal`). |

## Calls for service — `calls_2019_current.csv.gz`

One row per call record. 12 columns; no coordinates are published.

| Field | Basis | Meaning / format |
| --- | --- | --- |
| first column (empty header) | Observed | Row index written by the publisher's export; unique; carries no meaning used here. |
| `Incident Number` | Label + observed | Incident identifier `YYYY-NNNNNNNN`; no duplicates in the snapshot. |
| `CreateDatetime` | Label + observed | Creation time with UTC offset, e.g. `2026-12-05 05:31:03-08:00`. 82 rows are empty (all in 2021). |
| `Call Type` | Label | Code and description, e.g. `CFS T - Traffic Stop`, `CFS 1182 - Non Injury`. |
| `Source` | Label | How the call was received, as published: `Telephone`, `Officer Initiated`, `911 Call`, `OnLine`, and rare values (`Other`, `On View`, `CHP Transfer`, `Cellular`, `Traffic Stop`, …). |
| `Progress`, `Priority`, `Dispositions` | Label | Published status, priority level, and disposition; not used. |
| `Block Address` | Label + observed | Hundred-block address (`2500 PRINCE ST`) or intersection (`SHATTUCK AVE  &  UNIVERSITY AVE`, with doubled spaces). |
| `City`, `ZIP Code` | Observed | `City` is `BERKELEY` on every row, including calls outside Berkeley. |
| `NonBerkeley Address` | Label + observed | Populated for 2,120 rows with a location in another city (e.g. `…, ALBANY`); on those rows `Block Address` is `2100 MARTIN LUTHER KING JR WAY`, so `Block Address` is not the event location there. |
