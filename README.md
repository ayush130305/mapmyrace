# Map My Race

A 3D, in-browser replay of the **IndianOil WNC Navy Half Marathon** course in Mumbai, built from a real Garmin recording of the 23 Nov 2025 race.

**Live page:** https://ayush130305.github.io/mapmyrace/

## Pages

- `/` – Navy Half Marathon 3D replay
- `/valencia/` – Valencia Marathon 2026 finish predictor and 3D race sim (official route, start waves, km 25 / 5:30 / 3:15 pm cutoffs, up to 6 runners, share link)
- `/oman/` – IRONMAN Oman 2026 finish predictor and 3D race sim (official course GPX, swim/bike/run inputs, cutoffs, up to 6 athletes, share link)

## What it does

- **3D city map** of south Mumbai: buildings, roads, parks, trees, beaches and the sea, from OpenStreetMap. It has a day look and a night look that follow your system theme.
- **The real course:** Cross Maidan → Mayo Road → M.K. Road → SVP Road → Hughes Road → Kemps Corner → Peddar Road → Tardeo Road → Lala Lajpatrai Marg → turnaround on Worli Sea Face, then the same way back. There's a flag at every km, and the route line is coloured by pace.
- **Your goal:** enter a finish time, an average pace or a pace for each km. Pacing can be even, a negative split or "follow the course" (slower on the Peddar Road climb).
- **Ghost run:** type the finish time of your last race and fine-tune each km, upload a GPX/TCX/FIT file, or paste your splits. The ghost runs on the course next to your goal.
- **Replay:** play everyone together at 30–300× speed, with live gaps to your goal and a camera that can follow any runner.

The page runs fully client-side, with nothing to install. Goals and ghosts are saved only in your own browser.

## Rebuilding the data

```bash
pip install shapely
python tools/fitparse_min.py ACTIVITY.fit fit.json
python tools/extract_track.py fit.json track.json
# download OSM data for the area into osm/osm.json (Overpass API, bbox 18.918,72.798,19.006,72.842)
python tools/build_geo.py .          # writes geo.json from osm/osm.json + track.json
cp geo.json data/geo.json
python tools/build_page.py           # writes index.html from src/viewer_template.html + data/geo.json
```

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the Open Database License (ODbL).
3D rendering by [three.js](https://threejs.org/).
