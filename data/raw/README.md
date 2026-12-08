# Frozen BPD source snapshots

These files are the analysis inputs. They are copies of official Berkeley Police Department (BPD) datasets from the [BPD Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search), retrieved on 2026-12-07 UTC (2026-12-06 Pacific). Routine runs read these files and never download data.

| Source | ArcGIS item | Stored file | Records | Content SHA-256 |
| --- | --- | --- | --- | --- |
| Berkeley PD Stop Data (2024 - Current), CSV | [078f7d987228453ca30cf7a99311d8de](https://www.arcgis.com/home/item.html?id=078f7d987228453ca30cf7a99311d8de) | `stops_2024_current.csv.gz` | 10,931 person rows | `52eecf738f20…` |
| Collision Data (2011 to Current), feature service | [fcb1720b81844fed9d2212ffe2f35c74](https://www.arcgis.com/home/item.html?id=fcb1720b81844fed9d2212ffe2f35c74) | `collisions_2011_current.geojson.gz` | 16,639 features | `e4ebbf2dfcf3…` |
| Berkeley PD Calls for Service (2019 - Current, CSV) | [272dfb0d5c5144679368fb2f97422a35](https://www.arcgis.com/home/item.html?id=272dfb0d5c5144679368fb2f97422a35) | `calls_2019_current.csv.gz` | 362,868 rows | `a7dc765a9fe3…` |

[`manifest.json`](manifest.json) holds the full checksums, download URLs, retrieval timestamps, and the publisher's item metadata (owner `gis_apiservice_pd`, creation/modification times, published size). Field meanings are in [DICTIONARY.md](DICTIONARY.md).

## How the snapshots were made

- **CSV items** (stops, calls) were downloaded byte-for-byte from the item's `/data` endpoint. The downloaded calls file is 58,841,554 bytes, equal to the size the publisher lists for the item.
- **The collision layer** has no file download. Every object ID was listed, then all 16,639 features were requested in pages of 1,000 as GeoJSON in WGS 84 (EPSG:4326); the download is checked against the server-reported count. Attribute values are kept as served, so `DateTime` remains epoch milliseconds.
- Each file is gzip-compressed with a fixed header, so identical content gives identical bytes. `source_sha256` is the checksum of the uncompressed content as served; `stored_sha256` is the checksum of the committed `.gz` file.

Verify the files with `make data-verify`. Replace them with fresh downloads only deliberately, with `make data-refresh`; a refresh changes the analysis inputs and requires updating this record and the audits.

## Reporting coverage

`python -m berkeley_traffic.coverage` checks each source's schema and writes [`outputs/audits/source_monthly_coverage.csv`](../../outputs/audits/source_monthly_coverage.csv). A month passes the preliminary screen if the observed span includes it, its count is at least half the study-window median, and it has no run longer than seven days without observations. This detects possible gaps, not complete reporting: genuine low activity can also fail a screen. `reporting_complete` remains `unknown` without independent evidence. Downstream eligibility must state its snapshot-coverage assumption explicitly. All 24 study months pass the screening rule in this snapshot.

| Source | Valid event dates in file | Study-month records (min) | Records without a valid date |
| --- | --- | --- | --- |
| Stops (all stop types, person rows) | 2024-01-01 to 2026-05-26 | 221 | 0 |
| Collisions | 2007-12-03 to 2026-11-01 | 51 | 101 (date and time both empty) |
| Calls | 2021-01-01 to 2026-12-05 | 4,515 | 82 (all 2021 incident numbers) |

Despite its title, the calls CSV begins in 2021, not 2019; this does not affect the study window. The study window is retained provisionally for analysis of recorded events, subject to geographic and event-quality audits.

## Item selection

The research design names these three items. Several similarly titled items exist in the same organization. For calls, `272dfb0d…` is the only "2019 - Current" calls CSV still being updated (modified 2026-12-06); `9cd12b63…` and `db6aa90b…` stopped updating in 2024 and 2022, and the calls feature-service tables are not substitutes. The stop CSV is the current RIPA-format release; earlier stop periods use different schemas and fall outside the study window.

## Terms of use

At retrieval, none of the three items carried license text or access/use constraints (`licenseInfo` and `accessInformation` were empty), and the Transparency Hub's "Terms of Use" link was a placeholder without a target. No license is therefore stated by the publisher. These records are published publicly by the City of Berkeley Police Department; this project redistributes unchanged copies for reproducibility, credits BPD as the source, and does not relicense them. The project's own license does not apply to these files.
