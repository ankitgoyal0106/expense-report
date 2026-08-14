## Money type

Chose: Decimal for every amount.
Why: Floating-point arithmetic can introduce rounding errors, which is unacceptable for money. Using `Decimal` keeps monetary calculations exact.

## Malformed-row behavior

Chose: If a transaction row is malformed, the program skips that row, prints a warning, and continues processing the remaining valid rows.

Why: A single bad transaction should not prevent the entire expense report from being generated. Valid data should still be usable while the user is informed that a row was ignored.

## Total spend and amount signs

Chose: Total spend is the net sum of the `amount` field from every valid transaction. Positive amounts represent spending, while negative amounts represent refunds or credits that reduce total spend.

Why: The sample CSV records expenses as positive amounts. Summing those amounts directly gives the total spent, and including negative refunds or credits produces the net amount actually spent. Malformed rows do not contribute because they are removed during parsing.
