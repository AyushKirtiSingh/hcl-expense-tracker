-- =============================================================================
-- File: 02_load_data.sql
-- Project: HCL-Expense-Tracker
-- Purpose: Populate DIM_CATEGORY, DIM_PAYMENT_MODE, DIM_DATE (all 365 days of 2025),
--          BUDGET_LIMITS (all 72 monthly category budgets), and representative sample
--          rows from /data/cleaned_expenses.csv into FACT_EXPENSES.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Populate DIM_CATEGORY (6 standard categories)
-- -----------------------------------------------------------------------------
INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description)
VALUES (1, 'Food', 'Essential', 'Groceries, dining, food delivery, and cafes');

INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description)
VALUES (2, 'Rent', 'Essential', 'Monthly apartment lease and society charges');

INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description)
VALUES (3, 'Utilities', 'Essential', 'Electricity, broadband, mobile, water, and LPG bills');

INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description)
VALUES (4, 'Travel', 'Discretionary', 'Cabs, flights, rail tickets, and fuel');

INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description)
VALUES (5, 'Shopping', 'Discretionary', 'E-commerce, apparel, electronics, and home decor');

INSERT INTO DIM_CATEGORY (category_id, category_name, category_type, description)
VALUES (6, 'Healthcare', 'Essential', 'Pharmacies, doctor consultations, and diagnostics');

-- -----------------------------------------------------------------------------
-- 2. Populate DIM_PAYMENT_MODE (6 payment modes)
-- -----------------------------------------------------------------------------
INSERT INTO DIM_PAYMENT_MODE (payment_mode_id, payment_mode_name, is_digital) VALUES (1, 'UPI', 1);
INSERT INTO DIM_PAYMENT_MODE (payment_mode_id, payment_mode_name, is_digital) VALUES (2, 'Credit Card', 1);
INSERT INTO DIM_PAYMENT_MODE (payment_mode_id, payment_mode_name, is_digital) VALUES (3, 'Debit Card', 1);
INSERT INTO DIM_PAYMENT_MODE (payment_mode_id, payment_mode_name, is_digital) VALUES (4, 'Net Banking', 1);
INSERT INTO DIM_PAYMENT_MODE (payment_mode_id, payment_mode_name, is_digital) VALUES (5, 'Wallet', 1);
INSERT INTO DIM_PAYMENT_MODE (payment_mode_id, payment_mode_name, is_digital) VALUES (6, 'Cash', 0);

-- -----------------------------------------------------------------------------
-- 3. Populate DIM_DATE for all 365 days of calendar year 2025
-- -----------------------------------------------------------------------------
INSERT INTO DIM_DATE (
    date_key, full_date, year_num, quarter_num, month_num, month_name,
    month_yyyy_mm, day_of_month, day_name, is_weekend, is_month_end
)
SELECT
    TO_NUMBER(TO_CHAR(cal_date, 'YYYYMMDD'))                           AS date_key,
    cal_date                                                           AS full_date,
    EXTRACT(YEAR FROM cal_date)                                        AS year_num,
    TO_NUMBER(TO_CHAR(cal_date, 'Q'))                                  AS quarter_num,
    EXTRACT(MONTH FROM cal_date)                                       AS month_num,
    RTRIM(TO_CHAR(cal_date, 'Month', 'NLS_DATE_LANGUAGE=ENGLISH'))     AS month_name,
    TO_CHAR(cal_date, 'YYYY-MM')                                       AS month_yyyy_mm,
    EXTRACT(DAY FROM cal_date)                                         AS day_of_month,
    RTRIM(TO_CHAR(cal_date, 'Day', 'NLS_DATE_LANGUAGE=ENGLISH'))       AS day_name,
    CASE
        WHEN TO_CHAR(cal_date, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('SAT', 'SUN') THEN 1
        ELSE 0
    END                                                                AS is_weekend,
    CASE
        WHEN cal_date = LAST_DAY(cal_date) THEN 1
        ELSE 0
    END                                                                AS is_month_end
FROM (
    SELECT DATE '2025-01-01' + (LEVEL - 1) AS cal_date
    FROM dual
    CONNECT BY LEVEL <= 365
);

-- -----------------------------------------------------------------------------
-- 4. Populate BUDGET_LIMITS (72 rows from /data/monthly_budgets.csv)
-- -----------------------------------------------------------------------------
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-01', 1, 28750.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-01', 2, 27700.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-01', 3, 44700.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-01', 4, 64400.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-01', 5, 80900.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-01', 6, 23900.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-02', 1, 47000.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-02', 2, 24800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-02', 3, 15800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-02', 4, 58000.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-02', 5, 49750.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-02', 6, 24500.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-03', 1, 73300.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-03', 2, 28600.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-03', 3, 10000.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-03', 4, 63700.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-03', 5, 79900.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-03', 6, 19000.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-04', 1, 59400.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-04', 2, 26300.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-04', 3, 24100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-04', 4, 44650.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-04', 5, 73100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-04', 6, 16700.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-05', 1, 54600.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-05', 2, 24700.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-05', 3, 24000.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-05', 4, 30750.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-05', 5, 25100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-05', 6, 15000.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-06', 1, 56100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-06', 2, 25600.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-06', 3, 17100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-06', 4, 64800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-06', 5, 72300.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-06', 6, 14850.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-07', 1, 63400.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-07', 2, 59200.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-07', 3, 25100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-07', 4, 68200.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-07', 5, 46950.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-07', 6, 23700.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-08', 1, 35350.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-08', 2, 31800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-08', 3, 18500.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-08', 4, 55500.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-08', 5, 123700.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-08', 6, 9800.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-09', 1, 60800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-09', 2, 19900.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-09', 3, 17900.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-09', 4, 31400.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-09', 5, 110700.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-09', 6, 15800.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-10', 1, 73600.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-10', 2, 30400.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-10', 3, 11565.47);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-10', 4, 37300.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-10', 5, 42800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-10', 6, 19100.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-11', 1, 44200.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-11', 2, 24800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-11', 3, 27400.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-11', 4, 21850.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-11', 5, 67900.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-11', 6, 22300.00);

INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-12', 1, 33750.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-12', 2, 29100.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-12', 3, 23800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-12', 4, 41800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-12', 5, 81800.00);
INSERT INTO BUDGET_LIMITS (budget_month, category_id, budget_limit) VALUES ('2025-12', 6, 12800.00);

-- -----------------------------------------------------------------------------
-- 5. Populate FACT_EXPENSES with sample rows from /data/cleaned_expenses.csv
--    (Full 1,200-row dataset is typically bulk-loaded via SQL*Loader / External Table)
-- -----------------------------------------------------------------------------

-- 5A. Standard expenses across all 6 categories
INSERT INTO FACT_EXPENSES (
    transaction_id, date_key, category_id, payment_mode_id,
    transaction_timestamp, transaction_month, merchant_name, description,
    amount, is_refund, category_imputed
) VALUES (
    'TXN-2025-0001', 20250101, 2, 1,
    TO_TIMESTAMP('2025-01-01 10:42:27', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Prestige Estates', 'Monthly Apartment Rent', 20541.47, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0002', 20250101, 1, 5,
    TO_TIMESTAMP('2025-01-01 18:35:36', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Starbucks', 'Starbucks Coffee & Snacks', 477.66, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0003', 20250101, 3, 1,
    TO_TIMESTAMP('2025-01-01 22:57:43', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Airtel', 'Airtel Postpaid Mobile Bill', 644.41, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0004', 20250102, 4, 1,
    TO_TIMESTAMP('2025-01-02 07:03:49', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'IRCTC', 'IRCTC Train Ticket', 1261.40, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0006', 20250102, 6, 3,
    TO_TIMESTAMP('2025-01-02 13:36:34', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Apollo Pharmacy', 'Prescription Refill', 563.68, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0009', 20250103, 5, 1,
    TO_TIMESTAMP('2025-01-03 10:35:03', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Myntra', 'Myntra Clothing Order', 976.23, 0, 0
);

-- 5B. Imputed category examples (originally blank in raw_expenses.csv, category_imputed = 1)
INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0061', 20250120, 6, 1,
    TO_TIMESTAMP('2025-01-20 18:36:12', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Practo', 'Practo Online Doctor Consultation', 1022.74, 0, 1
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0063', 20250121, 1, 1,
    TO_TIMESTAMP('2025-01-21 10:01:47', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Swiggy', 'Swiggy Order - Late Night Biryani', 419.01, 0, 1
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0107', 20250202, 5, 3,
    TO_TIMESTAMP('2025-02-02 14:49:18', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'Flipkart', 'Flipkart Order - Kitchen Blender', 3173.40, 0, 1
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0128', 20250208, 4, 1,
    TO_TIMESTAMP('2025-02-08 11:47:06', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'Uber', 'Uber Ride - Downtown Meeting', 433.31, 0, 1
);

-- 5C. Refund examples (is_refund = 1, negative amount retained in net spend)
INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0150', 20250214, 4, 4,
    TO_TIMESTAMP('2025-02-14 09:24:24', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'IRCTC', 'Refund - Cancelled Train Reservation', -1165.07, 1, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0153', 20250215, 5, 2,
    TO_TIMESTAMP('2025-02-15 07:46:56', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'Croma', 'Refund - Returned USB Hub', -1246.71, 1, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0186', 20250224, 5, 1,
    TO_TIMESTAMP('2025-02-24 15:47:37', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'Myntra', 'Refund - Returned Apparel Item', -1584.92, 1, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0191', 20250225, 5, 2,
    TO_TIMESTAMP('2025-02-25 08:14:52', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'Amazon India', 'Refund - Returned Kitchen Appliance', -719.02, 1, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0431', 20250511, 1, 1,
    TO_TIMESTAMP('2025-05-11 19:17:04', 'YYYY-MM-DD HH24:MI:SS'), '2025-05',
    'Swiggy', 'Refund - Cancelled Food Order', -310.72, 1, 0
);

-- 5D. Month-end boundary examples (23:55:00 timestamps preserved in exact month)
INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0099', 20250131, 5, 1,
    TO_TIMESTAMP('2025-01-31 23:55:00', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Amazon India', 'Amazon Order - Home & Kitchen (Month-End)', 2170.14, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0100', 20250131, 1, 1,
    TO_TIMESTAMP('2025-01-31 23:55:00', 'YYYY-MM-DD HH24:MI:SS'), '2025-01',
    'Zomato', 'Zomato Food Delivery (Month-End)', 679.91, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0203', 20250228, 4, 1,
    TO_TIMESTAMP('2025-02-28 23:55:00', 'YYYY-MM-DD HH24:MI:SS'), '2025-02',
    'IndianOil', 'Petrol Refill (Month-End)', 2237.47, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0302', 20250331, 3, 2,
    TO_TIMESTAMP('2025-03-31 23:55:00', 'YYYY-MM-DD HH24:MI:SS'), '2025-03',
    'Airtel', 'Airtel Fiber Broadband Bill (Month-End)', 1250.02, 0, 0
);

INSERT INTO FACT_EXPENSES VALUES (
    'TXN-2025-0303', 20250331, 5, 1,
    TO_TIMESTAMP('2025-03-31 23:55:00', 'YYYY-MM-DD HH24:MI:SS'), '2025-03',
    'Amazon India', 'Amazon Order - Home & Kitchen (Month-End)', 6074.52, 0, 0
);

COMMIT;

