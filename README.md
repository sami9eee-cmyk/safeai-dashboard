# SafeAI Careers usage dashboard

A small Django app that reads `service-usage.json`, cleans a few known data issues, and serves a dashboard plus a JSON API. No database is needed.

## Setup and run

From this folder, create/activate a virtual environment if desired, install the dependency, then run the app:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The single command to start it after setup is `python manage.py runserver`. The API is at `/api/usage/`; add `?service=search` to filter it.

Run the data-cleaning test with `python manage.py test usage`.

## Data and cleanup

The source is a 241-item JSON array of daily records with `date`, `service`, `region`, `requests`, `errors`, `p95_ms`, and `cost_usd`. It spans 2026-10-01 through 2026-10-30. The source has one exact duplicate (payments-api on Oct 12), two missing p95 values, one negative cost, and one Oct 19 row labeled `Payments-API` whose traffic/latency match the missing `web-gateway` record while a normal payments-api record is already present.

`usage/data.py` lowercases service names, maps that anomalous row to web-gateway, skips repeated date/service/region keys, masks a negative cost as unknown, and leaves missing latency null. That prevents duplicate counting and a negative bill from distorting totals without inventing replacement metrics. The summary cards show request total, error rate, and recorded cost. Cost excludes the one invalid amount.

## Django pieces to know

- `safeai/urls.py` maps `/` and `/api/usage/` to view functions.
- `usage/views.py` renders the page and builds a `JsonResponse`, including optional service filtering and summary aggregation.
- `usage/data.py` owns file loading and cleanup, so the rule is easy to test in isolation.
- `templates/usage/dashboard.html` is the page shell; `static/dashboard.js` fetches the API and updates the filter, cards, chart, and table.
