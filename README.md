# IoT Livestock Telemetry ETL Pipeline
**| Python | Pandas | SQLite / PostgreSQL | Streamlit**

Batch ETL demonstration for synthetic livestock collar telemetry. It ingests, validates, normalizes and deduplicates readings, quarantines rejected events, persists curated records and displays basic herd telemetry.

## Features
- CSV ingestion and required-column validation.
- Numeric normalization and UTC timestamp parsing.
- Quarantine of invalid animal IDs, malformed timestamps and duplicate animal/timestamp events.
- Temperature anomaly flags with original readings preserved; no silent herd-average substitution.
- Activity quality flags for missing/negative activity and non-integral step counts.
- Curated CSV, rejected-record report and ETL metrics.
- SQLite loading out of the box; optional PostgreSQL using SQLAlchemy and psycopg.
- Streamlit dashboard, Docker configuration, automated tests and GitHub Actions workflow.

**All bundled telemetry is synthetic.** Temperature thresholds are engineering defaults, not veterinary diagnostic rules. This is a batch ETL demonstration, not a live streaming or diagnostic system.

## Architecture
`CSV → ingestion → normalization → validation → deduplication → curated / quarantine / metrics → SQLite or PostgreSQL → dashboard`

## Windows setup (PowerShell)
Python 3.10+:
```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the pipeline
```powershell
$env:PYTHONPATH = "src"
python generate_mock_data.py
python -m livestock_etl.cli
```
Outputs: `data/processed/curated_livestock_telemetry.csv`, `data/processed/etl_run_metrics.csv`, `data/quarantine/rejected_records.csv`.

Load to default SQLite:
```powershell
python -m livestock_etl.cli --load-db
```
The loader appends records. Use a fresh database or remove `data/livestock_telemetry.db` before loading the same batch again.

## Dashboard
```powershell
streamlit run app.py
```

## Tests
```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```
Or `pytest -q`.

## PostgreSQL
Create the target database, install full requirements, then set:
```powershell
$env:DATABASE_URL = "postgresql+psycopg://postgres:password@localhost:5432/livestock"
$env:PYTHONPATH = "src"
python -m livestock_etl.cli --load-db
```
Keep credentials outside source control.

## Docker
```powershell
docker compose build
docker compose run --rm livestock-etl
```

## Limitations
No physical collar, MQTT broker, cloud IoT platform, streaming processor or veterinary system is connected. Production deployment additionally requires device authentication, schema governance, secure secrets, idempotent database writes, observability, retention/backfill policies and domain-reviewed alert thresholds.
