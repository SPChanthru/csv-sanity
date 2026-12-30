# csv-sanity

Small zero-dependency Python CLI I'm putting together to catch messy CSV issues (null spikes, duplicate keys, mixed dates, weird whitespace) before loading files into SQL Server or Power BI.

Early v0.1, just does row count and null counts per column right now.

## Usage

```bash
python3 csv_sanity.py path/to/file.csv
```
