"""Format answers from the bundled climate normals. Pure text, no I/O."""
from .data import best_months, month_row
from .parser import MONTH_NAMES


def _best_line(place):
    best = best_months(place, 3)
    names = ", ".join(f"{m['month_name']} ({m['comfort_score']}/10)" for m in best)
    return f"Best months for {place['name']}: {names}."


def format_month(place, month):
    row = month_row(place, month)
    lines = [
        f"🌦 {place['name']} in {row['month_name']} "
        f"(comfort score {row['comfort_score']}/10)",
        f"• High {row['high_c']:.1f}°C ({row['high_f']:.0f}°F) · "
        f"low {row['low_c']:.1f}°C ({row['low_f']:.0f}°F)",
        f"• Rain: {row['rain_days']} rain days, {row['rain_mm']:.0f} mm total",
        f"• Humidity {row['humidity_pct']}% · "
        f"sunshine {row['sun_hours_per_day']} h/day",
        _best_line(place),
        f"Full guide: {row['guide_url']}",
    ]
    if place["locality"] and place["locality"] != place["name"]:
        lines.insert(1, f"(Climate normals for {place['locality']}, {place['country']}.)")
    return "\n".join(lines)


def format_best(place):
    lines = [f"🗓 Best time to visit {place['name']} ({place['country']})"]
    if place["locality"] and place["locality"] != place["name"]:
        lines.append(f"(Climate normals for {place['locality']}.)")
    for rank, row in enumerate(best_months(place, 3), start=1):
        lines.append(
            f"{rank}. {row['month_name']} — {row['comfort_score']}/10, "
            f"high {row['high_c']:.1f}°C ({row['high_f']:.0f}°F), "
            f"{row['rain_days']} rain days")
    worst = min(place["months"], key=lambda m: (m["comfort_score"], -m["rain_days"]))
    lines.append(f"Weakest month: {worst['month_name']} ({worst['comfort_score']}/10).")
    lines.append(f"Full guide: {place['guide_url']}")
    return "\n".join(lines)


def format_answer(query):
    if query.kind == "month" and query.month:
        return format_month(query.place, query.month)
    return format_best(query.place)


HELP_TEXT = (
    "Ask me about the weather in 158 destinations, e.g.:\n"
    "• Bali in March\n"
    "• best time to visit Lisbon\n"
    "• /weather Tokyo October\n"
    "• /best Iceland\n\n"
    "Data: WorldWeatherWeb climate normals — https://worldweatherweb.com/"
)
