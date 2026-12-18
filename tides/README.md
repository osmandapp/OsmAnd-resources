# Tide gauges

`tide_stations.bin` holds the harmonic constants of 2355 tide gauges for the OsmAnd Tides plugin
(osmandapp/OsmAnd#16374). The app predicts the water level and the high/low water times offline from them.
The Android build copies the file into the app assets (`tides/tide_stations.bin`).

Source: **TICON-3** — Hart-Davis, M. G., Dettmering, D., Seitz, F. (2022): TICON-3: Tidal Constants based on
GESLA-3 sea-level records from globally distributed tide gauges including gauge type information (data).
PANGAEA, https://doi.org/10.1594/PANGAEA.951610 — licence CC BY 4.0. The app shows the attribution under the tide chart.

To rebuild (TICON-3 changes rarely; rebuild only when a new release appears):

```
curl -L "https://doi.pangaea.de/10.1594/PANGAEA.951610?format=textfile" -o ticon3.zip
unzip ticon3.zip -d ticon3
python3 pack_tide_stations.py ticon3/TICON_3.txt tide_stations.bin
```

The script documents the selection (no lake gauges, no gauges with almost no tide, one gauge per ~1 km)
and the binary format.
