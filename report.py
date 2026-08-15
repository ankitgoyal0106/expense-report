import csv
import sys
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TextIO


@dataclass(frozen=True)
class TransactionLoadResult:
    """Valid transactions and row counts produced while loading a CSV file."""

    transactions: list[dict[str, date | str | Decimal]]
    rows_read: int
    rows_skipped: int

    @property
    def valid_count(self) -> int:
        return len(self.transactions)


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


def load_transactions(
    path: str | Path, warning_stream: TextIO = sys.stderr
) -> TransactionLoadResult:
    """Read and validate a CSV file, returning transactions and row counts."""
    transactions: list[dict[str, date | str | Decimal]] = []
    rows_read = 0
    rows_skipped = 0

    try:
        csv_file = Path(path).open(newline="", encoding="utf-8-sig")
    except FileNotFoundError:
        print(f"Warning: file not found: {path}", file=warning_stream)
        return TransactionLoadResult(transactions, rows_read, rows_skipped)

    with csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            return TransactionLoadResult(transactions, rows_read, rows_skipped)

        required_fields = {"date", "description", "category", "amount"}
        if not required_fields.issubset(reader.fieldnames):
            print("Warning: CSV is missing one or more required columns", file=warning_stream)
            rows_read = sum(1 for _ in reader)
            rows_skipped = rows_read
            return TransactionLoadResult(transactions, rows_read, rows_skipped)

        for line_number, row in enumerate(reader, start=2):
            rows_read += 1
            try:
                transaction_date = date.fromisoformat(row["date"].strip())
                description = row["description"].strip()
                category = row["category"].strip()
                amount = Decimal(row["amount"].strip())
                if not description or not category or not amount.is_finite():
                    raise ValueError
            except (AttributeError, InvalidOperation, TypeError, ValueError):
                print(f"Warning: skipping malformed row {line_number}", file=warning_stream)
                rows_skipped += 1
                continue

            transactions.append(
                {
                    "date": transaction_date,
                    "description": description,
                    "category": category,
                    "amount": amount,
                }
            )

    return TransactionLoadResult(transactions, rows_read, rows_skipped)


def main(
    argv: list[str],
    output_stream: TextIO = sys.stdout,
    warning_stream: TextIO = sys.stderr,
) -> int:
    """Load a CSV path from argv and print its counts and expense summary."""
    if len(argv) != 1:
        print("Usage: python report.py <csv-file>", file=warning_stream)
        return 2

    result = load_transactions(argv[0], warning_stream)
    print(f"Rows read: {result.rows_read}", file=output_stream)
    print(f"Valid transactions: {result.valid_count}", file=output_stream)
    print(f"Skipped rows: {result.rows_skipped}", file=output_stream)

    summary = summarize_transactions(result.transactions)
    print(file=output_stream)
    print(f"Total spend: ${summary['total_spend']:.2f}", file=output_stream)
    print("Spend by category:", file=output_stream)
    for category, amount in summary["spend_by_category"].items():
        print(f"  {category}: ${amount:.2f}", file=output_stream)

    largest = summary["largest_transaction"]
    if largest is None:
        print("Largest transaction: None", file=output_stream)
    else:
        print(
            "Largest transaction: "
            f"{largest['date']} | {largest['description']} | "
            f"{largest['category']} | ${largest['amount']:.2f}",
            file=output_stream,
        )

    print(f"Monthly average: ${summary['monthly_average']:.2f}", file=output_stream)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
