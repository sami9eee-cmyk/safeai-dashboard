from collections import defaultdict

from django.http import JsonResponse
from django.shortcuts import render

from .data import load_usage


def dashboard(request):
    return render(request, "usage/dashboard.html")


def usage_api(request):
    rows = load_usage()
    service = request.GET.get("service", "").strip().lower()
    if service:
        rows = [row for row in rows if row["service"] == service]

    requests = sum(row["requests"] for row in rows)
    errors = sum(row["errors"] for row in rows)
    costs = [row["cost_usd"] for row in rows if row["cost_usd"] is not None]
    daily = defaultdict(lambda: {"requests": 0, "errors": 0, "cost_usd": 0.0, "cost_rows": 0})
    for row in rows:
        day = daily[row["date"]]
        day["requests"] += row["requests"]
        day["errors"] += row["errors"]
        if row["cost_usd"] is not None:
            day["cost_usd"] += row["cost_usd"]
            day["cost_rows"] += 1

    services = sorted({row["service"] for row in load_usage()})
    return JsonResponse({
        "services": services,
        "filter": service or None,
        "summary": {
            "requests": requests,
            "errors": errors,
            "error_rate_pct": round(errors / requests * 100, 2) if requests else 0,
            "cost_usd": round(sum(costs), 2),
        },
        "daily": [{"date": date, "requests": values["requests"],
                   "errors": values["errors"],
                   "cost_usd": round(values["cost_usd"], 2)}
                  for date, values in sorted(daily.items())],
        "rows": rows,
    })
