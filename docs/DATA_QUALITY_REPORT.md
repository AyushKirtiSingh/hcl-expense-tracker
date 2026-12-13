# Data Quality & Reconciliation Report

This report documents the automated data quality controls, edge-case handling rules, and monthly net-spend reconciliation implemented in [etl_categorize.py](file:///Users/muskansingh/Desktop/HCL-Expense-Tracker/python/etl_categorize.py) and verified in [expense_analysis.ipynb](file:///Users/muskansingh/Desktop/HCL-Expense-Tracker/python/expense_analysis.ipynb).

---

## 1. Edge-Case Audit Summary

| Edge Case | Injected Count | Verified Count | Handling Rule & Safeguard | Post-Clean State |
|---|---|---|---|---|
| **1. Uncategorised Expenses** (blank/null `category`) | **20** | **20** | Keyword rules (`CATEGORY_RULES`) match `merchant_name` first, then `description` in deterministic order (`Rent`, `Utilities`, `Healthcare`, `Travel`, `Food`, `Shopping`). Every imputed row is logged and flagged with `category_imputed = 1`. | `0` nulls/blanks remaining; all 20 mapped to valid standard categories. |
| **2. Negative Refund Entries** (`amount < 0`) | **15** | **15** | Flagged with `is_refund = 1` (normal expenses get `0`) and **retained** in `cleaned_expenses.csv` and `FACT_EXPENSES` so net spend accurately reflects reversals. Enforced in Oracle via `CHK_FACT_REFUND_SIGN`. | `15` refund rows totaling `-12,708.21`; `1,185` positive rows totaling `2,313,418.18`. |
| **3. Month-End Boundary Timestamps** (`23:55:00` on last day of month) | **15** | **15** | Parsed explicitly with `pd.to_datetime(..., format="%Y-%m-%d %H:%M:%S")` without UTC/timezone conversion, deriving `transaction_month = YYYY-MM`. Asserted `transaction_month == transaction_date[:7]`. Stored in Oracle `TIMESTAMP(0)` + `DIM_DATE.is_month_end`. | `15/15` boundary rows retained in exact calendar month (`0` off-by-one shifts). |

---

## 2. Detailed Breakdown of Imputed & Edge-Case Records

### A. Imputed Blank Categories (`20` rows)
- **Food (`5`):** `TXN-2025-0063` (Swiggy), `TXN-2025-0293` (Swiggy), `TXN-2025-0311` (Zomato), `TXN-2025-0766` (Starbucks), `TXN-2025-0890` (BigBasket)
- **Healthcare (`4`):** `TXN-2025-0061` (Practo), `TXN-2025-0295` (Apollo Pharmacy), `TXN-2025-0472` (Apollo Pharmacy), `TXN-2025-0750` (1mg)
- **Travel (`4`):** `TXN-2025-0128` (Uber), `TXN-2025-0351` (Uber), `TXN-2025-0456` (Ola), `TXN-2025-1140` (IRCTC)
- **Shopping (`3`):** `TXN-2025-0107` (Flipkart), `TXN-2025-0550` (Amazon India), `TXN-2025-1085` (Myntra)
- **Utilities (`3`):** `TXN-2025-0513` (JioFiber), `TXN-2025-0696` (BESCOM), `TXN-2025-0944` (Airtel)
- **Rent (`1`):** `TXN-2025-0657` (Prestige Estates)

### B. Month-End `23:55:00` Boundary Distribution (`15` rows across all 12 months)
- `2025-01-31 23:55:00`: **2** rows (`TXN-2025-0099`, `TXN-2025-0100`)
- `2025-02-28 23:55:00`: **1** row (`TXN-2025-0203`)
- `2025-03-31 23:55:00`: **2** rows (`TXN-2025-0302`, `TXN-2025-0303`)
- `2025-04-30 23:55:00`: **2** rows (`TXN-2025-0402`, `TXN-2025-0403`)
- `2025-05-31` through `2025-12-31` (`23:55:00`): **1** row per month (**8** rows)

---

## 3. Monthly Reconciliation Proof (`0.00` Variance)

Source: [reconciliation_report.csv](file:///Users/muskansingh/Desktop/HCL-Expense-Tracker/data/reconciliation_report.csv)

| Month | Raw Tx Count | Cleaned Tx Count | Raw Net Total | Cleaned Net Total | Imputed Rows | Refund Rows | Variance | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `2025-01` | 100 | 100 | 205,799.64 | 205,799.64 | 2 | 0 | **0.00** | `PASS` |
| `2025-02` | 103 | 103 | 191,337.60 | 191,337.60 | 2 | 4 | **0.00** | `PASS` |
| `2025-03` | 100 | 100 | 205,294.46 | 205,294.46 | 2 | 0 | **0.00** | `PASS` |
| `2025-04` | 100 | 100 | 188,836.67 | 188,836.67 | 2 | 0 | **0.00** | `PASS` |
| `2025-05` | 103 | 103 | 142,784.53 | 142,784.53 | 2 | 4 | **0.00** | `PASS` |
| `2025-06` | 99 | 99 | 188,433.36 | 188,433.36 | 2 | 0 | **0.00** | `PASS` |
| `2025-07` | 99 | 99 | 221,737.94 | 221,737.94 | 2 | 0 | **0.00** | `PASS` |
| `2025-08` | 103 | 103 | 218,195.50 | 218,195.50 | 2 | 4 | **0.00** | `PASS` |
| `2025-09` | 98 | 98 | 194,168.11 | 194,168.11 | 1 | 0 | **0.00** | `PASS` |
| `2025-10` | 98 | 98 | 184,986.45 | 184,986.45 | 1 | 0 | **0.00** | `PASS` |
| `2025-11` | 100 | 100 | 163,596.72 | 163,596.72 | 1 | 3 | **0.00** | `PASS` |
| `2025-12` | 97 | 97 | 195,538.99 | 195,538.99 | 1 | 0 | **0.00** | `PASS` |
| **TOTAL** | **1,200** | **1,200** | **2,300,709.97** | **2,300,709.97** | **20** | **15** | **0.00** | **`PASS`** |

