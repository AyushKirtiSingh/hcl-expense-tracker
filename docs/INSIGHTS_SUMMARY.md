# Expense Insights & Cost-Saving Summary (2025)

## 1. Executive Summary

Across all 12 months of 2025 (`1,200` transactions), total **Gross Spend** was **2,313,418.18**, offset by **12,708.21** in **Refunds** (`15` transactions), resulting in a **Total Net Spend** of **2,300,709.97** against an annual budget of **2,897,815.47** (**79.39%** overall utilization). Despite staying under budget overall, **6 category-months breached 100%** of their limits and **8 category-months triggered warnings (85%–99.99%)**.

---

## 2. Category Spend Breakdown

| Category | Transactions | Net Spend | Share of Net Spend | Avg Ticket | Refunds (`#` / Amount) |
|---|---:|---:|---:|---:|---:|
| **Shopping** | 210 | 709,489.69 | **30.84%** | 3,378.52 | 4 / -5,049.07 |
| **Food** | 460 | 502,289.57 | **21.83%** | 1,091.93 | 3 / -1,130.70 |
| **Travel** | 231 | 462,394.41 | **20.10%** | 2,001.71 | 4 / -3,647.06 |
| **Rent** | 13 | 265,644.99 | **11.55%** | 20,434.23 | 0 / 0.00 |
| **Utilities** | 170 | 197,202.78 | **8.57%** | 1,160.02 | 2 / -1,299.93 |
| **Healthcare** | 116 | 163,688.53 | **7.11%** | 1,411.11 | 2 / -1,581.45 |

- **Top 3 Categories (`Shopping`, `Food`, `Travel`)** account for **72.77%** (`1,674,173.67`) of total annual net spend.
- **Food** has the highest transaction frequency (`460` transactions, `38.3%` of all volume), driven by frequent small-to-medium orders (`Swiggy`, `Zomato`, `BigBasket`, `DMart`).
- **Shopping** has the largest non-rent average ticket (`3,378.52`), led by electronics (`Croma`: `180,102.25`), e-commerce (`Amazon India`: `162,955.82`), and home furnishings (`IKEA`: `150,131.43`).

---

## 3. Monthly Spend Trends

- **Highest Spend Month:** **July 2025** (`221,737.94`, `99` transactions), closely followed by **August 2025** (`218,195.50`).
- **Lowest Spend Month:** **May 2025** (`142,784.53`, `-24.39%` MoM drop from April's `188,836.67`).
- **Sharpest Rebound:** **June 2025** jumped **+31.97%** MoM (`+45,648.83` over May).
- **Digital Payment Dominance:** `UPI` (`441` tx, `718,301.00`) and `Credit Card` (`355` tx, `680,124.88`) handle **60.78%** of total net spend (`Cash` is only `25` tx, `54,085.81`).

---

## 4. Refund Patterns

- **15 refund transactions** totaled **12,708.21** (`0.55%` of gross spend), concentrated in four months (`2025-02`, `2025-05`, `2025-08`, `2025-11`).
- **Category concentration:** `Shopping` (`4` refunds, `-5,049.07`, `39.7%` of all refund value) and `Travel` (`4` refunds, `-3,647.06`, `28.7%` of all refund value) together represent **68.4%** of total refunds.
- **Payment mode concentration:** `Credit Card` (`4` refunds, `-5,599.26`) and `UPI` (`6` refunds, `-3,860.85`) account for **74.4%** of refunded value.

---

## 5. Budget Breaches & Warnings

### Breaches (`>= 100%` Utilization — 6 Category-Months)
| Month | Category | Budget Limit | Net Spend | Variance | Utilization |
|---|---|---:|---:|---:|---:|
| `2025-02` | Shopping | 49,750.00 | 65,337.71 | -15,587.71 | **131.33%** |
| `2025-10` | Shopping | 42,800.00 | 54,892.36 | -12,092.36 | **128.25%** |
| `2025-12` | Food | 33,750.00 | 40,167.12 | -6,417.12 | **119.01%** |
| `2025-05` | Travel | 30,750.00 | 36,538.37 | -5,788.37 | **118.82%** |
| `2025-11` | Travel | 21,850.00 | 25,426.70 | -3,576.70 | **116.37%** |
| `2025-08` | Food | 35,350.00 | 40,892.93 | -5,542.93 | **115.68%** |

Total overspend across the 6 breached category-months is **49,005.19**.

### Warnings (`85% – 99.99%` Utilization — 8 Category-Months)
- `2025-10 Utilities` (`97.15%`), `2025-09 Rent` (`95.12%`), `2025-07 Shopping` (`94.30%`), `2025-01 Food` (`93.33%`), `2025-03 Utilities` (`93.28%`), `2025-12 Shopping` (`92.58%`), `2025-06 Healthcare` (`91.87%`), and `2025-04 Travel` (`91.75%`).

---

## 6. Actionable Cost-Saving Recommendations

1. **Cap Discretionary E-Commerce & Electronics (`Shopping`):**
   - `Shopping` drove the two worst breaches (`2025-02` at `131.33%` and `2025-10` at `128.25%`) and `39.7%` of all product returns. Introducing a 48-hour cooling-off rule on `Croma`, `Amazon India`, and `IKEA` purchases above `3,000` can eliminate impulse overspend and reduce return friction.
2. **Shift Food Delivery to Scheduled Grocery Runs (`Food`):**
   - With `460` transactions (`~38` orders/month) and breaches in `2025-08` (`115.68%`) and `2025-12` (`119.01%`), shifting `20%` of on-demand `Swiggy`/`Zomato` orders to planned `DMart`/`BigBasket` staples can save roughly `4,000–6,000/month` during peak months.
3. **Lock Travel Bookings Early (`Travel`):**
   - `IndiGo` flights alone represent `255,452.05` (`55.2%` of all `Travel` spend), and `Travel` breached budgets in `2025-05` (`118.82%`) and `2025-11` (`116.37%`) while incurring `3,647.06` in cancellation refunds. Booking domestic flights 21+ days ahead and choosing refundable fares only for uncertain trips reduces both base fares and cancellation losses.
4. **Automate Mid-Month `85%` Alert Checks:**
   - Run `CHECK_MONTHLY_BUDGET` (or trigger `TRG_FACT_EXPENSES_BUDGET_AUDIT`) mid-month so `WARNING` events (`85%` threshold) freeze discretionary `Shopping` and `Food` delivery before reaching `100%` breach.

