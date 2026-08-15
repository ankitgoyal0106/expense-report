## Money type

Chose: Decimal for every amount.
Why: Floating-point arithmetic can introduce rounding errors, which is unacceptable for money. Using `Decimal` keeps monetary calculations exact.

## Malformed-row behavior

Chose: If a transaction row is malformed, the program skips that row, prints a warning, and continues processing the remaining valid rows.

Why: A single bad transaction should not prevent the entire expense report from being generated. Valid data should still be usable while the user is informed that a row was ignored.

## Total spend and amount signs

Chose: Total spend is the net sum of the `amount` field from every valid transaction. Positive amounts represent spending, while negative amounts represent refunds or credits that reduce total spend.

Why: The sample CSV records expenses as positive amounts. Summing those amounts directly gives the total spent, and including negative refunds or credits produces the net amount actually spent. Malformed rows do not contribute because they are removed during parsing.

## Largest transaction ties

Chose: The largest single transaction is the valid transaction with the highest numeric amount. If multiple transactions have the same highest amount, the report returns the first one encountered in the CSV. If there are no valid transactions, it returns `None`.

Why: The requirement does not define how to resolve ties. Keeping the first transaction provides a simple, deterministic result and preserves the CSV's original order without inventing a secondary sorting rule.

## Monthly average

Chose: Monthly average is total spend divided by the number of distinct calendar year-month combinations represented by valid transactions. For example, if valid transactions total `Decimal("600.00")` across January, February, and March 2026, the monthly average is `Decimal("600.00") / Decimal("3")`, or `Decimal("200.00")`. Empty input returns `Decimal("0")`.

Why: This answers how much was spent per month represented in the report. A month with no valid transactions is not counted because the CSV cannot tell us whether spending was zero or its transactions are missing. Including the year ensures that, for example, January 2025 and January 2026 count as two distinct months. Both the total and divisor use `Decimal`, so money never touches floating point.

## CSV row counts

Chose: The command-line output will show three counts: rows read, valid transactions, and skipped rows. `Rows read` counts every data row after the header, `Valid transactions` counts rows successfully parsed, and `Skipped rows` counts malformed rows rejected with a warning. The header is not a data row. Empty and missing files report zero for all three counts, while a missing file also produces a warning.

The counts must always satisfy:

```text
rows read = valid transactions + skipped rows
```

The file-loading function will return the valid transaction list together with `rows_read` and `rows_skipped`. The valid count will be derived from the length of the transaction list rather than stored separately. Calculation functions will continue receiving only the valid transaction list.

Why: Showing all three values tells the user how much input was processed and whether any data was discarded. Returning the counts from the same function that reads and validates the file avoids reading the CSV twice, while keeping parsing statistics separate from report calculations.

## Report display

Chose: The command-line report displays money with a dollar sign and exactly two decimal places. Spend by category retains its highest-first calculation order. The largest transaction displays its date, description, category, and amount; empty input displays `None`. Values requiring display rounding use `Decimal` formatting, which follows Python's default round-half-even Decimal context. Calculated values remain unrounded internally.

Why: A consistent two-decimal display is familiar and readable for currency. Rounding only during formatting preserves the exact `Decimal` calculation results for later use.
