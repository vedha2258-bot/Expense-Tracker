from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
import sqlite3
import pandas as pd


CATEGORIES = [
    "Food & Dining",
    "Groceries",
    "Transportation",
    "Housing & Utilities",
    "Entertainment",
    "Shopping",
    "Health & Fitness",
    "Travel",
    "Other",
]


@dataclass
class Expense:
    id: int
    expense_date: str
    category: str
    description: str
    amount: float


class ExpenseTracker:
    """SQLite-backed personal expense tracker with analytics helpers."""

    def __init__(self, db_path: str | Path = "expenses.db") -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    expense_date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL CHECK (amount > 0)
                )
                """
            )

    def add_expense(
        self,
        amount: float,
        category: str,
        description: str = "",
        expense_date: str | date | None = None,
    ) -> int:
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        clean_category = category.strip()
        if not clean_category:
            raise ValueError("Category cannot be empty.")

        if expense_date is None:
            iso_date = date.today().isoformat()
        elif isinstance(expense_date, date):
            iso_date = expense_date.isoformat()
        else:
            datetime.strptime(expense_date.strip(), "%Y-%m-%d")
            iso_date = expense_date.strip()

        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO expenses (expense_date, category, description, amount)
                VALUES (?, ?, ?, ?)
                """,
                (iso_date, clean_category, description.strip(), round(float(amount), 2)),
            )
            return int(cursor.lastrowid)

    def delete_expense(self, expense_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            return cursor.rowcount > 0

    def get_expenses_df(self) -> pd.DataFrame:
        with self._connect() as conn:
            df = pd.read_sql_query(
                """
                SELECT id, expense_date, category, description, amount
                FROM expenses
                ORDER BY expense_date DESC, id DESC
                """,
                conn,
            )
        if not df.empty:
            df["expense_date"] = pd.to_datetime(df["expense_date"])
        return df

    def category_summary(self) -> pd.DataFrame:
        df = self.get_expenses_df()
        if df.empty:
            return pd.DataFrame(columns=["category", "total", "percentage"])
        grouped = (
            df.groupby("category", as_index=False)["amount"]
            .sum()
            .rename(columns={"amount": "total"})
            .sort_values("total", ascending=False)
        )
        grand_total = grouped["total"].sum()
        grouped["percentage"] = (grouped["total"] / grand_total * 100).round(2)
        return grouped

    def monthly_summary(self) -> pd.DataFrame:
        df = self.get_expenses_df()
        if df.empty:
            return pd.DataFrame(columns=["month", "total"])
        df["month"] = df["expense_date"].dt.to_period("M").astype(str)
        return (
            df.groupby("month", as_index=False)["amount"]
            .sum()
            .rename(columns={"amount": "total"})
            .sort_values("month")
        )

    def seed_sample_data(self) -> int:
        """Populate realistic sample expenses if the database is currently empty."""
        if not self.get_expenses_df().empty:
            return 0

        samples = [
            ("2026-10-03", "Housing & Utilities", "Monthly apartment rent", 1250.00),
            ("2026-10-06", "Groceries", "Supermarket weekly haul", 112.40),
            ("2026-10-11", "Transportation", "Metro transit pass", 65.00),
            ("2026-10-15", "Food & Dining", "Dinner with friends", 54.80),
            ("2026-10-22", "Entertainment", "Cinema tickets & snacks", 34.50),
            ("2026-11-03", "Housing & Utilities", "Monthly apartment rent", 1250.00),
            ("2026-11-05", "Housing & Utilities", "Electricity & internet bills", 138.20),
            ("2026-11-09", "Groceries", "Fresh produce & pantry items", 98.75),
            ("2026-11-14", "Shopping", "Winter jacket", 145.00),
            ("2026-11-19", "Health & Fitness", "Gym membership", 49.99),
            ("2026-11-26", "Food & Dining", "Weekend brunch", 42.30),
            ("2026-12-02", "Housing & Utilities", "Monthly apartment rent", 1250.00),
            ("2026-12-04", "Groceries", "Weekly groceries", 121.60),
            ("2026-12-08", "Transportation", "Fuel & highway toll", 58.90),
            ("2026-12-12", "Travel", "Train ticket for holiday trip", 185.00),
            ("2026-12-15", "Food & Dining", "Coffee & lunch", 24.50),
        ]
        for exp_date, cat, desc, amt in samples:
            self.add_expense(amount=amt, category=cat, description=desc, expense_date=exp_date)
        return len(samples)
