import io
import os

import pandas as pd
import requests

from load.db import connect

FRED_URL = os.getenv("FRED_URL", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US")

UPSERT_SQL = """
    INSERT INTO raw.mortgage_rates (obs_date, rate_30yr)
    VALUES (%s, %s)
    ON CONFLICT (obs_date) DO UPDATE
    SET rate_30yr = EXCLUDED.rate_30yr,
        _loaded_at = now()
"""


def fetch() -> pd.DataFrame:
    """Download weekly 30-yr mortgage rates from FRED and clean them."""
    resp = requests.get(FRED_URL, timeout=30)
    resp.raise_for_status()

    df = pd.read_csv(io.StringIO(resp.text))
    df.columns = ["obs_date", "rate_30yr"]
    df["rate_30yr"] = pd.to_numeric(df["rate_30yr"], errors="coerce")
    df["obs_date"] = pd.to_datetime(df["obs_date"]).dt.date
    df = df.dropna()
    return df


def load(df: pd.DataFrame) -> int:
    """Upsert rows into raw.mortgage_rates. Returns the row count."""
    rows = list(df.itertuples(index=False, name=None))
    with connect() as conn, conn.cursor() as cur:
        cur.executemany(UPSERT_SQL, rows)
    return len(rows)


def main():
    df = fetch()
    latest = df.iloc[-1]
    print(f"Fetched {len(df):,} rows from FRED")
    print(f"Latest: {latest.obs_date} at {latest.rate_30yr}%")

    n = load(df)
    print(f"Upserted {n:,} rows into raw.mortgage_rates")


if __name__ == "__main__":
    main()
