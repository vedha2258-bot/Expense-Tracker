import tempfile
import unittest
from pathlib import Path
from tracker import ExpenseTracker


class TestExpenseTracker(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_expenses.db"
        self.tracker = ExpenseTracker(self.db_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_and_fetch_expense(self) -> None:
        exp_id = self.tracker.add_expense(45.50, "Groceries", "Vegetables", "2026-12-10")
        self.assertEqual(exp_id, 1)
        df = self.tracker.get_expenses_df()
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["category"], "Groceries")
        self.assertAlmostEqual(df.iloc[0]["amount"], 45.50)

    def test_summaries(self) -> None:
        self.tracker.add_expense(100.0, "Food & Dining", "Dinner", "2026-11-10")
        self.tracker.add_expense(300.0, "Travel", "Flight", "2026-12-05")

        cat_summary = self.tracker.category_summary()
        self.assertEqual(cat_summary.iloc[0]["category"], "Travel")
        self.assertAlmostEqual(cat_summary.iloc[0]["percentage"], 75.0)

        month_summary = self.tracker.monthly_summary()
        self.assertEqual(list(month_summary["month"]), ["2026-11", "2026-12"])

    def test_delete_and_validation(self) -> None:
        exp_id = self.tracker.add_expense(20.0, "Other", "Book", "2026-12-01")
        self.assertTrue(self.tracker.delete_expense(exp_id))
        self.assertFalse(self.tracker.delete_expense(exp_id))

        with self.assertRaises(ValueError):
            self.tracker.add_expense(-10.0, "Other")


if __name__ == "__main__":
    unittest.main()
