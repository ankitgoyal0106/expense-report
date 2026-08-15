from datetime import date
from decimal import Decimal
from io import StringIO
from pathlib import Path

from report import (
    calculate_monthly_average,
    calculate_spend_by_category,
    calculate_total_spend,
    find_largest_transaction,
    load_transactions,
    main,
    summarize_transactions,
)


def test_main_prints_sample_csv_row_counts():
    sample_path = Path(__file__).parent.parent / "sample.csv"
    output = StringIO()
    warnings = StringIO()

    exit_code = main([str(sample_path)], output, warnings)

    assert exit_code == 0
    assert output.getvalue() == (
        "Rows read: 50\n"
        "Valid transactions: 44\n"
        "Skipped rows: 6\n"
        "\n"
        "Total spend: $1796.47\n"
        "Spend by category:\n"
        "  Groceries: $495.75\n"
        "  Utilities: $357.90\n"
        "  Transportation: $255.51\n"
        "  Health: $238.05\n"
        "  Dining: $224.23\n"
        "  Entertainment: $105.43\n"
        "  Office: $59.36\n"
        "  Home: $33.75\n"
        "  Coffee: $16.50\n"
        "  Subscriptions: $9.99\n"
        "Largest transaction: 2026-04-03 | Maple Dental Care | Health | $120.00\n"
        "Monthly average: $359.29\n"
    )
    assert len(warnings.getvalue().splitlines()) == 6


def test_main_prints_zero_counts_for_empty_file(tmp_path):
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("", encoding="utf-8")
    output = StringIO()
    warnings = StringIO()

    exit_code = main([str(csv_path)], output, warnings)

    assert exit_code == 0
    assert output.getvalue() == (
        "Rows read: 0\n"
        "Valid transactions: 0\n"
        "Skipped rows: 0\n"
        "\n"
        "Total spend: $0.00\n"
        "Spend by category:\n"
        "Largest transaction: None\n"
        "Monthly average: $0.00\n"
    )
    assert warnings.getvalue() == ""


def test_main_prints_zero_counts_and_warning_for_missing_file(tmp_path):
    csv_path = tmp_path / "missing.csv"
    output = StringIO()
    warnings = StringIO()

    exit_code = main([str(csv_path)], output, warnings)

    assert exit_code == 0
    assert output.getvalue() == (
        "Rows read: 0\n"
        "Valid transactions: 0\n"
        "Skipped rows: 0\n"
        "\n"
        "Total spend: $0.00\n"
        "Spend by category:\n"
        "Largest transaction: None\n"
        "Monthly average: $0.00\n"
    )
    assert warnings.getvalue() == f"Warning: file not found: {csv_path}\n"


def test_main_without_file_path_prints_usage_and_does_not_print_counts():
    output = StringIO()
    warnings = StringIO()

    exit_code = main([], output, warnings)

    assert exit_code == 2
    assert output.getvalue() == ""
    assert warnings.getvalue() == "Usage: python report.py <csv-file>\n"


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


def test_summarize_five_selected_rows_from_sample_csv():
    sample_path = Path(__file__).parent.parent / "sample.csv"
    selected_descriptions = {
        "Fresh Fields Market",
        "Metro Transit Pass",
        "Riverside Grill",
        "Oak Street Bakery",
        "HomeNet Internet",
    }
    result = load_transactions(sample_path, StringIO())
    transactions = [
        transaction
        for transaction in result.transactions
        if transaction["description"] in selected_descriptions
        and transaction["date"]
        in {
            date(2026, 1, 3),
            date(2026, 1, 4),
            date(2026, 1, 11),
            date(2026, 2, 1),
            date(2026, 2, 12),
        }
    ]

    assert len(transactions) == 5

    summary = summarize_transactions(transactions)

    assert summary == {
        "total_spend": Decimal("217.45"),
        "spend_by_category": {
            "Utilities": Decimal("69.95"),
            "Groceries": Decimal("64.28"),
            "Dining": Decimal("51.22"),
            "Transportation": Decimal("32.00"),
        },
        "largest_transaction": {
            "date": date(2026, 2, 12),
            "description": "HomeNet Internet",
            "category": "Utilities",
            "amount": Decimal("69.95"),
        },
        "monthly_average": Decimal("108.725"),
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


def test_calculate_monthly_average_never_uses_float_math():
    transactions = [
        {"date": date(2026, 1, 5), "amount": Decimal("0.10")},
        {"date": date(2026, 1, 6), "amount": Decimal("0.20")},
    ]

    average = calculate_monthly_average(transactions)

    assert average == Decimal("0.30")
    assert isinstance(average, Decimal)
    assert not isinstance(average, float)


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


def test_find_largest_transaction_preserves_decimal_amount():
    transactions = [
        {"description": "Small purchase", "amount": Decimal("0.10")},
        {"description": "Larger purchase", "amount": Decimal("0.20")},
    ]

    largest = find_largest_transaction(transactions)
    amount = largest["amount"]

    assert amount == Decimal("0.20")
    assert isinstance(amount, Decimal)
    assert not isinstance(amount, float)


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


def test_calculate_spend_by_category_never_uses_float_math():
    transactions = [
        {"category": "Coffee", "amount": Decimal("0.10")},
        {"category": "Coffee", "amount": Decimal("0.20")},
    ]

    category_totals = calculate_spend_by_category(transactions)
    coffee_total = category_totals["Coffee"]

    assert coffee_total == Decimal("0.30")
    assert isinstance(coffee_total, Decimal)
    assert not isinstance(coffee_total, float)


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

    result = load_transactions(csv_path, warnings)

    assert result.transactions == [
        {
            "date": date(2026, 1, 15),
            "description": "Neighborhood Market",
            "category": "Groceries",
            "amount": Decimal("42.37"),
        }
    ]
    assert result.rows_read == 1
    assert result.valid_count == 1
    assert result.rows_skipped == 0
    assert warnings.getvalue() == ""


def test_load_transactions_parses_money_as_decimal_not_float(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text(
        "date,description,category,amount\n"
        "2026-01-15,Neighborhood Market,Groceries,42.37\n",
        encoding="utf-8",
    )

    result = load_transactions(csv_path, StringIO())
    amount = result.transactions[0]["amount"]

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

    result = load_transactions(csv_path, warnings)

    assert [transaction["description"] for transaction in result.transactions] == [
        "City Transit"
    ]
    assert result.rows_read == 2
    assert result.valid_count == 1
    assert result.rows_skipped == 1
    assert warnings.getvalue() == "Warning: skipping malformed row 2\n"


def test_load_transactions_empty_file(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text("", encoding="utf-8")
    warnings = StringIO()

    result = load_transactions(csv_path, warnings)

    assert result.transactions == []
    assert result.rows_read == 0
    assert result.valid_count == 0
    assert result.rows_skipped == 0
    assert warnings.getvalue() == ""


def test_load_transactions_missing_file(tmp_path):
    csv_path = tmp_path / "missing.csv"
    warnings = StringIO()

    result = load_transactions(csv_path, warnings)

    assert result.transactions == []
    assert result.rows_read == 0
    assert result.valid_count == 0
    assert result.rows_skipped == 0
    assert warnings.getvalue() == f"Warning: file not found: {csv_path}\n"


def test_load_transactions_missing_columns_counts_all_data_rows_as_skipped(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text(
        "date,description,amount\n"
        "2026-01-15,Neighborhood Market,42.37\n"
        "2026-01-16,City Transit,2.90\n",
        encoding="utf-8",
    )
    warnings = StringIO()

    result = load_transactions(csv_path, warnings)

    assert result.transactions == []
    assert result.rows_read == 2
    assert result.valid_count == 0
    assert result.rows_skipped == 2
    assert warnings.getvalue() == "Warning: CSV is missing one or more required columns\n"


def test_load_transactions_sample_csv_counts_valid_and_skipped_rows():
    sample_path = Path(__file__).parent.parent / "sample.csv"
    warnings = StringIO()

    result = load_transactions(sample_path, warnings)

    assert result.rows_read == 50
    assert result.valid_count == 44
    assert result.rows_skipped == 6
    assert result.rows_read == result.valid_count + result.rows_skipped
    assert warnings.getvalue().splitlines() == [
        "Warning: skipping malformed row 10",
        "Warning: skipping malformed row 19",
        "Warning: skipping malformed row 27",
        "Warning: skipping malformed row 38",
        "Warning: skipping malformed row 44",
        "Warning: skipping malformed row 46",
    ]
    assert all(
        isinstance(transaction["amount"], Decimal)
        for transaction in result.transactions
    )


def test_load_result_transactions_can_be_passed_to_calculations(tmp_path):
    csv_path = tmp_path / "transactions.csv"
    csv_path.write_text(
        "date,description,category,amount\n"
        "2026-01-15,Neighborhood Market,Groceries,42.37\n",
        encoding="utf-8",
    )

    result = load_transactions(csv_path, StringIO())
    summary = summarize_transactions(result.transactions)

    assert summary["total_spend"] == Decimal("42.37")
