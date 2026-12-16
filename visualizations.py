from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import pandas as pd


def plot_category_breakdown(category_df: pd.DataFrame) -> Figure:
    """Create a horizontal bar chart and donut chart of spending by category."""
    fig, (ax_bar, ax_pie) = plt.subplots(1, 2, figsize=(12, 5))
    fig.patch.set_facecolor("white")

    if category_df.empty:
        for ax in (ax_bar, ax_pie):
            ax.text(0.5, 0.5, "No expense data available", ha="center", va="center")
            ax.axis("off")
        return fig

    ordered = category_df.sort_values("total", ascending=True)
    colors = plt.cm.Set2.colors

    bars = ax_bar.barh(ordered["category"], ordered["total"], color="#2b6cb0")
    ax_bar.set_title("Total Spending by Category", fontsize=12, fontweight="bold")
    ax_bar.set_xlabel("Amount ($)")
    ax_bar.grid(axis="x", linestyle="--", alpha=0.4)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)

    max_val = ordered["total"].max()
    ax_bar.set_xlim(0, max_val * 1.18)
    for bar in bars:
        width = bar.get_width()
        ax_bar.text(
            width + max_val * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"${width:,.2f}",
            va="center",
            fontsize=9,
        )

    wedges, _ = ax_pie.pie(
        category_df["total"],
        startangle=140,
        colors=colors[: len(category_df)],
        wedgeprops={"width": 0.45, "edgecolor": "white"},
    )
    ax_pie.set_title("Category Share (%)", fontsize=12, fontweight="bold")
    legend_labels = [
        f"{row.category} ({row.percentage:.1f}%)"
        for row in category_df.itertuples()
    ]
    ax_pie.legend(
        wedges,
        legend_labels,
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        fontsize=8.5,
        frameon=False,
    )

    fig.tight_layout()
    return fig


def plot_monthly_trend(monthly_df: pd.DataFrame) -> Figure:
    """Create a monthly spending trend line chart."""
    fig, ax = plt.subplots(figsize=(10, 4))
    fig.patch.set_facecolor("white")

    if monthly_df.empty:
        ax.text(0.5, 0.5, "No monthly data available", ha="center", va="center")
        ax.axis("off")
        return fig

    ax.plot(
        monthly_df["month"],
        monthly_df["total"],
        marker="o",
        linewidth=2.5,
        color="#2f855a",
    )
    ax.fill_between(monthly_df["month"], monthly_df["total"], color="#2f855a", alpha=0.12)
    ax.set_title("Monthly Spending Trend", fontsize=12, fontweight="bold")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Spent ($)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for row in monthly_df.itertuples():
        ax.annotate(
            f"${row.total:,.2f}",
            (row.month, row.total),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            fontsize=9,
        )

    fig.tight_layout()
    return fig
