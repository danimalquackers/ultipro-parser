# UltiPro Paystub Importer

This tool parses paystub data exported from UltiPro (as an MHTML file) into a CSV format. This is useful for importing paystub data into budgeting tools like Monarch Money.

## Features

- Extracts Pay Date, Earnings, Deductions, and Taxes.
- Exports data to a CSV file with columns: `Date`, `Category`, `Type`, `Amount`.
- Handles multiple paystubs within a single MHTML export.

## Prerequisites

- **Python 3**
- **BeautifulSoup4**

The project includes a `shell.nix` for Nix users to easily set up the environment.

## Usage

### Using Nix (Recommended)

If you have Nix installed, you can run the script in a temporary shell with all dependencies:

```bash
nix-shell -p python3 python3Packages.beautifulsoup4 --run "python3 parse.py"
```

Or if you are just entering the shell:
```bash
nix-shell
python3 parse.py
```

### Using Standard Python

1.  Install dependencies:
    ```bash
    pip install beautifulsoup4
    ```

2.  Run the script:
    ```bash
    python3 parse.py [input] [output]
    ```

### Arguments

-   `input`: Path to the input MHTML file. Default: `Paystubs.mhtml`
-   `output`: Path to the output CSV file. Default: `paystubs.csv`

**Example:**

```bash
python3 parse.py MyPaystubs.mhtml output.csv
```

## Output Format

The output CSV will look like this:

```csv
Date,Category,Type,Amount
01/16/2026,Earning,Regular Pay,2000.00
01/16/2026,Tax,Federal Income Tax,300.00
01/16/2026,Deduction,401k,100.00
...
```
