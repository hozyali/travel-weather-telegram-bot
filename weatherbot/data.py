"""Load the bundled WorldWeatherWeb climate normals (158 places x 12 months)."""
import json
import pathlib

DATA_PATH = pathlib.Path(__file__).resolve().parent.parent / "data" / "destinations.json"


def load_places(path=DATA_PATH):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return data["places"]


def best_months(place, count=3):
    ranked = sorted(place["months"],
                    key=lambda m: (-m["comfort_score"], m["rain_days"], m["rain_mm"]))
    return ranked[:count]


def month_row(place, month):
    return place["months"][month - 1]
