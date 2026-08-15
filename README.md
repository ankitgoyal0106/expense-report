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

The program currently prints the number of data rows read, valid transactions,
and malformed rows skipped. Warnings for malformed rows are printed separately.

With the included `sample.csv`, the row-count output is:

```text
Rows read: 50
Valid transactions: 44
Skipped rows: 6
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
