![CI](https://github.com/LoubnzCode/SoFlo-Real-Estate-Tracker/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11-blue)
![dbt](https://img.shields.io/badge/dbt-1.12-orange)
![PostgreSQL](https://img.shields.io/badge/postgres-16-336791)

# SoFlo Real Estate Tracker

An end-to-end data pipeline and dashboard tracking residential home sales across **Broward, Miami-Dade, and Palm Beach** counties, built on public Florida Department of Revenue tax roll data and Federal Reserve mortgage rates.

**[Live demo →](https://your-app.streamlit.app)** <!-- TODO: add after deploying -->

![Dashboard screenshot](docs/soflo_dash1.png) <!-- TODO: add screenshot -->

---

## What it does

- **Tracks market trends:** monthly median sale price and sales volume by county
- **Explains the "why":** overlays the 30-year mortgage rate on price trends
- **Ranks neighborhoods:** ZIP codes by year-over-year price change, filterable by property type
- **Looks up any property:** full sales history by address or parcel ID

---

## Architecture

```mermaid
flowchart LR
    A[FL Dept. of Revenue<br/>NAL + SDF files] --> B[Extract<br/>unzip + sort]
    F[FRED API<br/>30-yr mortgage rate] --> C
    B --> C[Load<br/>Python + COPY]
    C --> D[(PostgreSQL<br/>raw schema)]
    D --> E[dbt<br/>staging → marts]
    E --> G[Streamlit<br/>dashboard]
    L[Liquibase<br/>migrations] -.-> D
```

| Layer | Tool | Responsibility |
|---|---|---|
| **Extract** | Python, `zipfile`, `requests` | Unzip DOR files, download FRED rates |
| **Load** | Python, `psycopg` `COPY` | Bulk-load CSVs into `raw` tables, idempotent per file |
| **Schema** | Liquibase | Versioned, reversible migrations for schemas and raw tables |
| **Transform** | dbt | Clean and type data in `staging`, apply business logic in `marts` |
| **Storage** | PostgreSQL 16 (Docker) | Warehouse with `raw`, `staging`, `marts` schemas |
| **Dashboard** | Streamlit, Plotly | Interactive charts, ZIP rankings, property search |
| **Quality** | pytest, dbt tests, ruff | Unit tests, data tests, linting |
| **CI** | GitHub Actions | Lint, test, and validate dbt on every push |

---

## Data sources

| Source | Description | Frequency |
|---|---|---|
| [Florida DOR — NAL](https://floridarevenue.com/property/Pages/DataPortal_RequestAssessmentRollGISData.aspx) | Name–Address–Legal: one row per parcel (land use, size, year built, location) | Annual |
| [Florida DOR — SDF](https://floridarevenue.com/property/Pages/DataPortal_RequestAssessmentRollGISData.aspx) | Sale Data File: one row per recorded sale | Annual |
| [FRED — MORTGAGE30US](https://fred.stlouisfed.org/series/MORTGAGE30US) | Weekly 30-year fixed mortgage rate | Weekly |

**Privacy:** owner names and mailing addresses are deliberately excluded from the pipeline. Only property-level data is stored.

---

## Data model

```
raw                      staging                   marts
───                      ───────                   ─────
sdf ──────────────────►  stg_sales ─────────┐
                                            ├────► fct_sales ──┬──► mart_zip_monthly
nal ──────────────────►  stg_parcels ───────┘                  │
                                                               └──► mart_county_monthly
mortgage_rates ───────►  stg_mortgage_rates ───────────────────────┘
```

| Model | Grain | Purpose |
|---|---|---|
| `stg_sales` | One row per sale | Typed, cleaned SDF records with qualification flags |
| `stg_parcels` | One row per parcel | Typed, cleaned NAL records |
| `stg_mortgage_rates` | One row per month | Weekly rates averaged to monthly |
| `fct_sales` | One row per qualified sale | Arm's-length, single-parcel sales ≥ $10k, joined to parcel details |
| `mart_zip_monthly` | County × ZIP × property type × month | Sales count, median price, median $/sq ft |
| `mart_county_monthly` | County × month | Sales count, median price, mortgage rate |

---

## Quick start

### Prerequisites
- Python 3.11+
- Docker Desktop
- Git

### 1. Clone and install

```bash
git clone https://github.com/LoubnzCode/SoFlo-Real-Estate-Tracker.git
cd SoFlo-Real-Estate-Tracker
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
cp .env.example .env
```

### 2. Start the database and run migrations

```bash
docker compose up -d
docker compose run --rm liquibase update
```

### 3. Download the data

From the [Florida DOR Data Portal](https://floridarevenue.com/property/Pages/DataPortal_RequestAssessmentRollGISData.aspx), download the **NAL** and **SDF** zip files for counties **16** (Broward), **23** (Miami-Dade), and **60** (Palm Beach) into `data/raw/zips/`.

### 4. Run the pipeline

```bash
python -m extract.unzip_raw     # unzip and sort files
python -m load.load_raw         # load into Postgres
python -m extract.fred          # pull mortgage rates

cd transform
dbt build --profiles-dir .      # transform + test
cd ..
```

### 5. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

Open [http://localhost:8501](http://localhost:8501).

---

## Project structure

```
├── .github/workflows/     # CI pipeline
├── config/                # County configuration
├── dashboard/             # Streamlit app + UI helpers
├── data/raw/              # Downloaded files (git-ignored)
├── db/changelog/          # Liquibase migrations
├── extract/               # Unzip + FRED download
├── load/                  # Database connection + raw loader
├── notebooks/             # Data exploration
├── tests/                 # pytest unit tests
├── transform/             # dbt project (staging + marts)
├── docker-compose.yml
└── requirements.txt
```

---

## Testing

```bash
pytest -v                                  # unit tests
ruff check .                               # linting
cd transform && dbt test --profiles-dir .  # data tests
```

All three run automatically on every push via GitHub Actions.

---

## Design decisions

**Raw data lands as text.** Government files contain blanks, malformed values, and parcel IDs with leading zeros. Loading everything as `TEXT` means the load never fails; all casting and cleaning happens in dbt, where it's visible and testable.

**Idempotent loads.** Every raw row is tagged with its source file. Reloading a file deletes its previous rows first, and mortgage rates use `INSERT ... ON CONFLICT DO UPDATE`. The pipeline can be re-run safely any number of times.

**Liquibase owns structure, dbt owns logic.** Liquibase manages schemas and raw tables as versioned migrations. dbt owns everything in `staging` and `marts`. The loader only inserts.

**Median over mean.** Real estate prices are heavily skewed by luxury sales. Medians reflect what a typical home actually sold for.

**Qualified sales only.** The marts include only arm's-length transactions (unrelated buyer and seller at market price), which excludes family transfers, foreclosures, and nominal-value deeds that would distort prices.

---

## Roadmap

- [ ] Choropleth map of price change by ZIP
- [ ] Affordability index using Census median household income
- [ ] Scheduled refresh via GitHub Actions
- [ ] Incremental dbt models
- [ ] Admin page for uploading new DOR files

---

## Author

**[Your Name]** · [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/LoubnzCode)

<!-- TODO: fill in your name and LinkedIn URL -->