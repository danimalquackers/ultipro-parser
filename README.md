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

If you are using direnv, run `direnv allow` to use the [`.envrc`](./.envrc) included in this repository.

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

### Cleanup

This data may need some cleanup. For myself, I use awk to extract each category for cleanup, then remove erroneous entries such as offsets for RSUs and insurance premiums that aren't represented in any budgeting accounts. I also import taxes as both a positive and negative amount so they are represented in and cancel out within my cash flow. A good starting point is the commands below:

```
awk -F "," 'BEGIN {OFS = FS} FNR > 1 { if ($2 == "Deduction") { if ($3 !~ /^(Class C Offset|Ben in Kind Grs|Transit PreTax|LongTerm Dis|Accident Ins.)$/) { print $1, $2, $3, $4 } } }' # add additional categories to exclude
awk -F "," 'BEGIN {OFS = FS} FNR > 1 { if ($2 == "Tax") { print $1, $2, $3, $4 } }' paystubs.csv # tax witholding
awk -F "," 'BEGIN {OFS = FS} FNR > 1 { if ($2 == "Tax") { print $1, $2, $3, "-"$4 } }' paystubs.csv # tax spend
```
