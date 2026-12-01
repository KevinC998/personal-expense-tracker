Personal Expense Tracker

Project Description

The Personal Expense Tracker is a Python application that allows users to record, organize, and analyze their expenses. Users can track spending, view summaries, import and export expense records, and convert currencies using an exchange-rate API.

Features

- Add and view expenses.
- Calculate total spending.
- View spending by category.
- Generate monthly summaries.
- Save expense records using SQLite.
- Import and export expenses using CSV files.
- Analyze spending patterns and rank categories.
- Convert USD into other currencies using an API.
- Validate user input and handle errors.

Technologies and Concepts

- Python
- Object-Oriented Programming (OOP)
- Classes and inheritance
- SQLite database
- CSV file handling
- Collections (lists, dictionaries, sets, and Counter)
- Exception handling
- Regular expressions
- API requests and JSON
- Automated testing with pytest

## Installation

1. Make sure Python is installed.
2. Install the required packages:


python -m pip install requests pytest


## Running the Application

Run the following command in the project directory:

python expense_tracker.py


Follow the menu instructions to manage and analyze expenses.

Running Tests

Run the automated test suite using:


python -m pytest


Project Files

- `expense_tracker.py` – Main application.
- `test_expense_tracker.py` – Automated tests.
- `sample_import.csv` – Sample CSV file for testing imports.
- `README.md` – Project documentation.
- `.gitignore` – Excludes temporary and local files from GitHub.

The SQLite database (`expenses.db`) is created automatically when the application runs.
