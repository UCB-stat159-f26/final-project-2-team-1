# Frozen geographic references

`manifest.json` records exact URLs, selected fields, retrieval timestamps, counts,
checksums and metadata hashes. `python -m berkeley_traffic.references` verifies
local files; `--refresh` is an explicit network operation. GeoJSON uses EPSG:4326.
Every downloaded object ID is checked for completeness and uniqueness.

- `city`: City of Berkeley published boundary, City_of_Berkeley_Boundary layer 0.
- `streets`: City Street_Centerline layer 0, including named street segments and
  both sides' address ranges. Only matching fields are downloaded.
- `intersections`: City StreetIntersection layer 0, including constituent names.
- `tracts2020`: US Census Bureau TIGERweb Census2020 Census Tracts layer 6, Alameda
  and Contra Costa counties. This fixes the tract vintage rather than using a
  current Census boundary that could change during reproduction.

The city GIS service root is
https://services1.arcgis.com/IYiCpZoSIq9lAxi8/arcgis/rest/services/ .
Census source is
https://tigerweb.geo.census.gov/arcgis/rest/services/Census2020/tigerWMS_Census2020/MapServer/6 .
Published service metadata and attribution are stored alongside each snapshot.
No project license overrides the source publishers' terms.

City references are a current snapshot, not historical confirmation of every
2024–2025 address. Unmatched addresses stay unmatched. The study uses tracts with
at least half their polygon area inside the city, then clips them to that city.
This excludes neighboring-city slivers and the mostly offshore tract. An inclusion
CSV lists fractions for every intersecting tract; events outside the selected
tracts remain explicit exclusions. This operationalizes the neighborhood proxy
without adding tiny neighboring fragments as separate neighborhoods.
