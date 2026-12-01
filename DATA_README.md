---
license: other
pretty_name: "Volve field (Norwegian North Sea): definitive directional surveys of 26 wellbores from the EDM well engineering database (Equinor, Volve data village), standardized (Open Well Data)"
tags:
- well-data
- geoscience
- petroleum-engineering
- open-well-data
- directional-survey
---

# Volve field (Norwegian North Sea): definitive directional surveys of 26 wellbores from the EDM well engineering database (Equinor, Volve data village), standardized (Open Well Data)

Standardized copy of Volve data village (Equinor ASA and the former Volve licence partners): EDM export «Volve F.edm.xml» (Landmark EDM 5000.14), definitive surveys, from the original data at https://www.equinor.com/energy/volve-data-sharing.

This is a **standardized copy** prepared by Open Well Data (release 1.6.0). The original data is at https://www.equinor.com/energy/volve-data-sharing.

## What was changed

- The definitive survey of each wellbore in the EDM export «Volve F.edm.xml» (table CD_DEFINITIVE_SURVEY_HEADER with phase ACTUAL and is_definitive Y; 26 of the 110 survey headers) mapped to the Open Well Data `survey` schema: one row per station, 4,452 rows, ordered by official wellbore name and station sequence (`source_row` = sequence_no of the station in the EDM + 1, because sequence_no starts at 0).
- Measured depth, published TVD and published north and east offsets from ft to m, as published: the EDM stores feet (the rotary table of the F wells, 180.118 ft, is the 54.9 m datum of the Volve well picks) and gives depths from the system datum of the project, Mean Sea Level (see Known issues); inclination and azimuth in degrees as published. TVD, north and east are also recomputed by minimum curvature from the first station, starting from its published TVD and offsets (not from zero), and the dog-leg severity is recomputed in deg/30 m (equal to the EDM value converted).
- Wellbore names: the official name of the EDM (well_legal_name, e.g. «NO 15/9-F-1 A») in `source_well_name` and without the prefix «NO » in `source_well_id`; the wellbore name of the EDM (e.g. «F-1 A», «19 SR», «15/9-F-11 A», «F-15A») is kept in `survey_id`. Keys: the Sodir key `NO:NPDID:<id>` for the wellbores in sodir-v15 (15/9-19 S, SR, A, B), otherwise `NO:EQUINOR-VOLVE:<name>`, the same keys as volve-tops-v16.
- `depth_reference` says MSL and gives the rotary table elevation of the well from the EDM (180.118 ft = 54.9 m for the F wells; «RT #2» 82.021 ft = 25.0 m for 15/9-19, not marked as default); `reference_elevation` is 0 (MSL). No depth is shifted.
- Not carried: the planned and prototype surveys (47 PLAN and 37 PROTOTYPE headers), the surveys of the individual runs (CD_SURVEY_STATION), covariances, error ellipses and casing radius, the EDM dog-leg severity (deg/100 ft; recomputed instead), and the user names and application fields of the database. No value filtered or corrected.

## Tables

| table | rows | schema | columns with no value in this source |
|---|---:|---|---|
| `survey` | 4,452 | Open Well Data 1.5.0 `survey` | `crs`, `x`, `y` |
| `well_links` | 49 | Open Well Data 1.5.0 `well_links` | — |

Schemas: every table has a fixed set of columns (the same for every source), so columns the source does not provide are present and empty. Units in this package: m, deg, deg/30m. Each table has a `.provenance.json` (also inside the Parquet metadata, key `owd:provenance`) with the original name and unit of every column, the factor applied, the columns not carried and why, and the sha256 of the original file. `source_file` and `source_row` give the original file and the row of every record (data row, or spreadsheet row where the provenance says so).

## Links to Open Well Data wells

- `well_links`: 24 of the 26 wellbores to volve-tops-v16 (same official name and key; 15/9-19 S and 15/9-F-9 A are not in volve-tops-v16), to the folder of volve-well-logs of Open Well Data 1.4.0 with the same name (`file_name`) and, for 15/9-19 S, SR, A and B, to sodir-v15 (`name_normalised`).

## Quality checks

- Row count: the 4,452 stations of the 26 definitive surveys are all in `survey` (one count per wellbore checked).
- Value by value: measured depth, inclination, azimuth, published TVD, north and east offsets and sequence number of every station compared with the original, read again with a separate parser (regular expressions line by line, without the XML library of the recipe), with the conversions written apart; minimum curvature recomputed with a separate implementation: 44,546 comparisons (10 values per station plus one station count per wellbore), 0 differences.
- Reproducible: rebuilt from the original file into a separate folder, every Parquet and provenance file has the same sha256.
- Open Well Data confidentiality scan (over text files, Parquet metadata and every text value), machine paths and forbidden words, run on the package files before zipping and again on the final zip: 0 hits.

## Known issues

- Azimuths are referred to true north. In the 21 15/9-F wellbores this is inferred: azimuth minus the grid convergence of the well (about -0.95 degrees, CD_WELL) gives round values, the values entered in grid north (e.g. 15/9-F-10: 122.181986 - (-0.948014) = 123.130000), and the published offsets recompute exactly with these azimuths (grid azimuth = true azimuth - convergence). In the 5 15/9-19 wellbores the values were not entered in grid north (azimuth minus 0.008 deg gives round values) and the published offsets differ by up to 1.03 m from the recomputed ones; rotating them by the convergence would be wrong by tens of metres. The well positions are given in the EDM (CD_WELL, UTM zone 31N, ED50, in ft) but are not carried; `x` and `y` are empty.
- Depths are from MSL, the system datum of the EDM project, not from the rotary table: md and tvd are about 54.9 m (F wells) or 25.0 m (15/9-19) smaller than in the logs and in volve-tops-v16 (checked against 314 picks of volve-tops-v16: the 54.9 / 25.0 m offset is unambiguous; residual median 3 cm, up to 0.95 m, as the picks come from another trajectory). Add the rotary table elevation given in `depth_reference` to compare. The first station of each survey is at the water depth of the EDM (91 m in the F wells, 84 m in 15/9-19).
- The definitive survey of a sidetrack starts at the seabed and repeats the stations of its parent wellbore above the kick-off (e.g. 15/9-F-1 A repeats the 74 upper stations of 15/9-F-1; 15/9-19 A, B and BT2 repeat the 209 upper stations of 15/9-19 SR); do not count them twice.
- Recomputed against published: TVD differs by up to 0.142 m and the horizontal position by up to 1.03 m (the largest differences are in the 15/9-19 wellbores); both are carried.
- These are the definitive surveys of the well engineering database. The real-time trajectories of the WITSML data of Volve (MWD runs) are a different source and are not carried here; for 15/9-F-12 they have other stations and values.

## Licence

Licence scope: this standardized copy, data included, is distributed under the Equinor Volve data licence of the source (the Equinor Volve data licence (Equinor HRS terms and conditions for licence to data - Volve)); the standardization, structure and documentation by the author are offered under the same terms.

This standardized copy is licensed under the Equinor Volve data licence (https://www.equinor.com/content/dam/statoil/documents/what-we-do/Equinor-HRS-Terms-and-conditions-for-licence-to-data-Volve.pdf), as the source requires; the licence does not allow selling the data. The original data is licensed under the Equinor Volve data licence (Equinor HRS terms and conditions for licence to data - Volve) at its source; credit its provider as well as Open Well Data. © 2026 Daniel Delgado-Uriarte for the standardization. Provided as is, without warranty; values reproduced as reported by the source; not for regulatory, legal, safety or investment decisions; not affiliated with or endorsed by the data provider. Terms: https://openwelldata.org/terms/

Original data: the Equinor Volve data licence (Equinor HRS terms and conditions for licence to data - Volve) (https://www.equinor.com/content/dam/statoil/documents/what-we-do/Equinor-HRS-Terms-and-conditions-for-licence-to-data-Volve.pdf). The data may be used, copied and shared under the Equinor terms, but not sold; the same licence applies to this copy, as to volve-well-logs of Open Well Data 1.4.0. Not endorsed by Equinor or the former Volve licence partners.

Attribution required by the source: Equinor ASA and the former Volve licence partners (ExxonMobil Exploration & Production Norway AS, Bayerngas Norge AS). Volve data village: EDM export «Volve F.edm.xml». https://www.equinor.com/energy/volve-data-sharing (Equinor Volve data licence). Changes: see README.

Source files obtained on 19 Oct 2026 (CDT) at the latest. This copy reflects the source as it was then; the source may have been updated or corrected since, so check it for current information.

Rows: 4,452 in 1 data table, plus 49 rows in `well_links`.
