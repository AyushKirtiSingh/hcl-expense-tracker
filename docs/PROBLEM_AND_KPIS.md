# Business Problem Statement & KPI Definitions

## 1. Business Problem Statement

Personal and household financial tracking frequently breaks down when raw transaction feeds arrive from multiple payment channels (`UPI`, `Credit Card`, `Debit Card`, `Net Banking`, `Wallet`, `Cash`) with inconsistent metadata:

1. **Uncategorised Transactions:** Missing or blank category labels hide true spend in high-frequency categories (such as food delivery, rides, and pharmacies), distorting budget tracking.
2. **Refund & Reversal Handling:** Dropping negative-amount reversals inflates perceived spend, while treating them as normal expenses obscures return rates and gross outflow.
3. **Month-End Cutoff Drift:** Late-night month-end transactions (e.g., `23:55:00` on the last calendar day) can shift into the following month if timezone conversions or naive date truncations are applied, causing false budget breaches or reconciliation mismatches.
4. **Lack of Proactive Variance Alerts:** Without automated monthly budget checks against category-level thresholds, overspending is discovered only after the month closes.

## 2. Project Objectives

- Build a reproducible **Python ETL pipeline** (`python/etl_categorize.py`) that imputes missing categories deterministically, flags refunds without dropping them from net spend, preserves month-end boundaries, and proves zero-variance monthly reconciliation.
- Design an **Oracle Star Schema** (`sql/01_ddl_star_schema.sql` – `04_powerbi_views.sql`) with referential integrity, `CHECK` constraints, PL/SQL automated budget alerting (`CHECK_MONTHLY_BUDGET` + `BUDGET_ALERTS`), and Power BI-ready analytical views.
- Deliver **BI-ready KPIs** and executive documentation to surface category drivers, refund patterns, and actionable cost-saving opportunities.

---

## 3. Core KPI Definitions & Exact Formulas

| # | KPI Name | Business Definition | Exact Formula | 2025 Observed Baseline |
|---|---|---|---|---|
| 1 | **Total Net Spend** | True out-of-pocket spend after netting refunds/reversals against gross outflows. | $$\text{Total Net Spend} = \sum_{i=1}^{N} \text{amount}_i$$ | **2,300,709.97** (`1,200` tx) |
| 2 | **Gross Spend** | Total value of all outgoing expense transactions before deducting refunds. | $$\text{Gross Spend} = \sum_{\text{is\_refund}=0} \text{amount}_i$$ | **2,313,418.18** (`1,185` tx) |
| 3 | **Total Refunds** | Total value of merchant credits, cancellations, and reversals returned to payment instruments. | $$\text{Total Refunds} = \sum_{\text{is\_refund}=1} |\text{amount}_i|$$ *(signed sum: `-12,708.21`)* | **12,708.21** (`15` tx) |
| 4 | **Budget Utilization %** | Percentage of allocated budget consumed by net spend for a category, month, or full year. | $$\text{Budget Utilization \%} = \left(\frac{\text{Net Spend}}{\text{Budget Limit}}\right) \times 100$$ | **79.39%** annual (`2,300,709.97 / 2,897,815.47`) |
| 5 | **Budget Breach Count** | Number of category-month combinations where actual net spend meets or exceeds `100%` of the monthly budget limit. | $$\text{Budget Breach Count} = \sum_{(m, c)} \mathbb{I}\!\left(\frac{\text{Net Spend}_{m,c}}{\text{Budget Limit}_{m,c}} \times 100 \ge 100\right)$$ | **6** breaches (`8` warnings in `85%–99.9%`) |
| 6 | **Month-over-Month (MoM) Spend Growth %** | Percentage change in net spend compared to the immediately preceding calendar month. | $$\text{MoM Growth \%}_m = \left(\frac{\text{Net Spend}_m - \text{Net Spend}_{m-1}}{\text{Net Spend}_{m-1}}\right) \times 100$$ | Peak growth: **+31.97%** (`2025-06`); steepest drop: **-24.39%** (`2025-05`) |

---

## 4. Budget Alert Threshold Policy

| Utilization Band | Status Flag | Operational Action |
|---|---|---|
| `< 85.00%` | `OK` | Normal tracking; no intervention required. |
| `85.00% – 99.99%` | `WARNING` | Alert logged in `BUDGET_ALERTS`; throttle discretionary spend for remainder of month. |
| `>= 100.00%` | `BREACH` | Breach logged in `BUDGET_ALERTS`; immediate review and category cap adjustment required. |

