#!/usr/bin/env python3
"""Render a high-resolution Star Schema ER diagram at /diagrams/star_schema.png."""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


# Table definition: (title, subtitle, header_color, x, y, width, [(badge, col_name, col_type), ...])
TableSpec = Tuple[str, str, str, float, float, float, List[Tuple[str, str, str]]]


def draw_table(
    ax: plt.Axes,
    title: str,
    subtitle: str,
    header_color: str,
    x: float,
    y_top: float,
    width: float,
    columns: List[Tuple[str, str, str]],
) -> dict:
    """Draw a database entity card anchored at top-left (x, y_top) and return connection anchors."""
    header_h = 0.62
    row_h = 0.31
    pad_bottom = 0.14
    total_h = header_h + len(columns) * row_h + pad_bottom
    y_bottom = y_top - total_h

    # Drop shadow
    shadow = FancyBboxPatch(
        (x + 0.06, y_bottom - 0.06),
        width,
        total_h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor="#CBD5E1",
        edgecolor="none",
        alpha=0.55,
        zorder=1,
    )
    ax.add_patch(shadow)

    # Card body
    body = FancyBboxPatch(
        (x, y_bottom),
        width,
        total_h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor="#FFFFFF",
        edgecolor="#475569",
        linewidth=1.4,
        zorder=2,
    )
    ax.add_patch(body)

    # Header bar
    header = FancyBboxPatch(
        (x, y_top - header_h),
        width,
        header_h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=header_color,
        edgecolor=header_color,
        linewidth=1.0,
        zorder=3,
    )
    ax.add_patch(header)

    # Square off bottom corners of header bar for crisp table header look
    ax.add_patch(
        plt.Rectangle(
            (x - 0.02, y_top - header_h - 0.02),
            width + 0.04,
            0.14,
            facecolor=header_color,
            edgecolor="none",
            zorder=3,
        )
    )

    ax.text(
        x + width / 2,
        y_top - 0.23,
        title,
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color="#FFFFFF",
        zorder=4,
    )
    ax.text(
        x + width / 2,
        y_top - 0.46,
        subtitle,
        ha="center",
        va="center",
        fontsize=8.0,
        color="#E2E8F0",
        zorder=4,
    )

    # Columns
    for i, (badge, col_name, col_type) in enumerate(columns):
        row_y = y_top - header_h - (i + 0.5) * row_h
        if i % 2 == 1:
            ax.add_patch(
                plt.Rectangle(
                    (x + 0.02, row_y - row_h / 2),
                    width - 0.04,
                    row_h,
                    facecolor="#F8FAFC",
                    edgecolor="none",
                    zorder=2,
                )
            )

        if badge:
            badge_bg = "#D97706" if badge == "PK" else "#2563EB"
            ax.text(
                x + 0.25,
                row_y,
                badge,
                ha="center",
                va="center",
                fontsize=7.2,
                fontweight="bold",
                color="#FFFFFF",
                bbox=dict(boxstyle="round,pad=0.18", facecolor=badge_bg, edgecolor="none"),
                zorder=4,
            )

        font_weight = "bold" if badge in ("PK", "FK") else "normal"
        ax.text(
            x + 0.54,
            row_y,
            col_name,
            ha="left",
            va="center",
            fontsize=8.6,
            fontweight=font_weight,
            fontfamily="DejaVu Sans Mono",
            color="#0F172A",
            zorder=4,
        )
        ax.text(
            x + width - 0.14,
            row_y,
            col_type,
            ha="right",
            va="center",
            fontsize=7.6,
            fontfamily="DejaVu Sans Mono",
            color="#64748B",
            zorder=4,
        )

    return {
        "left": (x - 0.02, y_top - total_h / 2),
        "right": (x + width + 0.02, y_top - total_h / 2),
        "top": (x + width / 2, y_top + 0.02),
        "bottom": (x + width / 2, y_bottom - 0.02),
        "y_top": y_top,
        "y_bottom": y_bottom,
        "x": x,
        "width": width,
        "total_h": total_h,
    }


def draw_relation(
    ax: plt.Axes,
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    label_start: str,
    label_end: str,
    mid_label: str,
    color: str = "#334155",
    linestyle: str = "-",
    rad: float = 0.0,
    start_offset: Tuple[float, float] = (0.0, 0.0),
    end_offset: Tuple[float, float] = (0.0, 0.0),
) -> None:
    """Draw a relationship connector with cardinality labels."""
    arrow = FancyArrowPatch(
        p1,
        p2,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=7,head_width=4.5",
        linewidth=1.7,
        linestyle=linestyle,
        color=color,
        zorder=5,
    )
    ax.add_patch(arrow)

    ax.text(
        p1[0] + start_offset[0],
        p1[1] + start_offset[1],
        label_start,
        ha="center",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color=color,
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#F8FAFC", edgecolor="none"),
        zorder=6,
    )
    ax.text(
        p2[0] + end_offset[0],
        p2[1] + end_offset[1],
        label_end,
        ha="center",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color=color,
        bbox=dict(boxstyle="round,pad=0.14", facecolor="#F8FAFC", edgecolor="none"),
        zorder=6,
    )

    mx = (p1[0] + p2[0]) / 2
    my = (p1[1] + p2[1]) / 2 + (0.22 if rad == 0 else -0.22 * rad * 3)
    ax.text(
        mx,
        my,
        mid_label,
        ha="center",
        va="center",
        fontsize=7.8,
        fontweight="bold",
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#E2E8F0", edgecolor="#CBD5E1", linewidth=0.8),
        zorder=6,
    )


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    out_path = base_dir / "diagrams" / "star_schema.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(16.5, 10.8), dpi=300)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#F8FAFC")
    ax.set_xlim(0, 16.5)
    ax.set_ylim(0, 10.8)
    ax.axis("off")

    # Title Banner
    ax.text(
        8.25,
        10.35,
        "HCL Expense Tracker — Oracle Star Schema ER Diagram",
        ha="center",
        va="center",
        fontsize=17,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        8.25,
        9.98,
        "Analytical Star Schema connecting FACT_EXPENSES with Calendar, Category, Payment Mode & Monthly Budget Targets",
        ha="center",
        va="center",
        fontsize=10.2,
        color="#475569",
    )

    # Table positions and schemas matching sql/01_ddl_star_schema.sql
    dim_date_cols = [
        ("PK", "date_key", "NUMBER(8)"),
        ("", "full_date", "DATE"),
        ("", "year_num", "NUMBER(4)"),
        ("", "quarter_num", "NUMBER(1)"),
        ("", "month_num", "NUMBER(2)"),
        ("", "month_name", "VARCHAR2(15)"),
        ("", "month_yyyy_mm", "CHAR(7)"),
        ("", "day_of_month", "NUMBER(2)"),
        ("", "day_name", "VARCHAR2(15)"),
        ("", "is_weekend", "NUMBER(1)"),
        ("", "is_month_end", "NUMBER(1)"),
    ]
    dim_cat_cols = [
        ("PK", "category_id", "NUMBER(4)"),
        ("", "category_name", "VARCHAR2(50)"),
        ("", "category_type", "VARCHAR2(20)"),
        ("", "description", "VARCHAR2(200)"),
    ]
    dim_pay_cols = [
        ("PK", "payment_mode_id", "NUMBER(4)"),
        ("", "payment_mode_name", "VARCHAR2(30)"),
        ("", "is_digital", "NUMBER(1)"),
    ]
    budget_cols = [
        ("PK", "budget_id", "NUMBER"),
        ("", "budget_month", "CHAR(7)"),
        ("FK", "category_id", "NUMBER(4)"),
        ("", "budget_limit", "NUMBER(12,2)"),
        ("", "warning_threshold_pct", "NUMBER(5,2)"),
    ]
    fact_cols = [
        ("PK", "transaction_id", "VARCHAR2(20)"),
        ("FK", "date_key", "NUMBER(8)"),
        ("FK", "category_id", "NUMBER(4)"),
        ("FK", "payment_mode_id", "NUMBER(4)"),
        ("", "transaction_timestamp", "TIMESTAMP(0)"),
        ("", "transaction_month", "CHAR(7)"),
        ("", "merchant_name", "VARCHAR2(100)"),
        ("", "description", "VARCHAR2(250)"),
        ("", "amount", "NUMBER(12,2)"),
        ("", "is_refund", "NUMBER(1)"),
        ("", "category_imputed", "NUMBER(1)"),
    ]

    # Draw entities
    dim_date = draw_table(ax, "DIM_DATE", "Calendar Dimension (365 rows)", "#0F766E", 0.55, 9.20, 4.10, dim_date_cols)
    dim_pay = draw_table(ax, "DIM_PAYMENT_MODE", "Payment Channel Dimension (6 rows)", "#0F766E", 0.55, 3.30, 4.10, dim_pay_cols)
    fact_exp = draw_table(ax, "FACT_EXPENSES", "Central Expense Fact Table (1,200 rows)", "#1E3A8A", 5.65, 7.80, 4.55, fact_cols)
    dim_cat = draw_table(ax, "DIM_CATEGORY", "Expense Category Dimension (6 rows)", "#0F766E", 11.85, 9.20, 4.10, dim_cat_cols)
    budgets = draw_table(ax, "BUDGET_LIMITS", "Monthly Budget Targets (72 rows)", "#7C2D12", 11.85, 4.20, 4.10, budget_cols)

    # Relationships
    # 1. DIM_DATE (1) -> FACT_EXPENSES (N)
    draw_relation(
        ax,
        (dim_date["right"][0], 8.20),
        (fact_exp["left"][0], 6.75),
        "1",
        "N",
        "date_key",
        color="#0F766E",
        start_offset=(0.20, 0.18),
        end_offset=(-0.20, 0.18),
    )

    # 2. DIM_PAYMENT_MODE (1) -> FACT_EXPENSES (N)
    draw_relation(
        ax,
        (dim_pay["right"][0], 2.20),
        (fact_exp["left"][0], 5.80),
        "1",
        "N",
        "payment_mode_id",
        color="#0F766E",
        start_offset=(0.20, 0.20),
        end_offset=(-0.22, -0.20),
    )

    # 3. DIM_CATEGORY (1) -> FACT_EXPENSES (N)
    draw_relation(
        ax,
        (dim_cat["left"][0], 8.25),
        (fact_exp["right"][0], 6.45),
        "1",
        "N",
        "category_id",
        color="#0F766E",
        start_offset=(-0.20, 0.18),
        end_offset=(0.20, 0.18),
    )

    # 4. DIM_CATEGORY (1) -> BUDGET_LIMITS (N)
    draw_relation(
        ax,
        dim_cat["bottom"],
        budgets["top"],
        "1",
        "N",
        "category_id",
        color="#7C2D12",
        start_offset=(0.22, -0.22),
        end_offset=(0.22, 0.22),
    )

    # 5. Analytical bridge: FACT_EXPENSES (N) .. BUDGET_LIMITS (1) on (month, category_id)
    draw_relation(
        ax,
        (fact_exp["right"][0], 4.65),
        (budgets["left"][0], 2.90),
        "N",
        "1",
        "month +\ncategory_id",
        color="#475569",
        linestyle="--",
        start_offset=(0.22, 0.18),
        end_offset=(-0.22, -0.18),
    )

    # Legend / Footer
    ax.add_patch(
        FancyBboxPatch(
            (0.55, 0.25),
            15.40,
            0.62,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            linewidth=1.0,
            zorder=2,
        )
    )
    ax.text(0.90, 0.56, "PK", ha="center", va="center", fontsize=8, fontweight="bold", color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#D97706", edgecolor="none"), zorder=3)
    ax.text(1.22, 0.56, "Primary Key", ha="left", va="center", fontsize=8.8, color="#1E293B", zorder=3)

    ax.text(2.75, 0.56, "FK", ha="center", va="center", fontsize=8, fontweight="bold", color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#2563EB", edgecolor="none"), zorder=3)
    ax.text(3.07, 0.56, "Foreign Key", ha="left", va="center", fontsize=8.8, color="#1E293B", zorder=3)

    ax.plot([4.55, 5.15], [0.56, 0.56], color="#0F766E", linewidth=2.0, zorder=3)
    ax.text(5.28, 0.56, "1:N Foreign Key Relationship", ha="left", va="center", fontsize=8.8, color="#1E293B", zorder=3)

    ax.plot([8.25, 8.85], [0.56, 0.56], color="#475569", linewidth=1.8, linestyle="--", zorder=3)
    ax.text(8.98, 0.56, "Monthly Budget Reconciliation Join (transaction_month = budget_month & category_id)",
            ha="left", va="center", fontsize=8.8, color="#1E293B", zorder=3)

    plt.tight_layout(pad=0.4)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved ER diagram to {out_path}")


if __name__ == "__main__":
    main()
