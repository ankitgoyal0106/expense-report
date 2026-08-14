from datetime import date
from decimal import Decimal
from io import StringIO

from report import (
    calculate_monthly_average,
    calculate_spend_by_category,
    calculate_total_spend,
    find_largest_transaction,
    load_transactions,
    summarize_transactions,
)


def test_summarize_transactions_returns_all_four_calculations():
    largest = {
        "date": date(2026, 2, 10),
        "description": "Electric Bill",
        "category": "Utilities",
        "amount": Decimal("150.00"),
    }
    transactions = [
        {
            "date": date(2026, 1, 5),
            "description": "Groceries",
            "category": "Groceries",
            "amount": Decimal("75.00"),
        },
        {
            "date": date(2026, 1, 20),
            "description": "Restaurant",
            "category": "Dining",
            "amount": Decimal("25.00"),
        },
        largest,
        {
            "date": date(2026, 2, 15),
            "description": "Utility Credit",
            "category": "Utilities",
            "amount": Decimal("-10.00"),
        },
    ]

    summary = summarize_transactions(transactions)

    assert summary == {
        "total_spend": Decimal("240.00"),
        "spend_by_category": {
            "Utilities": Decimal("140.00"),
            "Groceries": Decimal("75.00"),
            "Dining": Decimal("25.00"),
        },
        "largest_transaction": largest,
        "monthly_average": Decimal("120.00"),
    }
    assert summary["largest_transaction"] is largest


def test_summarize_transactions_empty_transactions():
    assert summarize_transactions([]) == {
        "total_spend": Decimal("0"),
        "spend_by_category": {},
        "largest_transaction": None,
        "monthly_average": Decimal("0"),
    }


def test_calculate_monthly_average_uses_distinct_months():
    transactions = [
        {"date": date(2026, 1, 5), "amount": Decimal("100.00")},
        {"date": date(2026, 1, 20), "amount": Decimal("50.00")},
        {"date": date(2026, 2, 10), "amount": Decimal("250.00")},
    ]

    average = calculate_monthly_average(transactions)

    assert average == Decimal("200.00")
    assert isinstance(average, Decimal)
    assert not isinstance(average, float)


def test_calculate_monthly_average_distinguishes_same_month_in_different_years():
    transactions = [
        {"date": date(2025, 1, 5), "amount": Decimal("100.00")},
        {"date": date(2026, 1, 5), "amount": Decimal("300.00")},
    ]

    assert calculate_monthly_average(transactions) == Decimal("200.00")


def test_calculate_monthly_average_empty_transactions():
    average = calculate_monthly_average([])

    assert average == Decimal("0")
    assert isinstance(average, Decimal)


def test_calculate_monthly_average_includes_refunds():
    transactions = [
        {"date": date(2026, 1, 5), "amount": Decimal("100.00")},
        {"date": date(2026, 2, 5), "amount": Decimal("-20.00")},
    ]

    assert calculate_monthly_average(transactions) == Decimal("40.00")


def test_find_largest_transaction_returns_complete_transaction():
    transactions = [
        {"description": "Coffee", "amount": Decimal("5.25")},
        {"description": "Electric Bill", "amount": Decimal("140.00")},
        {"description": "Groceries", "amount": Decimal("75.30")},
    ]

    largest = find_largest_transaction(transactions)

    assert largest == {
        "description": "Electric Bill",
        "amount": Decimal("140.00"),
    }
    assert isinstance(largest["amount"], Decimal)


def test_find_largest_transaction_empty_transactions():
    assert find_largest_transaction([]) is None


def test_find_largest_transaction_returns_first_when_amounts_tie():
    first = {"description": "Electric Bill", "amount": Decimal("140.00")}
    second = {"description": "Dental Care", "amount": Decimal("140.00")}

    largest = find_largest_transaction([first, second])

    assert largest is first


def test_find_largest_transaction_with_only_negative_amounts():
    transactions = [
        {"description": "Large Refund", "amount": Decimal("-20.00")},
        {"description": "Small Refund", "amount": Decimal("-5.00")},
    ]

    largest = find_largest_transaction(transactions)

    assert largest == {
        "description": "Small Refund",
        "amount": Decimal("-5.00"),
    }


def test_calculate_spend_by_category_groups_totals_and_sorts_highest_first():
    transactions = [
        {"category": "Dining", "amount": Decimal("20.10")},
        {"category": "Groceries", "amount": Decimal("40.00")},
        {"category": "Dining", "amount": Decimal("0.20")},
        {"category": "Transportation", "amount": Decimal("25.00")},
        {"category": "Groceries", "amount": Decimal("-5.00")},
    ]

    category_totals = calculate_spend_by_category(transactions)

    assert list(category_totals.items()) == [
        ("Groceries", Decimal("35.00")),
        ("Transportation", Decimal("25.00")),
        ("Dining", Decimal("20.30")),
    ]
    assert all(isinstance(total, Decimal) for total in category_totals.values())


def test_calculate_spend_by_category_sorts_ties_alphabetically():
    transactions = [
        {"category": "Utilities", "amount": Decimal("20.00")},
        {"category": "Dining", "amount": Decimal("20.00")},
        {"category": "Groceries", "amount": Decimal("20.00")},
    ]

    category_totals = calculate_spend_by_category(transactions)

    assert list(category_totals) == ["Dining", "Groceries", "Utilities"]


def test_calculate_spend_by_category_empty_transactions():
    assert calculate_spend_by_category([]) == {}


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
