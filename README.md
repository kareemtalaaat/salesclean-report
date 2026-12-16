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

## Expected figures for the supplied file

| Figure | Value |
| --- | --- |
| Rows read | 15 |
| Valid rows | 9 |
| Rejected rows | 6 (row numbers 5, 7, 11, 13, 14, 15) |
| Paid rows | 7 |
| Paid revenue | 11921.50 EGP |
| Average paid order value | 1703.07 EGP |
| Largest paid order | T1010, 3700.00 EGP |
| Top customer by paid revenue | Salma Nabil, 3700.00 EGP |
| Distinct customers among valid rows | 7 |

Paid revenue by city: Alexandria 5651.50, Cairo 3820.00, Giza 2450.00.
Paid revenue by month: 2025-01 4241.50, 2025-02 6250.00, 2025-03 1430.00.
Paid revenue by product: Headphones 5550.00, Keyboard 1950.00, Phone Case 1430.00, Power Bank 1951.50,
USB-C Cable 600.00, Wireless Mouse 440.00.

The six rejected rows are: row 5 (`quantity is not a whole number: two`), row 7 (`missing customer`), row 11
(`price must be positive, got -357.5`), row 13 (`unknown status: shipped`), row 14
(`duplicate transaction_id: T1006`) and row 15 (`quantity must be positive, got 0`).

Note on row numbers: the brief's sample file (T001 to T014) rejects rows 5, 6, 7, 10, 14 and 15, while the
course data pack's file (T1001 to T1015) used here rejects rows 5, 7, 11, 13, 14 and 15. The counts, the
revenue and every other figure are the same, and the data pack's README asks for this file to be used.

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
