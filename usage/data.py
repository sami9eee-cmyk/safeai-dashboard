"""Load and clean the small, file-backed usage dataset."""
import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "service-usage.json"


def load_usage(path=DATA_FILE):
    """Return normalized rows, dropping exact duplicates and masking bad cost."""
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    cleaned = []
    seen = set()
    for original in rows:
        row = dict(original)
        # This mislabeled row fills web-gateway's Oct 19 gap; its volume and
        # latency match that service, while payments-api already has a row.
        if row["service"] == "Payments-API" and row["date"] == "2026-10-19":
            row["service"] = "web-gateway"
        else:
            row["service"] = row["service"].lower()

        key = (row["date"], row["service"], row["region"])
        if key in seen:
            continue
        seen.add(key)

        # A negative bill is not a valid usage cost; preserve the row's other
        # metrics and expose cost as unknown rather than subtracting it.
        if row["cost_usd"] < 0:
            row["cost_usd"] = None
        cleaned.append(row)
    return sorted(cleaned, key=lambda row: (row["date"], row["service"]))
