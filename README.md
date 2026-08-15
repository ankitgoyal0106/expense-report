# Expense Report Tool

A Python command-line tool that reads transaction data from a CSV file.

## Requirements

- Python 3.12
- `pytest` for running the tests

The CSV must contain these columns:

```csv
date,description,category,amount
```

## Run the program

From the project directory, run:

```bash
python report.py sample.csv
```

The program prints row counts and the expense summary. Warnings for malformed
rows are printed separately.

With the included `sample.csv`, the output includes:

```text
Rows read: 50
Valid transactions: 44
Skipped rows: 6

Total spend: $1796.47
Spend by category:
  Groceries: $495.75
  Utilities: $357.90
  Transportation: $255.51
  Health: $238.05
  Dining: $224.23
  Entertainment: $105.43
  Office: $59.36
  Home: $33.75
  Coffee: $16.50
  Subscriptions: $9.99
Largest transaction: 2026-04-03 | Maple Dental Care | Health | $120.00
Monthly average: $359.29
```

To process a different CSV file, replace `sample.csv` with its path:

```bash
python report.py path/to/transactions.csv
```

## Run the tests

Install `pytest` if it is not already available:

```bash
python -m pip install pytest
```

Run all tests:

```bash
python -m pytest
```

Run with detailed test names:

```bash
python -m pytest -v
```
