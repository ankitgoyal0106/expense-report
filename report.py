import csv
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TextIO


def summarize_transactions(
    transactions: list[dict[str, date | str | Decimal]],
) -> dict[
    str,
    Decimal
    | dict[str, Decimal]
    | dict[str, date | str | Decimal]
    | None,
]:
    """Return all report calculations for the supplied transactions."""
    return {
        "total_spend": calculate_total_spend(transactions),
        "spend_by_category": calculate_spend_by_category(transactions),
        "largest_transaction": find_largest_transaction(transactions),
        "monthly_average": calculate_monthly_average(transactions),
    }


def calculate_monthly_average(
    transactions: list[dict[str, date | str | Decimal]],
) -> Decimal:
    """Return total spend per distinct calendar month using Decimal arithmetic."""
    if not transactions:
        return Decimal("0")

    months = {
        (transaction["date"].year, transaction["date"].month)
        for transaction in transactions
    }
    return calculate_total_spend(transactions) / Decimal(len(months))


def find_largest_transaction(
    transactions: list[dict[str, date | str | Decimal]],
) -> dict[str, date | str | Decimal] | None:
    """Return the first transaction with the highest amount, or None if empty."""
    if not transactions:
        return None

    return max(transactions, key=lambda transaction: transaction["amount"])


def calculate_spend_by_category(
    transactions: list[dict[str, date | str | Decimal]],
) -> dict[str, Decimal]:
    """Return category totals sorted by amount descending, then category name."""
    category_totals: dict[str, Decimal] = {}

    for transaction in transactions:
        category = transaction["category"]
        amount = transaction["amount"]
        category_totals[category] = category_totals.get(category, Decimal("0")) + amount

    return dict(
        sorted(
            category_totals.items(),
            key=lambda category_total: (-category_total[1], category_total[0]),
        )
    )


def calculate_total_spend(
    transactions: list[dict[str, date | str | Decimal]],
) -> Decimal:
    """Return the sum of all transaction amounts using Decimal arithmetic."""
    return sum(
        (transaction["amount"] for transaction in transactions),
        start=Decimal("0"),
    )


'''
we are returning a list of dictionaries, where dictionary keys are strings
and dictionary values are of type date, str, or Decimal.
'''
def load_transactions(
    path: str | Path, warning_stream: TextIO = sys.stderr
) -> list[dict[str, date | str | Decimal]]:
    """Read a CSV file and return its valid, typed transaction rows."""
    transactions: list[dict[str, date | str | Decimal]] = []

    try:
        csv_file = Path(path).open(newline="", encoding="utf-8-sig")
    except FileNotFoundError:
        print(f"Warning: file not found: {path}", file=warning_stream)
        return transactions

    with csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            return transactions

        required_fields = {"date", "description", "category", "amount"}
        if not required_fields.issubset(reader.fieldnames):
            print("Warning: CSV is missing one or more required columns", file=warning_stream)
            return transactions

        for line_number, row in enumerate(reader, start=2):
            try:
                transaction_date = date.fromisoformat(row["date"].strip())
                description = row["description"].strip()
                category = row["category"].strip()
                amount = Decimal(row["amount"].strip())
                if not description or not category or not amount.is_finite():
                    raise ValueError
            except (AttributeError, InvalidOperation, TypeError, ValueError):
                print(f"Warning: skipping malformed row {line_number}", file=warning_stream)
                continue

            transactions.append(
                {
                    "date": transaction_date,
                    "description": description,
                    "category": category,
                    "amount": amount,
                }
            )

    return transactions
