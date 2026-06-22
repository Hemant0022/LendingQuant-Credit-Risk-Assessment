"""
Data ingestion for LendingQuant.

Loads the four core Home Credit tables and validates that each one
matches the expected shape and contains the key columns we'll rely on
downstream. The point of validating here, once, is so every later
notebook can trust the data it imports instead of re-checking it.

Usage from a notebook:
    import sys
    sys.path.append("../src")
    from data_ingestion import load_all_tables

    tables = load_all_tables("../data")
    app_train = tables["application_train"]
    bureau = tables["bureau"]
    previous_application = tables["previous_application"]
    installments = tables["installments_payments"]
"""

import os
import pandas as pd


# Expected shape is (min_rows, expected_columns) — min_rows is a floor,
# not an exact match, since Kaggle occasionally revises files slightly.
# expected_columns is a set of column names that MUST be present;
# extra columns beyond this are fine.

EXPECTED_SCHEMA = {
    "application_train": {
        "filename": "application_train.csv",
        "min_rows": 300000,
        "required_columns": {"SK_ID_CURR", "TARGET", "AMT_INCOME_TOTAL",
                              "AMT_CREDIT", "DAYS_EMPLOYED"},
    },
    "bureau": {
        "filename": "bureau.csv",
        "min_rows": 1000000,
        "required_columns": {"SK_ID_CURR", "SK_ID_BUREAU", "DAYS_CREDIT",
                              "CREDIT_ACTIVE"},
    },
    "previous_application": {
        "filename": "previous_application.csv",
        "min_rows": 1000000,
        "required_columns": {"SK_ID_PREV", "SK_ID_CURR", "AMT_APPLICATION"},
    },
    "installments_payments": {
        "filename": "installments_payments.csv",
        "min_rows": 10000000,
        "required_columns": {"SK_ID_PREV", "SK_ID_CURR",
                              "DAYS_INSTALMENT", "DAYS_ENTRY_PAYMENT"},
    },
}


def _validate_table(name: str, df: pd.DataFrame, spec: dict) -> None:
    """Raises a clear error if a table doesn't match what we expect,
    instead of letting a silent schema mismatch surface as a confusing
    bug three notebooks later."""

    n_rows = len(df)
    if n_rows < spec["min_rows"]:
        raise ValueError(
            f"[{name}] Row count too low: got {n_rows:,}, "
            f"expected at least {spec['min_rows']:,}. "
            f"Check if the CSV downloaded/unzipped correctly."
        )

    missing_cols = spec["required_columns"] - set(df.columns)
    if missing_cols:
        raise ValueError(
            f"[{name}] Missing required columns: {missing_cols}. "
            f"This usually means the wrong file was loaded, or Kaggle "
            f"changed the schema."
        )

    print(f"[{name}] OK — {n_rows:,} rows, {df.shape[1]} columns")


def load_all_tables(data_dir: str = "../data") -> dict:
    """Loads all four tables, validates each, and returns them in a
    dict keyed by table name."""

    tables = {}

    for name, spec in EXPECTED_SCHEMA.items():
        path = os.path.join(data_dir, spec["filename"])

        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Expected file not found: {path}\n"
                f"Make sure the Kaggle CSVs are unzipped into {data_dir}"
            )

        df = pd.read_csv(path)
        _validate_table(name, df, spec)
        tables[name] = df

    print(f"\nAll {len(tables)} tables loaded and validated successfully.")
    return tables


if __name__ == "__main__":
    # Lets you sanity-check ingestion directly with:
    #   python data_ingestion.py
    # without needing to open a notebook at all.
    load_all_tables("data")