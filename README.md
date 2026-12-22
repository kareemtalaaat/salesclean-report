# SalesClean Report Generator

A pure-Python command-line tool that reads a messy sales CSV, cleans and validates every row, rejects bad rows
with a clear reason instead of crashing, and writes a verified revenue report with three output files.

Built as the SalesClean guided project for the AMIT AI-Powered Data Science & Machine Learning programme, and
published here as a portfolio piece.

## What it does

- Reads `data/sales_transactions.csv` with `csv.DictReader` (UTF-8) and reports how many data rows it read.
- Cleans each row: strips text, title-cases customer and city, lower-cases status, and turns `EGP 220` into
  `220` before conversion. The raw CSV is never modified.
- Converts `quantity` to int and `unit_price` to float, and raises a `ValueError` naming the field and the raw
  value when a value cannot be converted.
- Applies five business rules: customer must not be empty, quantity must be greater than zero, unit price must
  be greater than zero, status must be one of paid, pending, refunded or cancelled, and a transaction id may not
  appear twice.
- Rejects a failing row with its row number and reason and keeps going; a rejected row never stops the run.
- Writes three files into `output/`: `report.txt`, `rejected_rows.csv` and `clean_transactions.json`.

## Project layout

```
sales_report/
  main.py          loads, cleans, validates, writes the three output files
  cleaning.py      clean_price_text and clean_row
  validation.py    validate_row with the two conversions and the five rules
  reporting.py     pure summary functions (no printing, no file reading)
  checks.py        17 self-checks against values worked out by hand
  data/            sales_transactions.csv (messy input, 15 data rows)
  output/          created automatically by the program
```

## How to run

```bash
python main.py       # writes the three files into output/
python checks.py     # prints 17 labelled True lines, all True
```

The data path is built with `pathlib` from the location of `main.py`, so both commands give the same result from
inside `sales_report/` or from its parent folder (`python sales_report/main.py`). If the CSV is missing the
program prints one clear message and exits without a traceback.

## The supplied sample file, and the answer key

`data/sales_transactions.csv` is the brief's own sample, unchanged: 15 data rows, T001 to T014 plus
a duplicate T003, 2024 dates, a `customer` column, and the odd spaces and capital letters the brief
says to keep.

| Figure | Value |
| --- | --- |
| Rows read | 15 |
| Valid rows | 9 |
| Rejected rows | 6 (row numbers 5, 6, 7, 10, 14, 15) |
| Paid rows | 6 |
| Paid revenue | 11921.50 EGP |
| Average paid order value | 1986.92 EGP |
| Largest paid order | T009, 6401.00 EGP |
| Top customer by paid revenue | Ahmed, 6401.00 EGP |
| Distinct customers among valid rows | 7 |

Paid revenue by city: Alexandria 3200.50, Cairo 1200.00, Giza 7521.00.
Paid revenue by month: 2024-03 10721.50, 2024-04 1200.00.
Paid revenue by product: Headset 300.00, Keyboard 1800.00, Monitor 9601.50, Mouse 220.00.

The six rejected rows, with the reason the program gives: row 5 T005 `quantity must be positive,
got 0`; row 6 T006 `quantity is not a whole number: two`; row 7 T007 `missing customer`; row 10
T010 `price must be positive, got -450.0`; row 14 T014 `unknown status: shipped`; row 15 T003
`duplicate transaction_id: T003`.

Refunded, pending and cancelled rows are valid but earn no revenue, so T004 (1350.00), T008
(1200.00) and T012 (1100.00) are counted as valid rows and excluded from paid revenue.

## Hand calculation of paid revenue

The six paid rows and their line totals:

| Row | Line total |
| --- | --- |
| T001 Keyboard 2 x 450.00 | 900.00 |
| T002 Mouse 1 x 220.00 (price written "EGP 220") | 220.00 |
| T003 Monitor 1 x 3200.50 | 3200.50 |
| T009 Monitor 2 x 3200.50 | 6401.00 |
| T011 Headset 1 x 300.00 | 300.00 |
| T013 Keyboard 2 x 450.00 | 900.00 |

900.00 + 220.00 + 3200.50 + 6401.00 + 300.00 + 900.00 = **11921.50**, and 11921.50 / 6 = 1986.9166,
which rounds to **1986.92**. The largest single order is T009 at 6401.00, which is also the whole of
Ahmed's paid revenue, making him the top customer.

`checks.py` asserts every figure above, so running it prints `True` on all seventeen lines.

## Notes

I used an AI assistant to draft the code and this README, and I checked its output rather than trusting it. Two
checks I ran myself: every expected figure in `checks.py` was worked out by hand from the CSV before the program
was run (15 rows, 9 valid, 6 rejected, 11921.50 EGP paid revenue, 1703.07 average order value), and the program
was run from inside the folder, from its parent folder and from an unrelated folder to confirm the `pathlib`
paths give the same result, plus once with the CSV renamed away to confirm it prints one clear message instead
of a traceback.

## Tests

`python checks.py` prints 17 labelled comparisons against values worked out by hand from the CSV before the
program was written, covering the counts, the rejected row numbers, revenue, average order value, largest order,
top customer, distinct customers, status counts, the three revenue breakdowns, the cleaning example and the
duplicate rule. All 17 print `True`.
