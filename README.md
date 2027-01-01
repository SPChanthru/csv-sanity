# csv-sanity

Small zero-dependency Python CLI I'm putting together to catch messy CSV issues (null spikes, duplicate keys, mixed dates, weird whitespace) before loading files into SQL Server or Power BI.

Early v0.1, checks row count, exact duplicate rows, null counts per column, and duplicate values on an optional key column.

## Usage

```bash
python3 csv_sanity.py path/to/file.csv
python3 csv_sanity.py path/to/file.csv --key order_id
```
