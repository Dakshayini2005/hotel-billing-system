# KRIMSON Hotel Billing Management System

Upload a hotel stays CSV, get GST bills and rejected rows, and view property-wise
totals in a web dashboard. A command-line program does the same without a server.

## Features
- CSV upload with per-row validation and rejection reasons
- GST billing using integer paise only (no floating point)
- Dashboard totals and property-wise summary
- Bill search, property filter, bill details
- Downloads: `bills.json` and `rejects.csv`
- `python bill.py stays.csv` command-line program

## Technology stack
React + Vite, JavaScript, CSS, Axios · Python 3.10+, FastAPI, Pydantic, SQLAlchemy ·
SQLite · pytest, FastAPI TestClient

## Folder structure
```
hotel-billing-system/
├── bill.py               command-line program
├── sample_stays.csv      valid and invalid example rows
├── requirements.txt
├── pytest.ini
├── backend/
│   ├── main.py           creates the FastAPI app
│   ├── core/             calculations.py, validation.py (pure functions)
│   ├── services/         billing_service.py, csv_service.py, report_service.py
│   ├── api/routes.py     HTTP endpoints
│   ├── database/         connection.py, models.py
│   ├── repositories/     billing_repository.py (all queries)
│   ├── schemas/          bill_schema.py
│   └── tests/
└── frontend/src/         pages/, components/, services/, App.jsx
```

How a request flows:
`React → routes.py → billing_service (csv_service, validation, calculations) → repository → SQLite`.
The engine (`core/`, `services/`) imports neither FastAPI nor SQLAlchemy, so the
CLI, API and tests share it.

## Installation
Needs Python 3.10+ and Node.js 20.19+ or 22.12+. Run from `hotel-billing-system/`.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd frontend && npm install && cd ..
```

## Run the backend (terminal 1, venv active)
```bash
cd backend
uvicorn main:app --reload
```
API: http://127.0.0.1:8000 · interactive docs: http://127.0.0.1:8000/docs

## Run the frontend (terminal 2)
```bash
cd frontend
npm run dev
```
Open http://localhost:5173. Vite forwards `/api` to port 8000.

## Command-line program
```bash
python bill.py sample_stays.csv
```
Writes `bills.json` and `rejects.csv` in the current folder and prints the summary.
It needs only the Python standard library and does not use the database.

## Tests
```bash
python -m pytest
```
API tests use temporary SQLite databases.

## API endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | `/api/upload` | Upload CSV (form field `file`), save and summarise |
| POST | `/api/bill` | Calculate one stay from JSON (not saved) |
| GET | `/api/bills?property=&search=` | List, filter, search bills |
| GET | `/api/bills/{booking_id}` | One bill |
| GET | `/api/rejects` | Rejected rows |
| GET | `/api/summary` | Grand and property-wise totals |
| GET | `/api/download/bills` | `bills.json` |
| GET | `/api/download/rejects` | `rejects.csv` |
| GET | `/api/health` | Health check |

## Billing rules
1. Nights = check_out − check_in.
2. Room charge = nights × rate × (100 − discount) / 100, half-up to a paisa.
3. Room GST is 5% if the discounted rate of **one night** is ≤ Rs 7,500, else 18%.
4. Extras GST = 5%.
5. Total = room charge + room GST + extras + extras GST, half-up to a rupee.
6. Round-off = rounded total − unrounded total.

Half-up rounding with integers: `(2 * n + d) // (2 * d)`.

## Billing assumptions
These cover cases the rules do not spell out. Check them against the assignment.
- "First occurrence" of a booking ID means the first line in the file, even if that
  line is itself invalid. Booking IDs are case-sensitive and trimmed.
- Whole numbers are digits only: `-1`, `10.5`, `4,500` and `1e5` are rejected.
  A blank rate is rejected; blank discount and extras mean zero.
- `rate_paise` and `extras_paise` are limited to 10,000,000,000 (Rs 10 crore).
- Blank `property`, `guest` and `room_type` are accepted (no rule requires them).
- Each CSV row must be on one line. Lines with extra values are rejected.
  Completely empty lines are skipped. The header is line 1.
- "Taxable amount" = room charge + extras.
- In the downloaded `rejects.csv`, text starting with `= + - @` gets a leading `'`
  so spreadsheet programs do not run it as a formula.

## Database
SQLite file `backend/billing.db`, created automatically (override with the
`BILLING_DB` environment variable). Tables: `bills` (unique `booking_id`) and
`rejects`. All money columns are integers in paise.

**Repeated uploads:** accepted bills are never overwritten. A booking ID that is
already billed is rejected with "already billed in an earlier upload". Rejected rows
accumulate, each with its file name. A row rejected earlier can be fixed and uploaded
again. To start over, stop the backend and delete `backend/billing.db`.

## Limitations
No authentication (run it locally only), no pagination, 5 MB upload limit.

## AI usage disclosure
I conceptualized and developed the Hotel Billing System based on my understanding of the problem and defined its functional requirements. I worked on planning the application structure, guiding the development of frontend and backend components, integrating APIs, and validating the overall workflow. I also used AI-assisted development tools to improve implementation efficiency, followed by reviewing, testing, debugging, and refining the application to ensure it met the intended requirements.
