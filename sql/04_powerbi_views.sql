-- =============================================================================
-- File: 04_powerbi_views.sql
-- Project: HCL-Expense-Tracker
-- Purpose: Analytical SQL views for Power BI reporting using CTEs, explicit
--          column lists, COALESCE/NULLIF guards, and month-end safe joins.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. VW_MONTHLY_SPEND_TREND
--    Monthly time series of gross spend, refunds, net spend, budget utilization,
--    and month-over-month (MoM) variance across all 12 calendar months.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_MONTHLY_SPEND_TREND AS
WITH calendar_months AS (
    SELECT DISTINCT
        d.year_num,
        d.quarter_num,
        d.month_num,
        d.month_name,
        d.month_yyyy_mm
    FROM DIM_DATE d
),
monthly_expenses AS (
    SELECT
        f.transaction_month,
        COUNT(*)                                                  AS tx_count,
        SUM(CASE WHEN f.is_refund = 0 THEN 1 ELSE 0 END)          AS expense_tx_count,
        SUM(CASE WHEN f.is_refund = 1 THEN 1 ELSE 0 END)          AS refund_tx_count,
        SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END)   AS gross_spend,
        SUM(CASE WHEN f.is_refund = 1 THEN f.amount ELSE 0 END)   AS refund_amount,
        COALESCE(SUM(f.amount), 0)                                AS net_spend,
        ROUND(AVG(f.amount), 2)                                   AS avg_transaction_amount
    FROM FACT_EXPENSES f
    GROUP BY f.transaction_month
),
monthly_budgets AS (
    SELECT
        b.budget_month,
        COALESCE(SUM(b.budget_limit), 0) AS total_budget_limit
    FROM BUDGET_LIMITS b
    GROUP BY b.budget_month
),
monthly_combined AS (
    SELECT
        cm.month_yyyy_mm                                          AS transaction_month,
        cm.year_num,
        cm.quarter_num,
        cm.month_num,
        cm.month_name,
        COALESCE(me.tx_count, 0)                                  AS tx_count,
        COALESCE(me.expense_tx_count, 0)                          AS expense_tx_count,
        COALESCE(me.refund_tx_count, 0)                           AS refund_tx_count,
        ROUND(COALESCE(me.gross_spend, 0), 2)                     AS gross_spend,
        ROUND(COALESCE(me.refund_amount, 0), 2)                   AS refund_amount,
        ROUND(COALESCE(me.net_spend, 0), 2)                       AS net_spend,
        COALESCE(me.avg_transaction_amount, 0)                    AS avg_transaction_amount,
        ROUND(COALESCE(mb.total_budget_limit, 0), 2)              AS total_budget_limit,
        ROUND(
            (COALESCE(me.net_spend, 0) / NULLIF(mb.total_budget_limit, 0)) * 100,
            2
        )                                                         AS budget_utilization_pct
    FROM calendar_months cm
    LEFT JOIN monthly_expenses me
      ON me.transaction_month = cm.month_yyyy_mm
    LEFT JOIN monthly_budgets mb
      ON mb.budget_month = cm.month_yyyy_mm
)
SELECT
    mc.transaction_month,
    mc.year_num,
    mc.quarter_num,
    mc.month_num,
    mc.month_name,
    mc.tx_count,
    mc.expense_tx_count,
    mc.refund_tx_count,
    mc.gross_spend,
    mc.refund_amount,
    mc.net_spend,
    mc.avg_transaction_amount,
    mc.total_budget_limit,
    mc.budget_utilization_pct,
    ROUND(
        mc.net_spend - LAG(mc.net_spend) OVER (ORDER BY mc.transaction_month),
        2
    ) AS mom_net_spend_change,
    ROUND(
        ((mc.net_spend - LAG(mc.net_spend) OVER (ORDER BY mc.transaction_month))
            / NULLIF(LAG(mc.net_spend) OVER (ORDER BY mc.transaction_month), 0)) * 100,
        2
    ) AS mom_pct_change
FROM monthly_combined mc;

-- -----------------------------------------------------------------------------
-- 2. VW_CATEGORY_SUMMARY
--    Annual category performance, share of total spend, imputed transaction counts,
--    and annual budget utilization.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_CATEGORY_SUMMARY AS
WITH category_expenses AS (
    SELECT
        f.category_id,
        COUNT(*)                                                  AS tx_count,
        SUM(f.category_imputed)                                   AS imputed_tx_count,
        SUM(f.is_refund)                                          AS refund_tx_count,
        SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END)   AS gross_spend,
        SUM(CASE WHEN f.is_refund = 1 THEN f.amount ELSE 0 END)   AS refund_amount,
        COALESCE(SUM(f.amount), 0)                                AS net_spend,
        ROUND(AVG(f.amount), 2)                                   AS avg_ticket_size,
        MIN(f.amount)                                             AS min_amount,
        MAX(f.amount)                                             AS max_amount
    FROM FACT_EXPENSES f
    GROUP BY f.category_id
),
category_budgets AS (
    SELECT
        b.category_id,
        COALESCE(SUM(b.budget_limit), 0) AS annual_budget_limit
    FROM BUDGET_LIMITS b
    GROUP BY b.category_id
),
total_net AS (
    SELECT COALESCE(SUM(f.amount), 0) AS grand_net_spend
    FROM FACT_EXPENSES f
)
SELECT
    c.category_id,
    c.category_name,
    c.category_type,
    COALESCE(ce.tx_count, 0)                                      AS tx_count,
    COALESCE(ce.imputed_tx_count, 0)                              AS imputed_tx_count,
    COALESCE(ce.refund_tx_count, 0)                               AS refund_tx_count,
    ROUND(COALESCE(ce.gross_spend, 0), 2)                         AS gross_spend,
    ROUND(COALESCE(ce.refund_amount, 0), 2)                       AS refund_amount,
    ROUND(COALESCE(ce.net_spend, 0), 2)                           AS net_spend,
    COALESCE(ce.avg_ticket_size, 0)                               AS avg_ticket_size,
    COALESCE(ce.min_amount, 0)                                    AS min_amount,
    COALESCE(ce.max_amount, 0)                                    AS max_amount,
    ROUND(COALESCE(cb.annual_budget_limit, 0), 2)                 AS annual_budget_limit,
    ROUND(
        (COALESCE(ce.net_spend, 0) / NULLIF(tn.grand_net_spend, 0)) * 100,
        2
    )                                                             AS spend_share_pct,
    ROUND(
        (COALESCE(ce.net_spend, 0) / NULLIF(cb.annual_budget_limit, 0)) * 100,
        2
    )                                                             AS annual_utilization_pct
FROM DIM_CATEGORY c
LEFT JOIN category_expenses ce
  ON ce.category_id = c.category_id
LEFT JOIN category_budgets cb
  ON cb.category_id = c.category_id
CROSS JOIN total_net tn;

-- -----------------------------------------------------------------------------
-- 3. VW_BUDGET_BREACH_STATUS
--    Category-month variance matrix flagging BREACH (>=100%), WARNING (85%-99.9%),
--    and OK (<85%) for Power BI conditional formatting and alert cards.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_BUDGET_BREACH_STATUS AS
WITH calendar_months AS (
    SELECT DISTINCT
        d.year_num,
        d.quarter_num,
        d.month_num,
        d.month_name,
        d.month_yyyy_mm
    FROM DIM_DATE d
),
actual_spend AS (
    SELECT
        f.transaction_month,
        f.category_id,
        COUNT(*)                   AS tx_count,
        COALESCE(SUM(f.amount), 0) AS actual_net_spend
    FROM FACT_EXPENSES f
    GROUP BY f.transaction_month, f.category_id
),
budget_eval AS (
    SELECT
        b.budget_month,
        cm.year_num,
        cm.quarter_num,
        cm.month_num,
        cm.month_name,
        c.category_id,
        c.category_name,
        c.category_type,
        COALESCE(a.tx_count, 0)                                   AS tx_count,
        ROUND(COALESCE(a.actual_net_spend, 0), 2)                 AS actual_net_spend,
        ROUND(b.budget_limit, 2)                                  AS budget_limit,
        ROUND(b.budget_limit - COALESCE(a.actual_net_spend, 0), 2) AS variance_amount,
        ROUND(
            (COALESCE(a.actual_net_spend, 0) / NULLIF(b.budget_limit, 0)) * 100,
            2
        )                                                         AS utilization_pct
    FROM BUDGET_LIMITS b
    JOIN DIM_CATEGORY c
      ON c.category_id = b.category_id
    LEFT JOIN calendar_months cm
      ON cm.month_yyyy_mm = b.budget_month
    LEFT JOIN actual_spend a
      ON a.transaction_month = b.budget_month
     AND a.category_id       = b.category_id
)
SELECT
    be.budget_month,
    be.year_num,
    be.quarter_num,
    be.month_num,
    be.month_name,
    be.category_id,
    be.category_name,
    be.category_type,
    be.tx_count,
    be.actual_net_spend,
    be.budget_limit,
    be.variance_amount,
    COALESCE(be.utilization_pct, 0) AS utilization_pct,
    CASE
        WHEN COALESCE(be.utilization_pct, 0) >= 100 THEN 'BREACH'
        WHEN COALESCE(be.utilization_pct, 0) >= 85  THEN 'WARNING'
        ELSE 'OK'
    END AS budget_status,
    CASE WHEN COALESCE(be.utilization_pct, 0) >= 100 THEN 1 ELSE 0 END AS is_breach,
    CASE
        WHEN COALESCE(be.utilization_pct, 0) >= 85
         AND COALESCE(be.utilization_pct, 0) < 100 THEN 1
        ELSE 0
    END AS is_warning
FROM budget_eval be;

-- -----------------------------------------------------------------------------
-- 4. VW_REFUND_ANALYSIS
--    Detailed refund transactions enriched with category, payment mode, and
--    monthly category gross spend context for refund rate tracking.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_REFUND_ANALYSIS AS
WITH category_month_gross AS (
    SELECT
        f.transaction_month,
        f.category_id,
        SUM(CASE WHEN f.is_refund = 0 THEN f.amount ELSE 0 END) AS gross_spend
    FROM FACT_EXPENSES f
    GROUP BY f.transaction_month, f.category_id
)
SELECT
    f.transaction_id,
    f.transaction_timestamp,
    f.transaction_month,
    d.quarter_num,
    d.month_name,
    c.category_name,
    pm.payment_mode_name,
    f.merchant_name,
    f.description,
    ROUND(f.amount, 2)                                            AS refund_amount_signed,
    ROUND(ABS(f.amount), 2)                                       AS refund_amount_abs,
    ROUND(COALESCE(cmg.gross_spend, 0), 2)                        AS category_month_gross_spend,
    ROUND(
        (ABS(f.amount) / NULLIF(cmg.gross_spend, 0)) * 100,
        2
    )                                                             AS refund_pct_of_cat_gross
FROM FACT_EXPENSES f
JOIN DIM_DATE d
  ON d.date_key = f.date_key
JOIN DIM_CATEGORY c
  ON c.category_id = f.category_id
JOIN DIM_PAYMENT_MODE pm
  ON pm.payment_mode_id = f.payment_mode_id
LEFT JOIN category_month_gross cmg
  ON cmg.transaction_month = f.transaction_month
 AND cmg.category_id       = f.category_id
WHERE f.is_refund = 1;

