"""Turn the output of fitparse_min.py into track.json (points + per-km positions).

usage: python fitparse_min.py ACTIVITY.fit fit.json
       python extract_track.py fit.json track.json
"""
import json, sys
o = json.load(open(sys.argv[1])); R = o["record"]; sc = 180 / 2**31
t0 = R[0]["253"]; pts = []
for r in R:
    if r.get("0") is None:
        continue
    alt = r.get("2"); alt = None if alt is None else alt / 5 - 500
    pts.append(dict(t=r["253"] - t0, lat=round(r["0"] * sc, 6), lon=round(r["1"] * sc, 6),
                    d=(r.get("5") or 0) / 100, alt=alt))  # heart rate deliberately not exported
km = []; k = 1
for i, p in enumerate(pts):
    while k <= 21 and p["d"] >= k * 1000:
        km.append(dict(k=k, i=i, t=p["t"], lat=p["lat"], lon=p["lon"], alt=p["alt"])); k += 1
json.dump(dict(pts=pts, km=km), open(sys.argv[2], "w"))
print(len(pts), "points,", len(km), "km markers")
