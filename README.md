# Personal Expense Tracker

A simple desktop application built with **Python**, **Tkinter**, and **SQLite**. It helps users record daily expenses, review spending totals, and export their records to a CSV file.

## Features

- Add expenses with date, category, description, and amount.
- View all saved transactions in a table.
- See total spending, current-month spending, and transaction count.
- Delete a selected transaction.
- Export expense records to CSV.
- Store data locally using SQLite (no internet connection required).

## Tech Stack

- Python 3
- Tkinter (GUI)
- SQLite3 (database)
- CSV (data export)

## Requirements

- Python 3.9 or later
- Tkinter (usually included with standard Python installations)

No third-party Python packages are required.

## Run the application

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

   ```bash
   python app.py
   ```

   On some systems, use `python3 app.py`.

The application creates an `expenses.db` database file automatically the first time it runs.

## How to use

1. Enter a date using `YYYY-MM-DD` format.
2. Select an expense category.
3. Enter a description and a positive amount.
4. Click **Add Expense**.
5. Select a row and click **Delete Selected** to remove it.
6. Click **Export CSV** to save your records as a spreadsheet-compatible file.

## Project structure

```text
python-expense-tracker/
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Learning outcomes

This project demonstrates:

- Building a graphical user interface with Tkinter.
- Performing CRUD operations with SQLite.
- Validating user input and handling errors.
- Working with dates and currency values.
- Exporting structured data to CSV.

## Future improvements

- Add monthly category-wise charts.
- Add search and date filters.
- Add budgets and spending alerts.
- Add edit/update functionality.
- Add recurring expense support.

## Author

**Mohammad Aamir**  
Aspiring Python Developer  
[LinkedIn](https://www.linkedin.com/in/mohammad-aamir-8133551bb/)
