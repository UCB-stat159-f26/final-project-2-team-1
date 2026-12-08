# Geographic assignment and limits

All reproduction uses the frozen city street/intersection and Census2020 layers;
there are no live geocoding calls. The cache records every distinct input location,
match status, method, coordinates and an uncertainty distance. Reference URLs,
metadata, fields and hashes are in `data/reference/manifest.json`.

The study includes 2020 tracts with at least 50% of their polygon area inside
Berkeley and clips them to the city boundary. This excludes tiny neighboring
fragments and the predominantly offshore tract. `tract_inclusion.csv` reports
all intersecting tracts and fractions. This is a documented refinement of the
original intersecting-tract proposal; event counts in excluded areas are audited.

Matching prefers published valid coordinates. Points outside the city are excluded,
not moved back inside using an address. Missing or invalid coordinates can use an
exact match against official city references. Case, whitespace, street suffixes,
numeric/word ordinal street names and the published MLK/M L KING JR/MARTIN LUTHER
KING JR variants are standardized. There is no fuzzy name matching. The city
intersection fields STREET1O8 and STREET2O8 contain constituent names; the other
fields are combined aliases and are not treated as separate streets.

Hundred-block addresses use the city segments with overlapping address ranges.
Their midpoint approximates the published block location. If candidate midpoints
fall in different tracts, the address is rejected as ambiguous. Duplicate
intersection candidates more than 30 metres apart are also rejected. The cache
preserves rejected inputs and match reasons; it is regenerated from frozen
references by the geographic build.

A nominally assigned location can still be uncertain. Stop coordinates are
published at roughly 0.001 degree precision, so the sensitivity radius is 75 m.
Collision points use 20 m as an operational sensitivity distance, not a verified
measurement-error bound. Intersections use 20 m. Block-match uncertainty covers
the candidate segments plus 20 m. If that uncertainty intersects a tract or city
boundary, `boundary_ambiguous` is true. Exact multiple-tract hits are excluded.
A separate strict panel excludes all flagged locations.

The panel describes geographically matched recorded events, not every event in
Berkeley. Missing and ambiguous locations are nonrandom, particularly along
major streets that coincide with tract boundaries. Assignment rates and boundary
flags must be reported by source and month. The calls adjustment is therefore
service demand among matched records; it is not a validated citywide demand or
traffic-volume measure. Interpret discrepancies between the primary and strict
panels as sensitivity to spatial measurement and sample selection.

Distance calculations use WGS84 / UTM zone 10N (EPSG:32610) to avoid machine-dependent optional NAD83 datum grids. Cached geographic coordinates are serialized to eight decimal places and published tract geometry to a 1e-9 degree grid; this stabilizes file bytes and does not imply that the source is accurate to that precision. Area fractions are clipped to [0,1] and reported to nine decimal places.
