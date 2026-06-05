# Portfolio Tracker (FastAPI + SQLite)

Single-user portfolio tracker with authentication, transaction-based accounting, live quote refresh, and dashboard charts.

## Run

From the project root, install the CLI into your active virtual environment, then start the app:

```bash
cd portfolio-tracker
python -m pip install -e .
portfolio-tracker run --reload
```

Open `http://127.0.0.1:8000/login`.

## Quick Start (Linux)

```bash
git clone https://github.com/Shreeraj1746/portfolio-tracker.git
cd portfolio-tracker
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
portfolio-tracker create-user --username admin
portfolio-tracker run --reload
```

Open `http://127.0.0.1:8000/login`.

## Quick Start (Windows PowerShell)

```powershell
git clone https://github.com/Shreeraj1746/portfolio-tracker.git
cd portfolio-tracker
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
portfolio-tracker create-user --username admin
portfolio-tracker run
```

Open `http://127.0.0.1:8000/login`.

If script execution is blocked in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

## Common Issues
- Python version: requires Python `3.11+`.
- Port already in use: run `portfolio-tracker run --port 8001` and open `http://127.0.0.1:8001/login`.
- Quote refresh issues: live quotes use `yfinance` and require internet access; stale cached quotes are used when available.

## Features
- USD-only portfolio tracking.
- Username/password login with session auth.
- Asset types:
  - market assets (symbol-based)
  - manual-value assets
- Transaction types: `BUY`, `SELL`, `MANUAL_VALUE_UPDATE`.
- Deterministic position recomputation from transaction history using weighted-average cost basis.
- Dashboard with canonical totals, per-group subtotals, and allocation charts.
- Dashboard and asset detail summaries for both unrealized and realized PnL.
- Baskets as derived overlays on top of canonical assets.
- Charts:
  - portfolio value over time
  - unrealized PnL over time
  - per-asset performance history
  - basket normalized performance
- Quote provider abstraction with default `yfinance` implementation, SQLite caching, and stale-cache fallback.

## Requirements
- Python 3.11+
- Internet access for live quote refreshes (`yfinance`)

## Configuration
- `APP_NAME` (default: `Portfolio Tracker`)
- `SECRET_KEY` (default: `change-me-in-production`)
- `DATABASE_URL` (default: `sqlite:///./portfolio.db`)
- `QUOTE_TTL_SECONDS` (default: `60`)
- `SESSION_COOKIE_NAME` (default: `portfolio_session`)
- `SESSION_HTTPS_ONLY` (default: `false`)
- `SQLITE_BUSY_TIMEOUT_MS` (default: `30000`)
- `SQLITE_JOURNAL_MODE` (default: `WAL`)

Tables are created automatically by startup/management flow if they do not already exist.

## Quote Behavior
- Default provider is `yfinance`.
- Refresh endpoint: `GET /api/quotes?symbols=AAPL,MSFT,BTC`
- Common crypto symbols (for example `BTC`, `ETH`, `SOL`) are mapped to provider `-USD` tickers automatically.
- On provider failure:
  - cached quote is reused and marked stale
  - if no cached quote exists, quote data is unavailable

## Basket Accounting Semantics
- Basket rows are display overlays derived from current member asset rows.
- Basket rows are excluded from canonical portfolio totals and canonical group allocation.
- `basket_assets.weight` is retained only for backward compatibility and is not used for valuation.

## CLI
Primary CLI (installed via `pip install -e .`):

```bash
portfolio-tracker run --reload
portfolio-tracker create-user --username admin
portfolio-tracker purge-archived-assets --older-than-days 30
```

Backward-compatible management script:

```bash
python3 manage.py create-user --username admin
python3 manage.py purge-archived-assets --older-than-days 30
```

## Running Tests
```bash
python -m pytest -q
python -m pytest --cov=. --cov-report=term-missing
```

Test suite covers:
- weighted-average math and invalid transaction handling
- deterministic recomputation and allocation math
- basket CRUD and basket overlay behavior
- chart/series regressions around portfolio, asset, and basket views
- CLI entrypoint and package path resolution

## Project Layout
```text
app/
  routes/         # FastAPI handlers (auth, dashboard, assets, baskets)
  services/       # Pricing and portfolio/accounting logic
  templates/      # Jinja2 templates
  static/         # JS/CSS
  cli.py          # installable CLI entrypoint (portfolio-tracker)
  management.py   # shared management business logic
  config.py
  db.py
  models.py
manage.py         # compatibility management CLI wrapper
tests/
```
