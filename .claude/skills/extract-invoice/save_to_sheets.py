#!/usr/bin/env python3
"""
Append extracted invoice data to a Google Sheet.

Required environment variables:
  GOOGLE_CREDENTIALS_FILE  - Path to service account JSON key file
  INVOICE_SHEET_ID         - Google Spreadsheet ID

Usage:
  python3 save_to_sheets.py --date DATE --number NUMBER --amount AMOUNT [--source SOURCE]
"""

import argparse
import os
import sys
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="Save invoice data to Google Sheets")
    parser.add_argument("--date", required=True, help="Invoice date (YYYY-MM-DD)")
    parser.add_argument("--number", required=True, help="Invoice number")
    parser.add_argument("--amount", required=True, help="Invoice amount (numeric)")
    parser.add_argument("--source", default="", help="Source file path")
    args = parser.parse_args()

    # Validate required env vars
    credentials_file = os.environ.get("GOOGLE_CREDENTIALS_FILE")
    sheet_id = os.environ.get("INVOICE_SHEET_ID")

    if not credentials_file:
        print("ERROR: GOOGLE_CREDENTIALS_FILE environment variable is not set.", file=sys.stderr)
        print("Set it to the path of your Google service account JSON key file.", file=sys.stderr)
        sys.exit(1)

    if not sheet_id:
        print("ERROR: INVOICE_SHEET_ID environment variable is not set.", file=sys.stderr)
        print("Set it to your Google Spreadsheet ID (from the sheet URL).", file=sys.stderr)
        sys.exit(1)

    if not os.path.isfile(credentials_file):
        print(f"ERROR: Credentials file not found: {credentials_file}", file=sys.stderr)
        sys.exit(1)

    try:
        import gspread
        from google.oauth2.service_account import Credentials
    except ImportError:
        print("ERROR: Required packages not installed.", file=sys.stderr)
        print("Run: pip install gspread google-auth", file=sys.stderr)
        sys.exit(1)

    # Authenticate
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    try:
        creds = Credentials.from_service_account_file(credentials_file, scopes=scopes)
        client = gspread.authorize(creds)
    except Exception as e:
        print(f"ERROR: Failed to authenticate with Google: {e}", file=sys.stderr)
        sys.exit(1)

    # Open spreadsheet
    try:
        spreadsheet = client.open_by_key(sheet_id)
        worksheet = spreadsheet.sheet1
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"ERROR: Spreadsheet not found: {sheet_id}", file=sys.stderr)
        print("Make sure the sheet exists and is shared with the service account.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: Could not open spreadsheet: {e}", file=sys.stderr)
        sys.exit(1)

    # Ensure header row exists
    try:
        first_row = worksheet.row_values(1)
        expected_headers = ["Invoice Date", "Invoice Number", "Invoice Amount", "Source File", "Imported At"]
        if not first_row:
            worksheet.append_row(expected_headers)
    except Exception as e:
        print(f"ERROR: Could not read/write header row: {e}", file=sys.stderr)
        sys.exit(1)

    # Append the invoice row
    imported_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    row = [args.date, args.number, args.amount, args.source, imported_at]

    try:
        worksheet.append_row(row)
    except Exception as e:
        print(f"ERROR: Failed to append row: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Row appended to sheet '{spreadsheet.title}' (worksheet: '{worksheet.title}')")
    print(f"  Date:   {args.date}")
    print(f"  Number: {args.number}")
    print(f"  Amount: {args.amount}")


if __name__ == "__main__":
    main()
