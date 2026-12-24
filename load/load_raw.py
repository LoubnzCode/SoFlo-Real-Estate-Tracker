from pathlib import Path

import pandas as pd
from psycopg import sql

from load.db import connect

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CHUNK = 200_000

SDF_COLS = [
    "CO_NO",
    "PARCEL_ID",
    "ASMNT_YR",
    "ATV_STRT",
    "GRP_NO",
    "DOR_UC",
    "NBRHD_CD",
    "MKT_AR",
    "CENSUS_BK",
    "SALE_ID_CD",
    "SAL_CHG_CD",
    "VI_CD",
    "OR_BOOK",
    "OR_PAGE",
    "CLERK_NO",
    "QUAL_CD",
    "SALE_YR",
    "SALE_MO",
    "SALE_PRC",
    "MULTI_PAR_SAL",
    "RS_ID",
    "MP_ID",
    "STATE_PARCEL_ID",
]

NAL_COLS = [
    "CO_NO",
    "PARCEL_ID",
    "FILE_T",
    "ASMNT_YR",
    "STATE_PAR_ID",
    "ALT_KEY",
    "DOR_UC",
    "PA_UC",
    "JV",
    "JV_CHNG",
    "AV_SD",
    "TV_SD",
    "LND_VAL",
    "JV_HMSTD",
    "SPEC_FEAT_VAL",
    "LND_SQFOOT",
    "LND_UNTS_CD",
    "NO_LND_UNTS",
    "IMP_QUAL",
    "CONST_CLASS",
    "EFF_YR_BLT",
    "ACT_YR_BLT",
    "TOT_LVG_AREA",
    "NO_BULDNG",
    "NO_RES_UNTS",
    "PHY_ADDR1",
    "PHY_ADDR2",
    "PHY_CITY",
    "PHY_ZIPCD",
    "MKT_AR",
    "NBRHD_CD",
    "CENSUS_BK",
    "TWN",
    "RNG",
    "SEC",
    "OWN_STATE",
    "EXMPT_01",
    "SALE_PRC1",
    "SALE_YR1",
    "SALE_MO1",
    "QUAL_CD1",
    "MULTI_PAR_SAL1",
    "SALE_PRC2",
    "SALE_YR2",
    "SALE_MO2",
    "QUAL_CD2",
    "MULTI_PAR_SAL2",
]

COLUMNS = {"sdf": SDF_COLS, "nal": NAL_COLS}


def load_file(path: Path, kind: str) -> int:
    """Load one CSV into raw.<kind>. Returns the number of rows loaded."""
    cols = COLUMNS[kind]
    db_cols = [c.lower() for c in cols] + ["_source_file"]
    total = 0

    table = sql.Identifier("raw", kind)
    delete_sql = sql.SQL("DELETE FROM {} WHERE _source_file = %s").format(table)
    copy_sql = sql.SQL("COPY {} ({}) FROM STDIN").format(
        table,
        sql.SQL(", ").join(map(sql.Identifier, db_cols)),
    )

    with connect() as conn, conn.cursor() as cur:
        cur.execute(delete_sql, (path.name,))
        reader = pd.read_csv(
            path,
            dtype=str,
            usecols=cols,
            chunksize=CHUNK,
            keep_default_na=False,
            encoding="latin-1",
        )
        for chunk in reader:
            chunk = chunk[cols].copy()
            chunk["_source_file"] = path.name
            with cur.copy(copy_sql) as copy:
                for row in chunk.itertuples(index=False, name=None):
                    copy.write_row([None if v == "" else v for v in row])
            total += len(chunk)
            print(f"{path.name}: {total:,} rows loaded")

    # leaving the `with` block commits automatically
    return total


def main():
    #   call load_file on each one and print the row count
    for kind in ["sdf", "nal"]:
        path = RAW_DIR / kind
        csvs = sorted(path.glob("*.csv"))
        if not csvs:
            print("There are no CSV found for: " + kind)
        for scv in csvs:
            load_file(scv, kind)


if __name__ == "__main__":
    main()
