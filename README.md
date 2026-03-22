# Expense Tracker

A simple, command-line expense tracker application built with Python to help you manage and track your daily expenses.

## Features

- ✅ Add expenses with amount, category, description, and date
- 📋 List all expenses with filtering options
- 💰 Calculate totals by category or date range
- 📊 View summary statistics
- 🗂️ Organize expenses by categories
- 🗑️ Delete expenses
- 💾 Automatic data persistence (JSON format)

## Requirements

- Python 3.7 or higher

### CLI Version
- No external dependencies (uses only Python standard library)

### Web UI Version
- streamlit
- pandas
- plotly

Install dependencies:
```bash
pip install -r requirements.txt
```

## Installation

1. Clone or download this repository
2. No additional installation needed - just run the script!

## Usage

### Web UI (Recommended - Beautiful Interface)

Run the web interface:

```bash
streamlit run expense_tracker_ui.py
```

This will open a modern web interface in your browser with:
- 📊 Interactive charts and visualizations
- 📋 Clean table views
- 📈 Analytics and trends
- 🎨 Beautiful, modern design

### CLI Version

Run the command-line interface:

```bash
python expense_tracker.py
```

### Commands

- **add** `<amount> <category> <description> [date]`
  - Add a new expense
  - Example: `add 25.50 Food "Lunch at restaurant" 2024-01-15`
  - Date is optional (defaults to today)

- **list** `[category] [start_date] [end_date]`
  - List all expenses, optionally filtered
  - Example: `list Food 2024-01-01 2024-01-31`
  - Use `-` to skip a filter: `list Food - 2024-01-31`

- **total** `[category] [start_date] [end_date]`
  - Show total expenses, optionally filtered
  - Example: `total Food 2024-01-01 2024-01-31`

- **summary**
  - Display summary statistics including:
    - Total expenses
    - Number of expenses
    - Average expense
    - Breakdown by category

- **categories**
  - List all unique expense categories

- **delete** `<expense_id>`
  - Delete an expense by its ID
  - Example: `delete 5`

- **help**
  - Show available commands

- **quit** or **exit**
  - Exit the application

## Examples

### Adding Expenses

```
> add 15.99 Food "Coffee and pastry"
✓ Expense added successfully!
  [1] $15.99 - Food
      Coffee and pastry
      Date: 2024-01-15

> add 45.00 Transportation "Uber ride" 2024-01-14
✓ Expense added successfully!
  [2] $45.00 - Transportation
      Uber ride
      Date: 2024-01-14
```

### Viewing Expenses

```
> list
============================================================
Found 2 expense(s):
============================================================

  [2] $45.00 - Transportation
      Uber ride
      Date: 2024-01-14

  [1] $15.99 - Food
      Coffee and pastry
      Date: 2024-01-15
```

### Getting Summary

```
> summary
============================================================
EXPENSE SUMMARY
============================================================
Total Expenses: $60.99
Number of Expenses: 2
Average Expense: $30.50

By Category:
  Food: $15.99 (26.2%)
  Transportation: $45.00 (73.8%)
============================================================
```

## Data Storage

Expenses are automatically saved to `expenses.json` in the same directory as the script. The file is created automatically when you add your first expense.

## File Structure

```
passion_project/
├── expense_tracker.py      # CLI application
├── expense_tracker_ui.py    # Web UI application (Streamlit)
├── expenses.json            # Data file (created automatically)
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Future Enhancements

Potential features to add:
- Export to CSV
- Budget tracking
- Monthly/yearly reports
- Graphical charts
- Web interface
- Recurring expenses

## License

This is a personal project. Feel free to use and modify as needed.
