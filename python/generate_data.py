#!/usr/bin/env python3
"""Generate synthetic personal expense and monthly budget CSV datasets."""

from __future__ import annotations

import calendar
import csv
import random
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

SEED = 42
YEAR = 2025
TOTAL_TRANSACTIONS = 1200
BLANK_CATEGORY_COUNT = 20
REFUND_COUNT = 15
MONTH_END_BOUNDARY_COUNT = 15

CATEGORIES = ["Food", "Rent", "Utilities", "Travel", "Shopping", "Healthcare"]
PAYMENT_MODES = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Wallet", "Cash"]

# (merchant_name, description_templates, (min_amount, max_amount), preferred_modes)
CATEGORY_CATALOG: Dict[str, List[Tuple[str, List[str], Tuple[float, float], List[str]]]] = {
    "Food": [
        ("Swiggy", ["Swiggy Order - Lunch", "Swiggy Order - Dinner", "Swiggy Instamart Groceries"], (180, 1250), ["UPI", "Credit Card", "Wallet"]),
        ("Zomato", ["Zomato Food Delivery", "Zomato Dining Bill"], (220, 1450), ["UPI", "Credit Card"]),
        ("BigBasket", ["BigBasket Weekly Groceries", "BigBasket Fresh Produce"], (450, 2800), ["UPI", "Credit Card", "Debit Card"]),
        ("Starbucks", ["Starbucks Coffee & Snacks", "Cafe Beverage Purchase"], (260, 850), ["Credit Card", "UPI", "Wallet"]),
        ("DMart", ["DMart Supermarket Essentials", "Monthly Pantry Shopping"], (600, 3500), ["Debit Card", "UPI", "Cash"]),
    ],
    "Rent": [
        ("Prestige Estates", ["Monthly Apartment Rent", "Residential Lease Payment"], (18000, 24000), ["Net Banking", "UPI"]),
        ("MyGate Society", ["Apartment Maintenance & Rent", "Society Rent & Charges"], (2500, 5500), ["Net Banking", "UPI"]),
    ],
    "Utilities": [
        ("BESCOM", ["Electricity Bill Payment", "Monthly Power Utility Bill"], (950, 3200), ["UPI", "Net Banking"]),
        ("Airtel", ["Airtel Fiber Broadband Bill", "Airtel Postpaid Mobile Bill"], (599, 1499), ["UPI", "Credit Card"]),
        ("JioFiber", ["JioFiber Internet Renewal", "Monthly Broadband Recharge"], (699, 1199), ["UPI", "Wallet"]),
        ("Indane Gas", ["LPG Cylinder Refill", "Piped Gas Utility Bill"], (850, 1250), ["UPI", "Debit Card"]),
        ("BWSSB", ["Municipal Water Bill", "Monthly Water Utility Charge"], (350, 900), ["Net Banking", "UPI"]),
    ],
    "Travel": [
        ("Uber", ["Uber Ride - Office Commute", "Uber Ride - Airport Drop"], (140, 1150), ["UPI", "Wallet", "Credit Card"]),
        ("Ola", ["Ola Cab Ride", "Ola Auto Commute"], (110, 850), ["UPI", "Wallet"]),
        ("IndiGo", ["IndiGo Flight Booking", "Domestic Airfare Ticket"], (3200, 8500), ["Credit Card", "Net Banking"]),
        ("IRCTC", ["IRCTC Train Ticket", "Express Rail Reservation"], (450, 2600), ["UPI", "Credit Card", "Net Banking"]),
        ("IndianOil", ["Petrol Refill", "Fuel Station Purchase"], (800, 3200), ["Credit Card", "UPI", "Debit Card"]),
    ],
    "Shopping": [
        ("Amazon India", ["Amazon Order - Home & Kitchen", "Amazon Electronics Accessory"], (499, 6500), ["Credit Card", "UPI"]),
        ("Flipkart", ["Flipkart Apparel Purchase", "Flipkart Household Items"], (550, 4800), ["Credit Card", "Debit Card", "UPI"]),
        ("Myntra", ["Myntra Clothing Order", "Footwear & Accessories"], (799, 4200), ["Credit Card", "UPI"]),
        ("Croma", ["Croma Gadgets & Cables", "Electronics Store Purchase"], (900, 7500), ["Credit Card", "Debit Card"]),
        ("IKEA", ["IKEA Home Decor & Storage", "Furniture & Organizers"], (1200, 6800), ["Credit Card", "Debit Card"]),
    ],
    "Healthcare": [
        ("Apollo Pharmacy", ["Apollo Pharmacy - Medicines", "Prescription Refill"], (240, 2400), ["UPI", "Credit Card", "Debit Card"]),
        ("1mg", ["Tata 1mg Medicine Order", "Health Supplements Purchase"], (350, 2200), ["UPI", "Credit Card"]),
        ("Practo", ["Doctor Consultation Fee", "Specialist Clinic Visit"], (500, 1800), ["UPI", "Credit Card"]),
        ("Dr Lal PathLabs", ["Diagnostic Blood Test", "Annual Health Checkup"], (750, 4200), ["Debit Card", "UPI", "Credit Card"]),
    ],
}

# 20 deliberate blank-category rows with unmistakable merchant/description clues
UNCATEGORISED_TEMPLATES: List[Tuple[str, str, str, Tuple[float, float], str]] = [
    ("Swiggy", "Swiggy Order - Late Night Biryani", "Food", (320, 680), "UPI"),
    ("Uber", "Uber Ride - Downtown Meeting", "Travel", (210, 540), "UPI"),
    ("Apollo Pharmacy", "Apollo Pharmacy - Fever & Cold Meds", "Healthcare", (290, 890), "Debit Card"),
    ("Zomato", "Zomato Order - Weekend Dinner", "Food", (450, 1150), "Credit Card"),
    ("Ola", "Ola Ride - Railway Station", "Travel", (180, 480), "Wallet"),
    ("Amazon India", "Amazon Order - Wireless Mouse & Desk Mat", "Shopping", (899, 2499), "Credit Card"),
    ("BESCOM", "BESCOM Electricity Bill Payment", "Utilities", (1200, 2600), "UPI"),
    ("1mg", "Tata 1mg Pharmacy - Vitamin Supplements", "Healthcare", (450, 1300), "UPI"),
    ("BigBasket", "BigBasket Order - Fresh Vegetables & Milk", "Food", (520, 1450), "UPI"),
    ("Airtel", "Airtel Fiber Broadband Monthly Bill", "Utilities", (799, 1299), "Net Banking"),
    ("Myntra", "Myntra Order - Running Shoes", "Shopping", (1800, 3900), "Credit Card"),
    ("IRCTC", "IRCTC Train Ticket Booking", "Travel", (650, 1950), "UPI"),
    ("Practo", "Practo Online Doctor Consultation", "Healthcare", (600, 1200), "UPI"),
    ("Flipkart", "Flipkart Order - Kitchen Blender", "Shopping", (1400, 3200), "Debit Card"),
    ("Swiggy", "Swiggy Order - Breakfast Combo", "Food", (190, 420), "Wallet"),
    ("Uber", "Uber Ride - Airport Pickup", "Travel", (550, 1100), "Credit Card"),
    ("Apollo Pharmacy", "Apollo Pharmacy - First Aid & Bandages", "Healthcare", (250, 750), "Cash"),
    ("JioFiber", "JioFiber Broadband Recharge", "Utilities", (699, 1099), "UPI"),
    ("Prestige Estates", "Monthly Apartment Rent Payment", "Rent", (18500, 21500), "Net Banking"),
    ("Starbucks", "Starbucks Coffee & Sandwich Order", "Food", (350, 780), "Credit Card"),
]

REFUND_TEMPLATES: List[Tuple[str, str, str, Tuple[float, float], str]] = [
    ("Amazon India", "Refund - Returned Kitchen Appliance", "Shopping", (650, 2800), "Credit Card"),
    ("Swiggy", "Refund - Cancelled Food Order", "Food", (220, 650), "UPI"),
    ("Flipkart", "Refund - Size Exchange Credit", "Shopping", (799, 2200), "Credit Card"),
    ("IndiGo", "Refund - Cancelled Flight Segment", "Travel", (1800, 4200), "Credit Card"),
    ("Myntra", "Refund - Returned Apparel Item", "Shopping", (899, 2500), "UPI"),
    ("Zomato", "Refund - Missing Item Adjustment", "Food", (150, 480), "Wallet"),
    ("Uber", "Refund - Duplicate Ride Charge Reversal", "Travel", (180, 520), "UPI"),
    ("Apollo Pharmacy", "Refund - Returned Unopened Medicine", "Healthcare", (240, 780), "Debit Card"),
    ("IRCTC", "Refund - Cancelled Train Reservation", "Travel", (450, 1650), "Net Banking"),
    ("1mg", "Refund - Out of Stock Lab Item", "Healthcare", (320, 950), "UPI"),
    ("BESCOM", "Refund - Excess Utility Bill Adjustment", "Utilities", (300, 850), "Net Banking"),
    ("BigBasket", "Refund - Damaged Produce Credit", "Food", (180, 550), "Wallet"),
    ("Croma", "Refund - Returned USB Hub", "Shopping", (599, 1499), "Credit Card"),
    ("Ola", "Refund - Fare Overcharge Adjustment", "Travel", (120, 410), "UPI"),
    ("Airtel", "Refund - Security Deposit Credit", "Utilities", (400, 1000), "UPI"),
]


def random_timestamp_in_month(rng: random.Random, year: int, month: int) -> datetime:
    """Return a random timestamp within the given month, avoiding 23:55:00 on month-end."""
    last_day = calendar.monthrange(year, month)[1]
    while True:
        day = rng.randint(1, last_day)
        hour = rng.randint(7, 22)
        minute = rng.randint(0, 59)
        second = rng.randint(0, 59)
        if not (day == last_day and hour == 23 and minute == 55):
            return datetime(year, month, day, hour, minute, second)


def generate_transactions(rng: random.Random) -> List[dict]:
    """Generate 1,200 transactions with deliberate edge cases."""
    records: List[dict] = []

    # 1. Generate 20 blank-category rows spread across months
    for idx, (merchant, desc, inferred_cat, amt_range, mode) in enumerate(UNCATEGORISED_TEMPLATES):
        month = (idx % 12) + 1
        dt = random_timestamp_in_month(rng, YEAR, month)
        amount = round(rng.uniform(*amt_range), 2)
        records.append({
            "transaction_date": dt,
            "merchant_name": merchant,
            "description": desc,
            "category": "",
            "payment_mode": mode,
            "amount": amount,
            "_inferred_category": inferred_cat,
            "_tag": "blank_category",
        })

    # 2. Generate 15 negative-amount refund rows
    for idx, (merchant, desc, cat, amt_range, mode) in enumerate(REFUND_TEMPLATES):
        month = ((idx * 3 + 1) % 12) + 1
        dt = random_timestamp_in_month(rng, YEAR, month)
        amount = -round(rng.uniform(*amt_range), 2)
        records.append({
            "transaction_date": dt,
            "merchant_name": merchant,
            "description": desc,
            "category": cat,
            "payment_mode": mode,
            "amount": amount,
            "_inferred_category": cat,
            "_tag": "refund",
        })

    # 3. Generate 15 month-end boundary rows at exactly 23:55:00
    # Include all 12 month-ends (Jan 31, Feb 28, Mar 31, Apr 30, ..., Dec 31) + 3 extra month-ends
    boundary_months = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 3, 4]
    boundary_cats = ["Food", "Travel", "Shopping", "Utilities", "Healthcare"]
    for idx, month in enumerate(boundary_months):
        last_day = calendar.monthrange(YEAR, month)[1]
        dt = datetime(YEAR, month, last_day, 23, 55, 0)
        cat = boundary_cats[idx % len(boundary_cats)]
        merchant, descs, amt_range, modes = rng.choice(CATEGORY_CATALOG[cat])
        desc = f"{rng.choice(descs)} (Month-End)"
        amount = round(rng.uniform(*amt_range), 2)
        records.append({
            "transaction_date": dt,
            "merchant_name": merchant,
            "description": desc,
            "category": cat,
            "payment_mode": rng.choice(modes),
            "amount": amount,
            "_inferred_category": cat,
            "_tag": "month_end_boundary",
        })

    # 4. Fill remaining standard transactions across 12 months
    # Monthly Rent: ensure 1 primary rent transaction per month (12)
    for month in range(1, 13):
        day = rng.randint(1, 5)
        dt = datetime(YEAR, month, day, rng.randint(9, 18), rng.randint(0, 59), rng.randint(0, 59))
        merchant, descs, amt_range, modes = CATEGORY_CATALOG["Rent"][0]
        records.append({
            "transaction_date": dt,
            "merchant_name": merchant,
            "description": descs[0],
            "category": "Rent",
            "payment_mode": rng.choice(modes),
            "amount": round(rng.uniform(*amt_range), 2),
            "_inferred_category": "Rent",
            "_tag": "standard",
        })

    # Non-rent weights for realistic distribution across remaining transactions
    non_rent_cats = ["Food", "Utilities", "Travel", "Shopping", "Healthcare"]
    non_rent_weights = [0.38, 0.14, 0.20, 0.18, 0.10]

    # Distribute remaining across all 12 months evenly
    standard_needed = TOTAL_TRANSACTIONS - len(records)
    for idx in range(standard_needed):
        month = (idx % 12) + 1
        cat = rng.choices(non_rent_cats, weights=non_rent_weights, k=1)[0]
        merchant, descs, amt_range, modes = rng.choice(CATEGORY_CATALOG[cat])
        dt = random_timestamp_in_month(rng, YEAR, month)
        amount = round(rng.uniform(*amt_range), 2)
        records.append({
            "transaction_date": dt,
            "merchant_name": merchant,
            "description": rng.choice(descs),
            "category": cat,
            "payment_mode": rng.choice(modes),
            "amount": amount,
            "_inferred_category": cat,
            "_tag": "standard",
        })

    # Sort chronologically and assign sequential transaction_id
    records.sort(key=lambda r: (r["transaction_date"], r["merchant_name"]))
    for i, rec in enumerate(records, start=1):
        rec["transaction_id"] = f"TXN-{YEAR}-{i:04d}"

    return records


def generate_monthly_budgets(records: List[dict]) -> List[dict]:
    """
    Create monthly budget limits for all 12 months x 6 categories (72 rows).

    Budgets are calibrated so that:
    - At least 4 category-months exceed 100% of budget (breaches)
    - Several category-months fall strictly between 85% and 100% (warnings)
    - Remainder stay comfortably under 85% (normal)
    Calibration checks both explicit-category spend and inferred-category spend.
    """
    explicit_spend: Dict[Tuple[str, str], float] = defaultdict(float)
    inferred_spend: Dict[Tuple[str, str], float] = defaultdict(float)

    for rec in records:
        month_key = rec["transaction_date"].strftime("%Y-%m")
        amt = rec["amount"]
        if rec["category"]:
            explicit_spend[(month_key, rec["category"])] += amt
        inferred_spend[(month_key, rec["_inferred_category"])] += amt

    # Target category-months for breaches (>100%) and warnings (85%-100%)
    breach_targets = {
        ("2025-02", "Shopping"): 0.80,   # spend / 0.80 => ~125% utilization
        ("2025-05", "Travel"): 0.85,     # ~118%
        ("2025-08", "Food"): 0.88,       # ~114%
        ("2025-10", "Shopping"): 0.78,   # ~128%
        ("2025-11", "Travel"): 0.86,     # ~116%
        ("2025-12", "Food"): 0.84,       # ~119%
    }
    warning_targets = {
        ("2025-01", "Food"): 1.08,       # ~92.6%
        ("2025-03", "Utilities"): 1.07,  # ~93.5%
        ("2025-04", "Travel"): 1.10,     # ~90.9%
        ("2025-06", "Healthcare"): 1.09, # ~91.7%
        ("2025-07", "Shopping"): 1.06,   # ~94.3%
        ("2025-09", "Rent"): 1.05,       # ~95.2%
        ("2025-10", "Utilities"): 1.11,  # ~90.1%
        ("2025-12", "Shopping"): 1.08,   # ~92.6%
    }

    budgets: List[dict] = []
    for m in range(1, 13):
        month_key = f"{YEAR}-{m:02d}"
        for cat in CATEGORIES:
            exp_total = max(explicit_spend[(month_key, cat)], 1.0)
            inf_total = max(inferred_spend[(month_key, cat)], 1.0)
            key = (month_key, cat)

            if key in breach_targets:
                # Use min of explicit/inferred so BOTH exceed 100%
                base = min(exp_total, inf_total)
                budget = round(base * breach_targets[key] / 50.0) * 50.0
                if budget >= base:
                    budget = round(base * 0.85, 2)
            elif key in warning_targets:
                # Set budget so both explicit and inferred fall inside (0.85, 1.00)
                avg_total = (exp_total + inf_total) / 2.0
                budget = round(avg_total * warning_targets[key] / 50.0) * 50.0
                # Ensure strictly within 86%-98% for explicit & inferred if close
                low_bound = max(exp_total, inf_total) / 0.98
                high_bound = min(exp_total, inf_total) / 0.86
                if low_bound <= high_bound and not (low_bound <= budget <= high_bound):
                    budget = round((low_bound + high_bound) / 2.0, 2)
            else:
                # Normal month: comfortable headroom (~65%-78% utilization)
                base = max(exp_total, inf_total)
                budget = round((base * 1.35) / 100.0) * 100.0
                if budget <= base * 1.20:
                    budget = round(base * 1.35, 2)

            budgets.append({
                "month": month_key,
                "category": cat,
                "budget_limit": f"{budget:.2f}",
            })

    return budgets


def write_outputs(base_dir: Path, records: List[dict], budgets: List[dict]) -> Tuple[Path, Path]:
    """Write raw_expenses.csv and monthly_budgets.csv into /data."""
    data_dir = base_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    expenses_path = data_dir / "raw_expenses.csv"
    budgets_path = data_dir / "monthly_budgets.csv"

    expense_fields = [
        "transaction_id",
        "transaction_date",
        "merchant_name",
        "description",
        "category",
        "payment_mode",
        "amount",
    ]
    with expenses_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=expense_fields)
        writer.writeheader()
        for rec in records:
            writer.writerow({
                "transaction_id": rec["transaction_id"],
                "transaction_date": rec["transaction_date"].strftime("%Y-%m-%d %H:%M:%S"),
                "merchant_name": rec["merchant_name"],
                "description": rec["description"],
                "category": rec["category"],
                "payment_mode": rec["payment_mode"],
                "amount": f"{rec['amount']:.2f}",
            })

    budget_fields = ["month", "category", "budget_limit"]
    with budgets_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=budget_fields)
        writer.writeheader()
        writer.writerows(budgets)

    return expenses_path, budgets_path


def verify_outputs(expenses_path: Path, budgets_path: Path) -> None:
    """Read generated CSVs back from disk and assert all constraints & print summary."""
    with expenses_path.open("r", newline="", encoding="utf-8") as f:
        exp_rows = list(csv.DictReader(f))

    with budgets_path.open("r", newline="", encoding="utf-8") as f:
        bud_rows = list(csv.DictReader(f))

    blank_cat_rows = [r for r in exp_rows if r["category"] == ""]
    negative_rows = [r for r in exp_rows if float(r["amount"]) < 0]
    month_end_rows = []
    for r in exp_rows:
        dt = datetime.strptime(r["transaction_date"], "%Y-%m-%d %H:%M:%S")
        last_day = calendar.monthrange(dt.year, dt.month)[1]
        if dt.day == last_day and dt.hour == 23 and dt.minute == 55:
            month_end_rows.append(r)

    assert len(exp_rows) == TOTAL_TRANSACTIONS, f"Expected {TOTAL_TRANSACTIONS} rows, got {len(exp_rows)}"
    assert len(blank_cat_rows) == BLANK_CATEGORY_COUNT, f"Expected {BLANK_CATEGORY_COUNT} blank category rows, got {len(blank_cat_rows)}"
    assert len(negative_rows) == REFUND_COUNT, f"Expected {REFUND_COUNT} negative rows, got {len(negative_rows)}"
    assert len(month_end_rows) == MONTH_END_BOUNDARY_COUNT, f"Expected {MONTH_END_BOUNDARY_COUNT} month-end rows, got {len(month_end_rows)}"
    assert len(bud_rows) == 72, f"Expected 72 budget rows, got {len(bud_rows)}"

    # Check budget breaches (>100%) and warnings (85%-100%) on explicit-category net spend
    spend_by_key: Dict[Tuple[str, str], float] = defaultdict(float)
    for r in exp_rows:
        if r["category"]:
            month_key = r["transaction_date"][:7]
            spend_by_key[(month_key, r["category"])] += float(r["amount"])

    breaches = []
    warnings = []
    for b in bud_rows:
        key = (b["month"], b["category"])
        limit = float(b["budget_limit"])
        actual = spend_by_key[key]
        pct = (actual / limit) * 100.0 if limit else 0.0
        if pct > 100.0:
            breaches.append((key, actual, limit, pct))
        elif 85.0 <= pct <= 100.0:
            warnings.append((key, actual, limit, pct))

    assert len(breaches) >= 4, f"Expected >= 4 breaches, got {len(breaches)}"
    assert len(warnings) >= 4, f"Expected several warnings (85%-100%), got {len(warnings)}"

    print(f"Created {expenses_path}: {len(exp_rows)} rows")
    print(f"Created {budgets_path}: {len(bud_rows)} rows")
    print(f"Edge cases verified -> blank_category={len(blank_cat_rows)}, refunds={len(negative_rows)}, month_end_23_55={len(month_end_rows)}")
    print(f"Budget status -> breaches (>100%): {len(breaches)}, warnings (85%-100%): {len(warnings)}")
    for (m, c), act, lim, pct in breaches:
        print(f"  BREACH  {m} {c:10s}: {act:10.2f} / {lim:10.2f} ({pct:.1f}%)")
    for (m, c), act, lim, pct in warnings:
        print(f"  WARNING {m} {c:10s}: {act:10.2f} / {lim:10.2f} ({pct:.1f}%)")


def main() -> None:
    rng = random.Random(SEED)
    base_dir = Path(__file__).resolve().parent.parent
    records = generate_transactions(rng)
    budgets = generate_monthly_budgets(records)
    expenses_path, budgets_path = write_outputs(base_dir, records, budgets)
    verify_outputs(expenses_path, budgets_path)


if __name__ == "__main__":
    main()
