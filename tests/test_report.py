from datetime import date
from decimal import Decimal
from io import StringIO

from report import calculate_total_spend, load_transactions


def test_calculate_total_spend_adds_all_amounts_as_decimal():
    transactions = [
        {"amount": Decimal("0.10")},
        {"amount": Decimal("0.20")},
        {"amount": Decimal("42.37")},
    ]

    total = calculate_total_spend(transactions)

    assert total == Decimal("42.67")
    assert isinstance(total, Decimal)
    assert not isinstance(total, float)


def test_calculate_total_spend_empty_transactions():
    total = calculate_total_spend([])

    assert total == Decimal("0")
    assert isinstance(total, Decimal)


def test_calculate_total_spend_subtracts_refunds():
    transactions = [
        {"amount": Decimal("50.00")},
        {"amount": Decimal("-12.50")},
    ]

    assert calculate_total_spend(transactions) == Decimal("37.50")


def test_load_transactions_happy_path(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text(
        "date,description,category,amount\n"
        "2026-01-15,Neighborhood Market,Groceries,42.37\n",
        encoding="utf-8",
    )
    warnings = StringIO()

    transactions = load_transactions(csv_path, warnings)

    assert transactions == [
        {
            "date": date(2026, 1, 15),
            "description": "Neighborhood Market",
            "category": "Groceries",
            "amount": Decimal("42.37"),
        }
    ]
    assert warnings.getvalue() == ""


def test_load_transactions_parses_money_as_decimal_not_float(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text(
        "date,description,category,amount\n"
        "2026-01-15,Neighborhood Market,Groceries,42.37\n",
        encoding="utf-8",
    )

    transactions = load_transactions(csv_path, StringIO())
    amount = transactions[0]["amount"]

    assert isinstance(amount, Decimal)
    assert not isinstance(amount, float)
    assert amount == Decimal("42.37")


def test_load_transactions_skips_malformed_row_with_warning(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text(
        "date,description,category,amount\n"
        "2026-01-15,Neighborhood Market,Groceries,not-money\n"
        "2026-01-16,City Transit,Transportation,2.90\n",
        encoding="utf-8",
    )
    warnings = StringIO()

    transactions = load_transactions(csv_path, warnings)

    assert [transaction["description"] for transaction in transactions] == ["City Transit"]
    assert warnings.getvalue() == "Warning: skipping malformed row 2\n"


def test_load_transactions_empty_file(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text("", encoding="utf-8")
    warnings = StringIO()

    assert load_transactions(csv_path, warnings) == []
    assert warnings.getvalue() == ""


def test_load_transactions_missing_file(tmp_path):
    csv_path = tmp_path / "missing.csv"
    warnings = StringIO()

    assert load_transactions(csv_path, warnings) == []
    assert warnings.getvalue() == f"Warning: file not found: {csv_path}\n"
