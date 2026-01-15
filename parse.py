"""
UltiPro Paystub Parser

This script parses an MHTML file exported from UltiPro containing paystubs.
It extracts Earnings, Deductions, and Taxes, and exports them to a CSV file.
"""

import email
from email import policy
import csv
import re
import argparse
import sys
from typing import Optional, List, Any
from bs4 import BeautifulSoup

# --- Constants ---
# CSS classes used to identify different data cells in the tables
CSS_CLASS_EARNINGS = 'CurrentData'
CSS_CLASS_DEDUCTIONS = 'CurrentEmployeeData'
CSS_CLASS_TAXES = 'CurrentTaxData'

# HTML IDs for the specific tables we are interested in
TABLE_ID_EARNINGS = 'usgEarnings'
TABLE_ID_DEDUCTIONS = 'usgDeductions'
TABLE_ID_TAXES = 'usgTaxes'

# CSS ID for the Pay Date cell
PAY_DATE_ID = 'PayDateData'

def parse_currency(value_str: Optional[str]) -> float:
    """
    Parses a currency string like '$1,234.56' into a float.
    
    Args:
        value_str: The string containing the currency value.
        
    Returns:
        The parsed float value, or 0.0 if parsing fails or input is empty.
    """
    if not value_str:
        return 0.0

    # Remove $, commas, and extra whitespace
    clean_str = re.sub(r'[$,\s]', '', value_str)
    try:
        return float(clean_str)
    except ValueError:
        return 0.0

def process_section(
    soup: BeautifulSoup, 
    table_id: str, 
    amount_css_class: str, 
    category_name: str, 
    pay_date: str, 
    writer: Any
) -> None:
    """
    Finds a table by ID, iterates its rows, extracts type and amount,
    and writes to the CSV writer if the amount is non-zero.

    Args:
        soup: The BeautifulSoup object for the current frame.
        table_id: The HTML ID of the table to process.
        amount_css_class: The CSS class of the td containing the current amount.
        category_name: The category to write to the CSV (e.g., "Earning").
        pay_date: The date of the paystub.
        writer: The csv.writer object.
    """
    table = soup.find('table', id=table_id)
    if not table:
        return

    tbody = table.find('tbody')
    if not tbody:
        return

    for row in tbody.find_all('tr'):
        # The header usually contains the name of the item (e.g., "Federal Income Tax")
        header = row.find('th')
        if not header:
            # Fallback: for some rows, the name might be in the first td if th is missing
            cols = row.find_all('td')
            if cols:
                header = cols[0]
        
        if header:
            item_type = header.get_text(strip=True)
            
            # Find the amount cell based on the specific class for this table type
            current_data = row.find('td', class_=amount_css_class)
            if current_data:
                amount = parse_currency(current_data.get_text(strip=True))
                if amount != 0:
                    writer.writerow([pay_date, category_name, item_type, f"{amount:.2f}"])

def process_paystub(html_content: str, writer: Any) -> None:
    """
    Parses a single HTML paystub frame and writes extracted data to the CSV.

    Args:
        html_content: The HTML content of the paystub frame.
        writer: The csv.writer object.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 1. Extract Pay Date
    pay_date_element = soup.find('td', id=PAY_DATE_ID)
    if not pay_date_element:
        # If we can't find a date, this might not be a valid paystub frame
        return
    pay_date = pay_date_element.get_text(strip=True)

    # 2. Process Earnings
    process_section(soup, TABLE_ID_EARNINGS, CSS_CLASS_EARNINGS, "Earning", pay_date, writer)

    # 3. Process Deductions
    process_section(soup, TABLE_ID_DEDUCTIONS, CSS_CLASS_DEDUCTIONS, "Deduction", pay_date, writer)

    # 4. Process Taxes
    process_section(soup, TABLE_ID_TAXES, CSS_CLASS_TAXES, "Tax", pay_date, writer)

def main() -> None:
    parser = argparse.ArgumentParser(description='Parse UltiPro paystubs from MHTML to CSV.')
    parser.add_argument('input', nargs='?', default='Paystubs.mhtml', help='Input MHTML file')
    parser.add_argument('output', nargs='?', default='paystubs.csv', help='Output CSV file')
    
    args = parser.parse_args()

    print(f"Reading {args.input}...")

    try:
        with open(args.input, 'rb') as f:
            msg = email.message_from_binary_file(f, policy=policy.default)
    except FileNotFoundError:
        print(f"Error: File '{args.input}' not found.")
        sys.exit(1)

    print("File read. Processing parts...")

    try:
        with open(args.output, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['Date', 'Category', 'Type', 'Amount'])

            count = 0
            if msg.is_multipart():
                for part in msg.walk():
                    # We are looking for the HTML parts that represent paystubs
                    content_type = part.get_content_type()
                    if content_type == 'text/html':
                        # Decode content
                        try:
                            content = part.get_content()
                        except Exception as e:
                            print(f"Skipping part due to encoding error: {e}")
                            continue
                            
                        # Basic heuristic to skip navigation frames or empty frames
                        # We verify it's a paystub by looking for the Pay Date ID or Earnings Table
                        if f'id="{PAY_DATE_ID}"' in content or TABLE_ID_EARNINGS in content:
                            process_paystub(content, writer)
                            count += 1
            else:
                print("Warning: The provided file is not a multipart MHTML file.")

        print(f"Done. Processed {count} paystub frames. Output written to {args.output}")

    except IOError as e:
        print(f"Error writing to output file '{args.output}': {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
