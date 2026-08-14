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
