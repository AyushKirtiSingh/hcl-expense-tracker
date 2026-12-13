# HCL Expense Tracker

An end-to-end **Personal Expense & Budget Analytics** solution featuring deterministic synthetic dataset generation, a Python/pandas ETL cleaning and reconciliation pipeline, an Oracle Star Schema with PL/SQL budget alerting, analytical Power BI views + DAX measures, and executive documentation.

---

## 1. Project Overview

Real-world transaction exports often contain missing categories, negative-amount reversals, and late-night month-end timestamps that break naive monthly reporting. **HCL-Expense-Tracker** implements a complete, auditable analytics workflow across `1,200` personal expense transactions (`Jan 2025 – Dec 2025`) and `72` category-month budget targets:

- **Automated Cleaning & Imputation:** Keyword rules impute all `20` uncategorised rows with full audit logging (`category_imputed = 1`).
- **Refund-Aware Accounting:** Flags `15` negative-amount refunds (`is_refund = 1`) while retaining them in net spend.
- **Month-End Boundary Precision:** Preserves all `15` `23:55:00` month-end transactions in their exact `YYYY-MM` period.
- **Zero-Variance Reconciliation:** Proves `0.00` variance across all `12` months (`2,300,709.97` raw vs. `2,300,709.97` cleaned).
- **Automated Budget Monitoring:** Oracle PL/SQL stored procedure (`CHECK_MONTHLY_BUDGET`) and compound trigger (`TRG_FACT_EXPENSES_BUDGET_AUDIT`) flag `BREACH` (`>= 100%`), `WARNING` (`85% – 99.9%`), and `OK` (`< 85%`) into `BUDGET_ALERTS`.

---

## 2. Folder Structure

```text
HCL-Expense-Tracker/
├── agents.md                      # Project data contracts, standards, and edge-case rules
├── requirements.txt               # Pinned Python dependencies (pandas, matplotlib)
├── README.md                      # Project documentation & Power BI DAX guide
├── data/
│   ├── raw_expenses.csv           # 1,200 synthetic transactions with injected edge cases
│   ├── monthly_budgets.csv        # 72 monthly category budget limits (12 months x 6 categories)
│   ├── cleaned_expenses.csv       # Cleaned dataset exported by ETL pipeline
│   └── reconciliation_report.csv  # 12-month raw vs. cleaned reconciliation proof (0.00 variance)
├── python/
│   ├── generate_data.py           # Deterministic synthetic dataset generator (SEED = 42)
│   ├── etl_categorize.py          # Pandas ETL cleaning, imputation & reconciliation script
│   ├── expense_analysis.ipynb     # Interactive EDA, edge-case checks & budget variance notebook
│   └── generate_er_diagram.py     # Matplotlib Star Schema ER diagram renderer
├── sql/
│   ├── 01_ddl_star_schema.sql     # Oracle Star Schema DDL (tables, PK/FK, CHECK constraints, indexes)
│   ├── 02_load_data.sql           # Dimension, budget (72 rows) & sample fact INSERT script
│   ├── 03_plsql_budget_check.sql  # BUDGET_ALERTS table, CHECK_MONTHLY_BUDGET proc & compound trigger
│   └── 04_powerbi_views.sql       # Reporting views for Power BI
├── diagrams/
│   └── star_schema.png            # High-resolution Star Schema ER diagram
└── docs/
    ├── PROBLEM_AND_KPIS.md        # Business problem statement, objectives & 6 KPI formulas
    ├── DATA_QUALITY_REPORT.md     # Edge-case audit rules & 0.00 variance reconciliation proof
    └── INSIGHTS_SUMMARY.md        # 2025 spending trends, breaches & cost-saving recommendations
```

---

## 3. Architecture Flow

```text
+--------------------------+
|  python/generate_data.py |  --> data/raw_expenses.csv (1,200 rows)
+--------------------------+      data/monthly_budgets.csv (72 rows)
             |
             v
+--------------------------+
| python/etl_categorize.py |  --> Impute 20 blank categories, flag 15 refunds,
+--------------------------+      preserve 15 month-end 23:55:00 timestamps
             |
             +--> data/cleaned_expenses.csv (1,200 rows)
             +--> data/reconciliation_report.csv (12 months, 0.00 variance)
             |
             v
+--------------------------+
|  Oracle Star Schema      |  --> FACT_EXPENSES, DIM_DATE, DIM_CATEGORY,
|  (sql/01..04_*.sql)      |      DIM_PAYMENT_MODE, BUDGET_LIMITS, BUDGET_ALERTS
+--------------------------+
             |
             v
+--------------------------+
|  Power BI Reporting      |  --> VW_MONTHLY_SPEND_TREND, VW_CATEGORY_SUMMARY,
|  (Views + DAX Measures)  |      VW_BUDGET_BREACH_STATUS, VW_REFUND_ANALYSIS
+--------------------------+
```

![Oracle Star Schema ER Diagram](diagrams/star_schema.png)

---

## 4. How to Run

### A. Python Pipeline & Diagrams

1. **Create / activate the virtual environment and install dependencies:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Generate synthetic datasets (`raw_expenses.csv`, `monthly_budgets.csv`):**
   ```bash
   python3 python/generate_data.py
   ```
3. **Run the ETL cleaning and reconciliation pipeline:**
   ```bash
   python3 python/etl_categorize.py
   ```
   Outputs [cleaned_expenses.csv](data/cleaned_expenses.csv) and [reconciliation_report.csv](data/reconciliation_report.csv), asserting `0.00` variance across all 12 months.
4. **Regenerate the Star Schema ER diagram:**
   ```bash
   python3 python/generate_er_diagram.py
   ```
5. **Explore EDA & verification checks in Jupyter:**
   Open `python/expense_analysis.ipynb` using the `.venv` Python kernel.

### B. Oracle SQL Scripts

Execute the scripts in strict numeric order inside SQL*Plus, SQLcl, or Oracle SQL Developer:

1. `@sql/01_ddl_star_schema.sql` — Creates `DIM_DATE`, `DIM_CATEGORY`, `DIM_PAYMENT_MODE`, `BUDGET_LIMITS`, `FACT_EXPENSES`, constraints, and indexes.
2. `@sql/02_load_data.sql` — Populates dimensions (including all 365 days of 2025), all 72 `BUDGET_LIMITS`, and representative sample rows in `FACT_EXPENSES`. *(Load all 1,200 rows from `data/cleaned_expenses.csv` via SQL\*Loader or Oracle External Tables for full-year BI reporting.)*
3. `@sql/03_plsql_budget_check.sql` — Creates `BUDGET_ALERTS`, procedure `CHECK_MONTHLY_BUDGET`, trigger `TRG_FACT_EXPENSES_BUDGET_AUDIT`, and runs the anonymous PL/SQL test block.
4. `@sql/04_powerbi_views.sql` — Creates the four Power BI analytical views (`VW_MONTHLY_SPEND_TREND`, `VW_CATEGORY_SUMMARY`, `VW_BUDGET_BREACH_STATUS`, `VW_REFUND_ANALYSIS`).

---

## 5. Power BI DAX Formulas

After connecting Power BI Desktop to the Oracle views or Star Schema tables (`FACT_EXPENSES`, `DIM_DATE`, `DIM_CATEGORY`, `DIM_PAYMENT_MODE`, `BUDGET_LIMITS`), create these exact DAX measures:

```dax
Total Net Spend =
SUM ( FACT_EXPENSES[amount] )
```

```dax
Gross Spend =
CALCULATE (
    SUM ( FACT_EXPENSES[amount] ),
    FACT_EXPENSES[is_refund] = 0
)
```

```dax
Total Refunds =
ABS (
    CALCULATE (
        SUM ( FACT_EXPENSES[amount] ),
        FACT_EXPENSES[is_refund] = 1
    )
)
```

```dax
Total Budget Limit =
SUM ( BUDGET_LIMITS[budget_limit] )
```

```dax
Budget Utilization % =
DIVIDE (
    [Total Net Spend],
    [Total Budget Limit],
    0
)
```

```dax
Budget Breach Count =
COUNTROWS (
    FILTER (
        SUMMARIZE (
            BUDGET_LIMITS,
            BUDGET_LIMITS[budget_month],
            DIM_CATEGORY[category_name]
        ),
        [Budget Utilization %] >= 1
    )
)
```

```dax
Previous Month Net Spend =
CALCULATE (
    [Total Net Spend],
    DATEADD ( DIM_DATE[full_date], -1, MONTH )
)
```

```dax
Month-over-Month Spend Growth % =
VAR PrevSpend = [Previous Month Net Spend]
RETURN
DIVIDE (
    [Total Net Spend] - PrevSpend,
    PrevSpend,
    BLANK ()
)
```

```dax
Budget Alert Status =
VAR Util = [Budget Utilization %]
RETURN
SWITCH (
    TRUE (),
    ISBLANK ( Util ), "N/A",
    Util >= 1,        "BREACH",
    Util >= 0.85,     "WARNING",
    "OK"
)
```

---

## 6. Key Documentation

- [Problem Statement & KPIs](docs/PROBLEM_AND_KPIS.md)
- [Data Quality & Reconciliation Report](docs/DATA_QUALITY_REPORT.md)
- [2025 Insights & Cost-Saving Summary](docs/INSIGHTS_SUMMARY.md)
- [Project Rules (`agents.md`)](agents.md)

