
from expense_tracker import Expense, ExpenseTracker, FinancialRecord

def test_expense_creation():
    expense = Expense(25.50, "Food", "2026-12-01", "Lunch")

    assert expense.amount == 25.50
    assert expense.category == "Food"
    assert expense.date == "2026-12-01"
    assert expense.description == "Lunch"


def test_expense_display():
    expense = Expense(25.50, "Food", "2026-12-01", "Lunch")

    assert str(expense) == "$25.50 | Food | 2026-12-01 | Lunch"


def test_add_expense():
    tracker = ExpenseTracker(":memory:")
    expense = Expense(25.50, "Food", "2026-12-01", "Lunch")

    tracker.add_expense(expense)

    assert len(tracker.expenses) == 1
    assert tracker.expenses[0] == expense


def test_multiple_expenses():
    tracker = ExpenseTracker(":memory:")

    expense1 = Expense(25.50, "Food", "2026-12-01", "Lunch")
    expense2 = Expense(40.00, "Shopping", "2026-12-01", "Clothes")

    tracker.add_expense(expense1)
    tracker.add_expense(expense2)

    assert len(tracker.expenses) == 2


def test_calculate_total():
    tracker = ExpenseTracker(":memory:")

    tracker.add_expense(Expense(25.50, "Food", "2026-12-01", "Lunch"))
    tracker.add_expense(Expense(40.00, "Shopping", "2026-12-01", "Clothes"))

    assert tracker.calculate_total() == 65.50


def test_spending_by_category():
    tracker = ExpenseTracker(":memory:")

    tracker.add_expense(Expense(25.50, "Food", "2026-12-01", "Lunch"))
    tracker.add_expense(Expense(15.00, "Food", "2026-12-01", "Dinner"))
    tracker.add_expense(Expense(40.00, "Shopping", "2026-12-01", "Clothes"))

    totals = tracker.spending_by_category()

    assert totals["Food"] == 40.50
    assert totals["Shopping"] == 40.00



def test_valid_date():
    expense = Expense(25.50, "Food", "2026-12-01", "Lunch")

    assert expense.validate_date() is True


def test_invalid_date_format():
    expense = Expense(25.50, "Food", "12/01/2026", "Lunch")

    try:
        expense.validate_date()
        assert False, "Expected a ValueError"
    except ValueError:
        pass

def test_invalid_calendar_date():
    expense = Expense(25.50, "Food", "2026-15-45", "Lunch")

    try:
        expense.validate_date()
        assert False, "Expected a ValueError"
    except ValueError:
        pass


def test_invalid_expense_amount():
    try:
        Expense(-10.00, "Food", "2026-12-01", "Lunch")
        assert False, "Expected a ValueError"
    except ValueError:
        pass


def test_zero_expense_amount():
    try:
        Expense(0, "Food", "2026-12-01", "Lunch")
        assert False, "Expected a ValueError"
    except ValueError:
        pass


def test_database_save_and_load(tmp_path):
    # Use a separate temporary database file
    db_file = tmp_path / "test_expenses.db"
    tracker = ExpenseTracker(str(db_file))

    expense = Expense(25.50, "Food", "2026-12-01", "Lunch")

    tracker.add_expense(expense)
    tracker.load_expenses()

    assert len(tracker.expenses) == 1
    assert tracker.expenses[0].amount == 25.50
    assert tracker.expenses[0].category == "Food"

    tracker.conn.close()


def test_monthly_summary():
    tracker = ExpenseTracker(":memory:")

    tracker.add_expense(
        Expense(20.00, "Food", "2026-12-01", "Lunch")
    )
    tracker.add_expense(
        Expense(30.00, "Shopping", "2026-12-15", "Clothes")
    )
    tracker.add_expense(
        Expense(15.00, "Food", "2026-11-10", "Dinner")
    )

    totals = tracker.monthly_summary()

    assert totals["2026-12"] == 50.00
    assert totals["2026-11"] == 15.00

    tracker.conn.close()


def test_add_expense_to_database():
    tracker = ExpenseTracker(":memory:")

    expense = Expense(20.00, "Food", "2026-12-01", "Pie")
    tracker.add_expense(expense)

    cursor = tracker.conn.execute(
        "SELECT amount, category FROM expenses"
    )
    result = cursor.fetchone()

    assert result == (20.00, "Food")

    tracker.conn.close()


def test_export_to_csv(tmp_path):
    tracker = ExpenseTracker(":memory:")

    tracker.add_expense(
        Expense(20.00, "Food", "2026-12-01", "Pie")
    )

    csv_file = tmp_path / "expenses.csv"
    tracker.export_to_csv(str(csv_file))

    content = csv_file.read_text(encoding="utf-8")

    assert "amount,category,date,description" in content
    assert "20.0,Food,2026-12-01,Pie" in content

    tracker.conn.close()


def test_import_from_csv(tmp_path):
    tracker = ExpenseTracker(":memory:")

    csv_file = tmp_path / "expenses.csv"

    csv_file.write_text(
        "amount,category,date,description\n"
        "20.00,Food,2026-12-01,Pie\n"
        "invalid,Shopping,2026-12-01,Clothes\n",
        encoding="utf-8"
    )

    imported, skipped = tracker.import_from_csv(str(csv_file))

    assert imported == 1
    assert skipped == 1
    assert len(tracker.expenses) == 1
    assert tracker.expenses[0].category == "Food"

    tracker.conn.close()


def test_expense_inherits_from_financial_record():
    assert issubclass(Expense, FinancialRecord)


def test_financial_record_attributes():
    expense = Expense(25.00, "Food", "2026-12-01", "Lunch")

    assert expense.date == "2026-12-01"
    assert expense.description == "Lunch"
    assert expense.validate_date() is True



def test_spending_analysis():
    tracker = ExpenseTracker(":memory:")

    tracker.add_expense(
        Expense(25.00, "Food", "2026-12-01", "Lunch")
    )
    tracker.add_expense(
        Expense(50.00, "Transportation", "2026-12-01", "Gas")    )
    
    tracker.add_expense(
        Expense(15.00, "Food", "2026-12-01", "Coffee")
    )

    analysis = tracker.spending_analysis()

    assert analysis["total_expenses"] == 3
    assert analysis["category_counts"]["Food"] == 2
    assert analysis["category_counts"]["Transportation"] == 1
    assert analysis["unique_categories"] == {"Food", "Transportation"}
    assert analysis["ranked_categories"][0] == ("Transportation", 50.00)

    tracker.conn.close()


def test_convert_currency(monkeypatch, capsys):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"rate": 0.90}

    def fake_get(url, timeout):
        assert url.endswith("/USD/EUR")
        assert timeout == 10
        return FakeResponse()

    monkeypatch.setattr("expense_tracker.requests.get", fake_get)

    from expense_tracker import convert_currency
    convert_currency(100, "eur ")

    captured = capsys.readouterr()
    assert "$100.00 USD = 90.00 EUR" in captured.out

def test_convert_currency_invalid_amount(capsys):
    from expense_tracker import convert_currency

    convert_currency(0, "EUR")

    captured = capsys.readouterr()
    assert "Amount must be greater than zero." in captured.out


def test_convert_currency_empty_code(capsys):
    from expense_tracker import convert_currency

    convert_currency(100, "   ")

    captured = capsys.readouterr()
    assert "Please enter a currency code." in captured.out