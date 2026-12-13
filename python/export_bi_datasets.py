#!/usr/bin/env python3
"""Export Power BI helper datasets (/data/bi_budget_comparison.csv and /data/bi_kpis.csv)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd


def classify_budget_status(utilization_pct: float) -> str:
    """Classify category-month budget utilization into OK, WARNING, or BREACH."""
    if utilization_pct >= 100.0:
        return "BREACH"
    if utilization_pct >= 85.0:
        return "WARNING"
    return "OK"


def build_bi_budget_comparison(cleaned_df: pd.DataFrame, budgets_df: pd.DataFrame) -> pd.DataFrame:
    """Combine monthly actual spend metrics with budget limits, variance, utilization %, and status."""
    actuals = (
        cleaned_df.groupby(["transaction_month", "category"], as_index=False)
        .agg(
            tx_count=("transaction_id", "count"),
            gross_spend=("amount", lambda s: s[s > 0].sum()),
            refund_amount=("amount", lambda s: s[s < 0].sum()),
            actual_net_spend=("amount", "sum"),
        )
        .rename(columns={"transaction_month": "month"})
    )

    comp = budgets_df.merge(actuals, on=["month", "category"], how="left")
    comp["tx_count"] = comp["tx_count"].fillna(0).astype(int)
    for col in ("gross_spend", "refund_amount", "actual_net_spend"):
        comp[col] = comp[col].fillna(0.0).round(2)

    comp["budget_limit"] = comp["budget_limit"].round(2)
    comp["variance_amount"] = (comp["budget_limit"] - comp["actual_net_spend"]).round(2)
    comp["utilization_pct"] = ((comp["actual_net_spend"] / comp["budget_limit"]) * 100.0).round(2)
    comp["status"] = comp["utilization_pct"].apply(classify_budget_status)

    ordered_cols = [
        "month",
        "category",
        "tx_count",
        "gross_spend",
        "refund_amount",
        "actual_net_spend",
        "budget_limit",
        "variance_amount",
        "utilization_pct",
        "status",
    ]
    return comp[ordered_cols].sort_values(["month", "category"]).reset_index(drop=True)


def build_bi_kpis(cleaned_df: pd.DataFrame, comp_df: pd.DataFrame) -> pd.DataFrame:
    """Compute overall KPI summary metrics for Power BI cards and executive tables."""
    net_spend = round(float(cleaned_df["amount"].sum()), 2)
    gross_spend = round(float(cleaned_df.loc[cleaned_df["is_refund"] == 0, "amount"].sum()), 2)
    total_refunds = round(float(abs(cleaned_df.loc[cleaned_df["is_refund"] == 1, "amount"].sum())), 2)
    total_budget = round(float(comp_df["budget_limit"].sum()), 2)
    overall_util_pct = round((net_spend / total_budget) * 100.0, 2) if total_budget else 0.0

    breach_count = int((comp_df["status"] == "BREACH").sum())
    warning_count = int((comp_df["status"] == "WARNING").sum())
    ok_count = int((comp_df["status"] == "OK").sum())

    monthly_net = cleaned_df.groupby("transaction_month")["amount"].sum().sort_index()
    mom_growth = (monthly_net.pct_change() * 100.0).dropna()

    rows: List[Dict[str, object]] = [
        {"kpi_name": "Total Net Spend", "kpi_value": net_spend, "unit": "Currency", "notes": "Sum of all 1,200 transactions including refunds"},
        {"kpi_name": "Gross Spend", "kpi_value": gross_spend, "unit": "Currency", "notes": "Sum of all positive expense transactions (is_refund = 0)"},
        {"kpi_name": "Total Refunds", "kpi_value": total_refunds, "unit": "Currency", "notes": "Absolute sum of all refund transactions (is_refund = 1)"},
        {"kpi_name": "Total Annual Budget", "kpi_value": total_budget, "unit": "Currency", "notes": "Sum of 72 category-month budget limits"},
        {"kpi_name": "Budget Utilization %", "kpi_value": overall_util_pct, "unit": "Percent", "notes": "Total Net Spend / Total Annual Budget * 100"},
        {"kpi_name": "Budget Breach Count", "kpi_value": breach_count, "unit": "Count", "notes": "Category-months with utilization >= 100%"},
        {"kpi_name": "Budget Warning Count", "kpi_value": warning_count, "unit": "Count", "notes": "Category-months with utilization between 85% and 99.99%"},
        {"kpi_name": "Budget OK Count", "kpi_value": ok_count, "unit": "Count", "notes": "Category-months with utilization < 85%"},
        {"kpi_name": "Total Transactions", "kpi_value": int(len(cleaned_df)), "unit": "Count", "notes": "Total cleaned transactions in 2025"},
        {"kpi_name": "Refund Transaction Count", "kpi_value": int(cleaned_df["is_refund"].sum()), "unit": "Count", "notes": "Flagged negative-amount reversal entries"},
        {"kpi_name": "Imputed Category Count", "kpi_value": int(cleaned_df["category_imputed"].sum()), "unit": "Count", "notes": "Blank raw categories imputed via keyword mapping"},
        {"kpi_name": "Average Transaction Amount", "kpi_value": round(float(cleaned_df["amount"].mean()), 2), "unit": "Currency", "notes": "Mean net transaction value"},
        {"kpi_name": "Peak MoM Spend Growth %", "kpi_value": round(float(mom_growth.max()), 2), "unit": "Percent", "notes": f"Month with highest MoM growth ({mom_growth.idxmax()})"},
        {"kpi_name": "Steepest MoM Spend Drop %", "kpi_value": round(float(mom_growth.min()), 2), "unit": "Percent", "notes": f"Month with steepest MoM drop ({mom_growth.idxmin()})"},
    ]
    return pd.DataFrame(rows)


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"

    cleaned_df = pd.read_csv(data_dir / "cleaned_expenses.csv")
    budgets_df = pd.read_csv(data_dir / "monthly_budgets.csv")

    comp_df = build_bi_budget_comparison(cleaned_df, budgets_df)
    kpis_df = build_bi_kpis(cleaned_df, comp_df)

    comp_path = data_dir / "bi_budget_comparison.csv"
    kpis_path = data_dir / "bi_kpis.csv"

    comp_df.to_csv(comp_path, index=False, float_format="%.2f")
    kpis_df.to_csv(kpis_path, index=False, float_format="%.2f")

    assert len(comp_df) == 72, f"Expected 72 rows in bi_budget_comparison.csv, got {len(comp_df)}"
    assert set(comp_df["status"].unique()) == {"OK", "WARNING", "BREACH"}
    assert len(kpis_df) == 14

    print(f"Exported {comp_path}: {len(comp_df)} rows")
    print(f"Exported {kpis_path}: {len(kpis_df)} rows")
    print("Status breakdown:", comp_df["status"].value_counts().to_dict())


if __name__ == "__main__":
    main()

