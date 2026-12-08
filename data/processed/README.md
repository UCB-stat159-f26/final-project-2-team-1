# Prepared event tables

`python -m berkeley_traffic.events` verifies the frozen source checksums and writes
three event tables for January 2024–December 2025. The disjoint input-row audit is
`outputs/audits/event_preparation.csv`. Data outside the study window are preserved
in raw snapshots but excluded here. These tables do not yet imply spatial eligibility.

Stops count unique agency stop IDs after restricting to the recorded vehicular
category and Berkeley location city. Conflicting event-level fields or stop types
exclude the entire identifier. Additional people in one event do not add stops.
Calls count incident IDs; records with a non-Berkeley address are excluded because
their Berkeley block address may be an administrative placeholder.

Collision units are distinct layer records. In the study window there are 1,661
records and no exact duplicate non-ID attributes; the Involved_Objects field
summarizes multiple parties within a row. This supports using a row as the event
unit but does not independently establish unique case IDs, which are unpublished.
Different IDs at the same date/location are retained, not heuristically collapsed.

Only event IDs, timestamps, locations, and call source/type labels needed for the
audit are retained. Public/non-collision call eligibility is unknown: literal
labels do not establish a complete classification. Use total calls for the
planned demand analysis, disclose overlap, and do not claim a verified subset.
