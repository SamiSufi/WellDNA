# WellDNA — Subsurface Atlas

An interactive, light earth-tone 3D well explorer for the Volve field. It is a real browser-rendered 3D model, not a video. The viewer uses Plotly WebGL with a local software-rendered Canvas 3D fallback when WebGL is unavailable. No external JavaScript CDN is required.

## Deploy to your existing Streamlit app

1. Extract the release ZIP. Upload the contents to the root of the existing WellDNA repository, replacing files with the same names. Keep `volve-surveys-v16.zip` zipped. Include `.streamlit/config.toml` if your upload method supports folders; it supplies the optional consistent native widget theme.
2. Commit changes. Streamlit Community Cloud uses the existing `main` branch and `app.py`; no separate deployment is necessary. Refresh the app after the update.
3. Locally: `python -m pip install -r requirements.txt` and `streamlit run app.py`.

## Features

- Real 26-wellbore survey archive; choose a well, rotate, zoom, pan, reveal survey stations or follow the selected path. Fullscreen is subject to iframe/browser policy; expanded view is attempted as a fallback.
- Connected tube around the surveyed points; selectable colour by MD, TVD, inclination, azimuth or dogleg severity; click visible station markers to inspect values. Positions are joined between measured stations, not an inferred continuous drilling history.
- Light sandstone/ivory interface, procedural lithology textures, independently visible illustrative strata, opposite cutaways, translucent block and well-only mode. Offshore platform and tube diameter are deliberately exaggerated, not actual completion or facility dimensions.
- Historical oil, water and gas charts, time slider and CSV export; upload the existing Volve daily production workbook. It is not bundled because its redistribution terms were not verified. Only exact well-name matches are used.
- Engineering charts and actual survey CSV export. MSL datum and local relative offsets are preserved. No absolute wellhead positioning or cross-well collision analysis.

## Verification for this release

- Python syntax compilation passed (`app.py`, `history.py`).
- Local Chromium browser test passed for the interactive Canvas fallback using an explicitly synthetic 100-station fixture: initial scene, colour selection, cutaway selection, station slider, pan/reset controls, layer toggle, desktop and narrow viewport, no uncaught JavaScript errors.
- Actual production workbook import passed locally: 9,161 filtered daily records, six producing wells, and 1,117,758 barrels reported cumulative oil for 15/9-F-1 C (rounded). The survey archive matches the original uploaded ZIP by SHA-256 and passed archive integrity testing.
- Streamlit and PyArrow are not installed in the local build environment; full server/Parquet integration and the WebGL rendering path require a live smoke test. The release is structured for deployment but is not certified for operational use. The synthetic fixture is not included in the deployment or represented as real well data.

## Data and limitations

Equinor ASA and former Volve licence partners (ExxonMobil Exploration & Production Norway AS, Bayerngas Norge AS), Volve data village, EDM export `Volve F.edm.xml`, standardized by Open Well Data / Daniel Delgado-Uriarte, release 1.6.0. Original survey archive, data README and licence retained. See `DATA_README.md` and `DATA_LICENSE.txt`; original data: https://www.equinor.com/energy/volve-data-sharing. No endorsement. Data licence is separate from application code. Geological strata, seabed texture and facility geometry are educational illustrations, not inferred geological properties or formation tops. No operational, safety, regulatory or investment decisions.
