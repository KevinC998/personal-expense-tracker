import re
import sqlite3
import csv
import requests

from datetime import datetime
from collections import Counter



class FinancialRecord:
    """Parent class for financial records."""

    def __init__(self, date, description):
        self.date = date
        self.description = description

    def validate_date(self):
        # Check the required date format
        pattern = r"^\d{4}-\d{2}-\d{2}$"

        if not re.match(pattern, self.date):
            raise ValueError("Date must use YYYY-MM-DD format.")

        # Check whether the date actually exists
        try:
            datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Please enter a valid calendar date.")

        return True


class Expense(FinancialRecord):
    """Stores information about one expense."""

    def __init__(self, amount, category, date, description):
        # Check that the expense amount is positive
        if amount <= 0:
            raise ValueError("Expense amount must be greater than zero.")

        # Initialize the parent class
        super().__init__(date, description)

        self.amount = amount
        self.category = category

    def __str__(self):
        # Format the expense for display
        return (f"${self.amount:.2f} | {self.category} | "
                f"{self.date} | {self.description}")



class ExpenseTracker:
    """Manages a collection of expenses."""

    def __init__(self, db_name="expenses.db"):
         # Store expenses and connect to the database
        self.expenses = []
        self.db_name = db_name
        self.create_database()

    def add_expense(self, expense):
        # Add the expense to the list and database
        self.expenses.append(expense)
        self.save_expense(expense)

    def view_expenses(self):
        # Display all recorded expenses
        if not self.expenses:
            print("No expenses recorded.")
        else:
            for expense in self.expenses:
                print(expense)

    def calculate_total(self):
        # Calculate the total of all expenses
        total = 0

        for expense in self.expenses:
            total += expense.amount

        return total

    def spending_by_category(self):
        # Add together expenses in each category
        totals = {}

        for expense in self.expenses:
            category = expense.category

            if category not in totals:
                totals[category] = 0

            totals[category] += expense.amount

        return totals

    
    def spending_analysis(self):
        """Analyze expense frequency and spending by category."""

        # Count the number of expenses in each category
        category_counts = Counter(
            expense.category for expense in self.expenses
        )

        # Calculate total spending in each category
        category_totals = self.spending_by_category()

        # Identify unique categories
        unique_categories = set(category_counts.keys())

        # Rank categories by total spending
        ranked_categories = sorted(
            category_totals.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return {
            "total_expenses": len(self.expenses),
            "category_counts": category_counts,
            "unique_categories": unique_categories,
            "ranked_categories": ranked_categories
        }



    def monthly_summary(self):
        # Add together expenses from each month
        totals = {}

        for expense in self.expenses:
            month = expense.date[:7]

            if month not in totals:
                totals[month] = 0

            totals[month] += expense.amount

        return totals

    
    def export_to_csv(self, filename="expenses.csv"):
        # Export expenses to a CSV file
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow(["amount", "category", "date", "description"])

            for expense in self.expenses:
                writer.writerow([
                    expense.amount,
                    expense.category,
                    expense.date,
                    expense.description
                ])

        return len(self.expenses)

    def import_from_csv(self, filename="expenses.csv"):
        # Import expenses from a CSV file
        imported = 0
        skipped = 0

        with open(filename, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            required_columns = {
                "amount", "category", "date", "description"
            }

            if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
                raise ValueError("CSV file is missing required columns.")

            for row in reader:
                try:
                    amount = float(row["amount"])
                    category = row["category"].strip()
                    date = row["date"].strip()
                    description = row["description"].strip()

                    if not category or not description:
                        raise ValueError("Missing category or description.")

                    expense = Expense(amount, category, date, description)
                    expense.validate_date()

                    self.add_expense(expense)
                    imported += 1

                except (ValueError, TypeError, AttributeError):
                    skipped += 1

        return imported, skipped



    def create_database(self):
        # Connect to the database file
        self.conn = sqlite3.connect(self.db_name)

        # Create the expenses table if it does not exist
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL,
                category TEXT,
                date TEXT,
                description TEXT
            )
        """)
        self.conn.commit()

    def save_expense(self, expense):
        # Save an expense using SQL
        self.conn.execute(
            "INSERT INTO expenses (amount, category, date, description) VALUES (?, ?, ?, ?)",
            (expense.amount, expense.category, expense.date, expense.description)
        )
        self.conn.commit()

    def load_expenses(self):
        # Retrieve saved expenses from the database
        cursor = self.conn.execute(
            "SELECT amount, category, date, description FROM expenses"
        )

        self.expenses = []

        for row in cursor.fetchall():
            expense = Expense(row[0], row[1], row[2], row[3])
            self.expenses.append(expense)


def convert_currency(amount, target_currency):
    """Convert USD to another currency using an exchange-rate API."""

    if amount <= 0:
        print("Amount must be greater than zero.")
        return

    if not target_currency.strip():
        print("Please enter a currency code.")
        return

    target_currency = target_currency.strip().upper() 
    url = f"https://api.frankfurter.dev/v2/rate/USD/{target_currency}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        converted = amount * data["rate"]

        print(f"\n${amount:.2f} USD = {converted:.2f} {target_currency}")

    except requests.exceptions.RequestException:
        print("Unable to retrieve exchange rates. Try again later.")

    except (ValueError, KeyError):
        print("Invalid currency code or API response.")



def display_menu():
    """Display the main expense tracker menu."""

    print("\n========================================")
    print("       PERSONAL EXPENSE TRACKER")
    print("========================================")
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. View Total Spending")
    print("4. View Spending by Category")
    print("5. View Monthly Summary")
    print("6. Exit")
    print("7. Export Expenses to CSV")
    print("8. Import Expenses from CSV")
    print("9. Spending Analysis")
    print("10. Currency Converter")
    print("========================================")


def main():
    """Run the expense tracker application."""

    tracker = ExpenseTracker()
    tracker.load_expenses()

    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            print("\n--- Add Expense ---")

            try:
                amount = float(input("Enter amount: $"))
                category = input("Enter category: ").strip()
                date = input("Enter date (YYYY-MM-DD): ").strip()
                description = input("Enter description: ").strip()

                if not category or not description:
                    print("Category and description cannot be empty.")
                    continue

                expense = Expense(amount, category, date, description)
                expense.validate_date()
                tracker.add_expense(expense)

                print("\nExpense added successfully!")

            except ValueError as error:
                print(f"\nInvalid expense: {error}")

        elif choice == "2":
            print("\n--- All Expenses ---")
            tracker.view_expenses()

        elif choice == "3":
            print("\n--- Total Spending ---")
            print(f"Total spending: ${tracker.calculate_total():.2f}")

        elif choice == "4":
            print("\n--- Spending by Category ---")
            totals = tracker.spending_by_category()

            if not totals:
                print("No expenses recorded.")
            else:
                for category, amount in totals.items():
                    print(f"{category}: ${amount:.2f}")

        elif choice == "5":
            print("\n--- Monthly Summary ---")
            totals = tracker.monthly_summary()

            if not totals:
                print("No expenses recorded.")
            else:
                for month, amount in sorted(totals.items(), reverse=True):
                    month_name = datetime.strptime(
                        month, "%Y-%m"
                    ).strftime("%B %Y")
                    print(f"{month_name}: ${amount:.2f}")

        elif choice == "6":
            print("\nThank you for using Personal Expense Tracker!")
            tracker.conn.close()
            break

        elif choice == "7":
            try:
                count = tracker.export_to_csv()
                print(f"\nSuccessfully exported {count} expenses to expenses.csv.")
            except OSError as error:
                print(f"\nCould not export expenses: {error}")

        elif choice == "8":
            filename = input("Enter CSV filename: ").strip()

            try:
                imported, skipped = tracker.import_from_csv(filename)
                print(f"\nImported: {imported}")
                print(f"Skipped: {skipped}")
            except (OSError, ValueError) as error:
                print(f"\nCould not import CSV: {error}")

        
        elif choice == "9":
            print("\n--- Spending Analysis ---")

            analysis = tracker.spending_analysis()

            print(f"Total expenses: {analysis['total_expenses']}")
            print(f"Unique categories: {len(analysis['unique_categories'])}")

            print("\nCategory Frequency:")
            for category, count in analysis["category_counts"].items():
                print(f"{category}: {count} expenses")

            print("\nHighest Spending Categories:")
            for category, amount in analysis["ranked_categories"]:
                print(f"{category}: ${amount:.2f}")

        
        elif choice == "10":
            try:
                amount = float(input("Enter amount in USD: $"))
                if amount <= 0:
                    print("Amount must be greater than zero.")
                    continue

                currency = input("Convert to (e.g. EUR, GBP, CAD): ")
                convert_currency(amount, currency)

            except ValueError:
                print("Please enter a valid amount.")


        else:
            print("\nInvalid choice. Please select 1 through 10.")


if __name__ == "__main__":
    main()
