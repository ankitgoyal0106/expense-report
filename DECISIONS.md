## Money type

Chose: Decimal for every amount.
Why: Floating-point arithmetic can introduce rounding errors, which is unacceptable for money. Using `Decimal` keeps monetary calculations exact.

## Malformed-row behavior

Chose: If a transaction row is malformed, the program skips that row, prints a warning, and continues processing the remaining valid rows.

Why: A single bad transaction should not prevent the entire expense report from being generated. Valid data should still be usable while the user is informed that a row was ignored.