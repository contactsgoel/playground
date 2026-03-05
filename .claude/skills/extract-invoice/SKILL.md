---
name: extract-invoice
description: Extract invoice date, invoice number, and invoice amount from an invoice file (PDF, image, or text), then save the data to a configured Google Sheet.
argument-hint: "[invoice-file-path]"
allowed-tools: Read, Bash
---

# Invoice Data Extractor

You are extracting structured data from an invoice file and saving it to Google Sheets.

## Invoice file

The invoice to process is: **$ARGUMENTS**

## Step 1: Read the invoice

Use the Read tool to read the invoice file at the path provided. If it is an image (jpg, jpeg, png, gif, webp) or PDF, use the Read tool which supports those formats visually.

## Step 2: Extract the following fields

Carefully extract **exactly** these three fields:

| Field           | Description                                                                 |
|-----------------|-----------------------------------------------------------------------------|
| `invoice_date`  | The date on the invoice. Normalize to `YYYY-MM-DD` format.                 |
| `invoice_number`| The invoice number or ID (e.g. `INV-1042`, `#00123`). Keep as-is.         |
| `invoice_amount`| The total amount due. Keep the numeric value only (e.g. `1250.00`). Strip currency symbols. |

If a field cannot be found, use `N/A`.

## Step 3: Confirm extraction

Before saving, display the extracted values to the user in this format:

```
Extracted from: <filename>
─────────────────────────────
Invoice Date:   <value>
Invoice Number: <value>
Invoice Amount: <value>
─────────────────────────────
```

## Step 4: Save to Google Sheets

Run the helper script to append the row to Google Sheets:

```bash
python3 "${CLAUDE_SKILL_DIR}/save_to_sheets.py" \
  --date "<invoice_date>" \
  --number "<invoice_number>" \
  --amount "<invoice_amount>" \
  --source "$ARGUMENTS"
```

## Step 5: Report outcome

- If the script exits with code 0, confirm: "Saved to Google Sheet successfully."
- If it fails, show the error output and suggest checking the setup (see Prerequisites below).

---

## Prerequisites (first-time setup)

The helper script requires:

1. **Install dependencies:**
   ```bash
   pip install gspread google-auth
   ```

2. **Google credentials:** Create a Service Account in Google Cloud Console, download the JSON key, and set:
   ```bash
   export GOOGLE_CREDENTIALS_FILE="/path/to/service-account.json"
   ```

3. **Google Sheet ID:** Set the target spreadsheet ID:
   ```bash
   export INVOICE_SHEET_ID="your_spreadsheet_id_here"
   ```
   The Sheet ID is the long string in the Google Sheets URL:
   `https://docs.google.com/spreadsheets/d/**<SHEET_ID>**/edit`

4. **Share the sheet** with the service account email (found in the JSON key file).

5. **Persist env vars** by adding the exports to your `~/.bashrc` or `~/.zshrc`.
