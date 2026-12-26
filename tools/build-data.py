#!/usr/bin/env python3
"""Rebuild data/destinations.json from the WorldWeatherWeb dataset CSV.

Usage: python3 tools/build-data.py [path-to-worldweatherweb-climate-normals.csv]
Defaults to the dataset in the WorldWeatherWeb workspace.
"""
import csv
import json
import pathlib
import sys

DEFAULT = (pathlib.Path.home() / "workspace/worldweatherweb/dataset"
           / "worldweatherweb-climate-normals.csv")


def comfort_score(r):
    """Recalibrated Dec 2026 (daytime-weighted); recomputed here because
    older dataset CSV exports carry pre-recalibration scores. Method:
    https://worldweatherweb.com/guides/how-our-comfort-score-works/"""
    high, low = float(r["avg_high_c"]), float(r["avg_low_c"])
    eff = 0.65 * high + 0.35 * low
    s = 10 - abs(eff - 20.5) * 0.5
    s -= min(3.0, float(r["rain_mm"]) / 55.0)
    s -= min(1.5, float(r["rain_days"]) / 8.0)
    hum = float(r["humidity_pct"])
    s -= max(0.0, hum - 82) / 8.0
    if eff > 26 and hum > 75:
        s -= 0.5
    return max(1, min(10, round(s)))


def build(csv_path):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    places = {}
    for r in rows:
        place = places.setdefault(r["slug"], {
            "slug": r["slug"], "name": r["destination"],
            "type": r["destination_type"], "country": r["country"],
            "locality": r["representative_locality"],
            "latitude": float(r["latitude"]), "longitude": float(r["longitude"]),
            "guide_url": f"https://worldweatherweb.com/weather/{r['slug']}/",
            "months": []})
        place["months"].append({
            "month": int(r["month_number"]), "month_name": r["month"],
            "high_c": float(r["avg_high_c"]), "low_c": float(r["avg_low_c"]),
            "high_f": float(r["avg_high_f"]), "low_f": float(r["avg_low_f"]),
            "rain_mm": float(r["rain_mm"]), "rain_days": float(r["rain_days"]),
            "humidity_pct": int(float(r["humidity_pct"])),
            "sun_hours_per_day": float(r["sun_hours_per_day"]),
            "comfort_score": comfort_score(r),
            "guide_url": r["source_url"]})
    out = []
    for place in places.values():
        place["months"].sort(key=lambda m: m["month"])
        ranked = sorted(place["months"],
                        key=lambda m: (-m["comfort_score"], m["rain_days"], m["rain_mm"]))
        place["best_months"] = [m["month"] for m in ranked[:3]]
        place["worst_month"] = ranked[-1]["month"]
        out.append(place)
    out.sort(key=lambda p: p["name"])
    return {
        "source": ("WorldWeatherWeb climate normals (NASA POWER 2001-2020 "
                   "climatology; sunshine from Meteostat where available, "
                   "otherwise NASA-derived proxy)"),
        "source_url": "https://worldweatherweb.com/",
        "place_count": len(out),
        "best_months_method": ("Ranked by WorldWeatherWeb comfort score (1-10), "
                               "ties broken by fewer rain days, then less rain."),
        "places": out}


if __name__ == "__main__":
    csv_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    data = build(csv_path)
    dest = pathlib.Path(__file__).resolve().parent.parent / "data" / "destinations.json"
    lines = [json.dumps({k: v for k, v in data.items() if k != "places"},
                        ensure_ascii=False)[:-1] + ',"places":[']
    lines += [json.dumps(p, ensure_ascii=False, separators=(",", ":")) + ","
              for p in data["places"]]
    lines[-1] = lines[-1].rstrip(",")
    lines.append("]}")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {dest} ({data['place_count']} places)")
