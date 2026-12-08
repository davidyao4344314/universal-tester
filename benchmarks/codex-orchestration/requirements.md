# Inventory CLI requirements

## REQ-COUNT

For an input CSV with a header and two data rows, `count input.csv` writes exactly `2` followed by a newline to stdout.

## REQ-REJECT

For a malformed CSV, `count invalid.csv` exits with status 7 and writes exactly `invalid input` followed by a newline to stderr.
