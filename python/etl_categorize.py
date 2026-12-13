#!/usr/bin/env python3
"""End-to-end data cleaning, categorization, and reconciliation pipeline."""

from __future__ import annotations

import calendar
import logging
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("etl_categorize")

STANDARD_CATEGORIES = {"Food", "Rent", "Utilities", "Travel", "Shopping", "Healthcare"}

# Ordered keyword rules checked against merchant_name first, then description.
CATEGORY_RULES: List[Tuple[str, List[str]]] = [
    ("Rent", ["prestige estates", "mygate", "apartment rent", "residential lease", "rent"]),
    ("Utilities", ["bescom", "airtel", "jiofiber", "indane", "bwssb", "electricity", "broadband", "water bill", "lpg", "piped gas"]),
    ("Healthcare", ["apollo pharmacy", "1mg", "practo", "lal pathlabs", "pharmacy", "doctor", "medicine", "meds", "clinic", "diagnostic", "vitamin", "first aid"]),
    ("Travel", ["uber", "ola", "indigo", "irctc", "indianoil", "petrol", "flight", "train", "cab", "ride", "airport"]),
    ("Food", ["swiggy", "zomato", "bigbasket", "starbucks", "dmart", "grocer", "biryani", "dinner", "lunch", "breakfast", "coffee", "produce", "pantry"]),
    ("Shopping", ["amazon", "flipkart", "myntra", "croma", "ikea", "blender", "shoes", "electronics", "apparel", "decor", "mouse", "furniture"]),
]


def infer_category(merchant_name: object, description: object) -> str:
    """Infer a standard expense category from merchant_name and description."""
    merchant = "" if pd.isna(merchant_name) else str(merchant_name).strip().lower()
    desc = "" if pd.isna(description) else str(description).strip().lower()

    for text in (merchant, desc, f"{merchant} {desc}"):
        for category, keywords in CATEGORY_RULES:
            if any(kw in text for kw in keywords):
                return category

    raise ValueError(f"Unable to infer category for merchant={merchant_name!r}, description={description!r}")


def load_inputs(data_dir: Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load raw_expenses.csv and monthly_budgets.csv with explicit dtypes."""
    raw_path = data_dir / "raw_expenses.csv"
    budgets_path = data_dir / "monthly_budgets.csv"

    raw_df = pd.read_csv(raw_path, dtype={"transaction_id": str, "merchant_name": str, "description": str, "category": str, "payment_mode": str})
    raw_df["amount"] = pd.to_numeric(raw_df["amount"], errors="raise")

    budgets_df = pd.read_csv(budgets_path, dtype={"month": str, "category": str})
    budgets_df["budget_limit"] = pd.to_numeric(budgets_df["budget_limit"], errors="raise")

    logger.info("Loaded %d rows from %s", len(raw_df), raw_path)
    logger.info("Loaded %d rows from %s", len(budgets_df), budgets_path)
    return raw_df, budgets_df


def clean_expenses(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Impute missing categories, flag refunds, and standardize transaction_month."""
    df = raw_df.copy()

    # 1. Impute missing / blank categories using keyword rules and log every imputed row
    missing_mask = df["category"].isna() | (df["category"].astype(str).str.strip() == "")
    df["category_imputed"] = missing_mask.astype(int)

    imputed_count = int(missing_mask.sum())
    logger.info("Found %d uncategorised rows to impute.", imputed_count)
    for idx in df.index[missing_mask]:
        inferred = infer_category(df.at[idx, "merchant_name"], df.at[idx, "description"])
        df.at[idx, "category"] = inferred
        logger.info(
            "Imputed category | transaction_id=%s | merchant=%r | description=%r | amount=%.2f -> category=%s",
            df.at[idx, "transaction_id"],
            df.at[idx, "merchant_name"],
            df.at[idx, "description"],
            df.at[idx, "amount"],
            inferred,
        )

    invalid_cats = set(df["category"].unique()) - STANDARD_CATEGORIES
    if invalid_cats:
        raise ValueError(f"Unexpected categories after imputation: {invalid_cats}")

    # 2. Flag negative amounts as refunds (is_refund = 1) while preserving them in net spend
    df["amount"] = df["amount"].round(2)
    df["is_refund"] = (df["amount"] < 0).astype(int)
    logger.info("Flagged %d refund rows (is_refund = 1).", int(df["is_refund"].sum()))

    # 3. Parse timestamps without timezone shifting so month-end 23:55 rows stay in their exact month
    parsed_ts = pd.to_datetime(df["transaction_date"], format="%Y-%m-%d %H:%M:%S", errors="raise")
    df["transaction_month"] = parsed_ts.dt.strftime("%Y-%m")

    expected_month = df["transaction_date"].astype(str).str.slice(0, 7)
    if not (df["transaction_month"] == expected_month).all():
        raise AssertionError("Month-end boundary shift detected when computing transaction_month.")

    # Detect month-end 23:55 rows for verification logging
    is_month_end_2355 = parsed_ts.apply(
        lambda ts: ts.day == calendar.monthrange(ts.year, ts.month)[1] and ts.hour == 23 and ts.minute == 55
    )
    logger.info("Verified %d month-end boundary (23:55) transactions preserved in exact transaction_month.", int(is_month_end_2355.sum()))

    ordered_cols = [
        "transaction_id",
        "transaction_date",
        "transaction_month",
        "merchant_name",
        "description",
        "category",
        "payment_mode",
        "amount",
        "is_refund",
        "category_imputed",
    ]
    return df[ordered_cols]


def reconcile_monthly_totals(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame, budgets_df: pd.DataFrame) -> pd.DataFrame:
    """Reconcile monthly net totals between raw and cleaned datasets with 0.00 variance."""
    raw_tmp = raw_df.copy()
    raw_tmp["transaction_month"] = pd.to_datetime(raw_tmp["transaction_date"], format="%Y-%m-%d %H:%M:%S").dt.strftime("%Y-%m")

    raw_monthly = (
        raw_tmp.groupby("transaction_month", as_index=False)
        .agg(raw_tx_count=("transaction_id", "count"), raw_net_total=("amount", "sum"))
    )
    clean_monthly = (
        cleaned_df.groupby("transaction_month", as_index=False)
        .agg(
            cleaned_tx_count=("transaction_id", "count"),
            cleaned_net_total=("amount", "sum"),
            imputed_count=("category_imputed", "sum"),
            refund_count=("is_refund", "sum"),
        )
    )
    budget_monthly = (
        budgets_df.groupby("month", as_index=False)
        .agg(total_budget_limit=("budget_limit", "sum"))
        .rename(columns={"month": "transaction_month"})
    )

    report = (
        raw_monthly.merge(clean_monthly, on="transaction_month", how="outer")
        .merge(budget_monthly, on="transaction_month", how="left")
        .sort_values("transaction_month")
        .reset_index(drop=True)
    )

    report["raw_net_total"] = report["raw_net_total"].round(2)
    report["cleaned_net_total"] = report["cleaned_net_total"].round(2)
    report["variance"] = (report["cleaned_net_total"] - report["raw_net_total"]).round(2)
    report["total_budget_limit"] = report["total_budget_limit"].round(2)
    report["reconciliation_status"] = report.apply(
        lambda r: "PASS" if (r["variance"] == 0.0 and r["raw_tx_count"] == r["cleaned_tx_count"]) else "FAIL",
        axis=1,
    )

    total_raw = round(float(raw_df["amount"].sum()), 2)
    total_clean = round(float(cleaned_df["amount"].sum()), 2)
    total_variance = round(total_clean - total_raw, 2)

    assert (report["reconciliation_status"] == "PASS").all(), "Monthly reconciliation failed!"
    assert total_variance == 0.0, f"Grand total variance non-zero: {total_variance}"

    logger.info(
        "Reconciliation PASSED for all %d months | Grand Total Raw=%.2f | Cleaned=%.2f | Variance=%.2f",
        len(report),
        total_raw,
        total_clean,
        total_variance,
    )
    return report


def check_budget_utilization(cleaned_df: pd.DataFrame, budgets_df: pd.DataFrame) -> None:
    """Log category-month budget breaches (>100%) and warnings (85%-100%) on cleaned net spend."""
    actuals = (
        cleaned_df.groupby(["transaction_month", "category"], as_index=False)
        .agg(net_spend=("amount", "sum"))
        .rename(columns={"transaction_month": "month"})
    )
    merged = budgets_df.merge(actuals, on=["month", "category"], how="left")
    merged["net_spend"] = merged["net_spend"].fillna(0.0).round(2)
    merged["utilization_pct"] = (merged["net_spend"] / merged["budget_limit"] * 100.0).round(2)

    breaches = merged[merged["utilization_pct"] > 100.0]
    warnings = merged[(merged["utilization_pct"] >= 85.0) & (merged["utilization_pct"] <= 100.0)]
    logger.info("Cleaned budget summary -> breaches (>100%%): %d | warnings (85%%-100%%): %d", len(breaches), len(warnings))


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"

    raw_df, budgets_df = load_inputs(data_dir)
    cleaned_df = clean_expenses(raw_df)
    reconciliation_df = reconcile_monthly_totals(raw_df, cleaned_df, budgets_df)
    check_budget_utilization(cleaned_df, budgets_df)

    cleaned_path = data_dir / "cleaned_expenses.csv"
    reconciliation_path = data_dir / "reconciliation_report.csv"

    cleaned_df.to_csv(cleaned_path, index=False, float_format="%.2f")
    reconciliation_df.to_csv(reconciliation_path, index=False, float_format="%.2f")

    logger.info("Exported cleaned dataset (%d rows) to %s", len(cleaned_df), cleaned_path)
    logger.info("Exported reconciliation report (%d rows) to %s", len(reconciliation_df), reconciliation_path)


if __name__ == "__main__":
    main()

