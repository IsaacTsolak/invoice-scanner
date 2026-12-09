# Bar Inventory Scanner

Photograph a delivery invoice and the bar's inventory updates itself. Automated invoice-to-inventory tracking and usage analytics for a working bar, built on the Google Sheet the bar already uses.

![Ordering](docs/ordering.png)

## The problem

Bar inventory is usually a spreadsheet that only shows what's on the shelf *right now*. Deliveries get typed in by hand, and there's no history, so nobody can answer: how much are we actually going through? What's running out? Where is the money going?

## What it does

- **Reads invoice photos:** an AI vision model (Gemini) pulls the invoice number, item codes, quantities, and prices from a phone photo
- **Learns the product catalog:** the first time a distributor item code appears, it suggests the closest sheet products and saves your choice, so every future invoice matches automatically
- **Human review before anything changes:** the scan writes a plain-text file to check against the paper invoice, and nothing touches the sheet until you confirm
- **Never guesses:** unmatched items are flagged for review instead of going to the wrong product
- **Builds history:** logs every delivery and saves a nightly count snapshot
- **Analytics dashboard:** below par, days of stock left, usage per bottle, cost of product used, and delivery spend, for any time period

## Screenshots

| Usage | Costs |
|---|---|
| ![Usage](docs/Usage.png) | ![Costs](docs/Costs.png) |

![Deliveries](docs/Deliveries.png)

## How it works

```mermaid
flowchart TD
    A[Invoice photo] --> B[Gemini vision reader]
    B --> C[Match item codes]
    C --> D[Review text file]
    D --> E[Update back stock]
    D --> F[Flag for review]
    E --> G[Deliveries Log]
    F --> G
    H[Nightly count] --> I[Counts Log]
    G --> J[Streamlit dashboard]
    I --> J
```

Usage per product per day:

> **Used = last night's count + today's deliveries − tonight's count**

## Design decisions

- **Structured AI output:** the vision model must fill a strict schema (Pydantic), so its answers can't change shape between runs
- **Doesn't let the AI guess:** an unreadable invoice number comes back as `UNKNOWN` instead of a made-up number that could slip past the duplicate check
- **Learned matching by item code:** fuzzy suggestions (difflib) the first time, then exact matches by distributor item code, which is more reliable than matching on names
- **Human in the loop:** photo → reviewable text file → confirmed update
- **Snapshot vs. history:** the inventory tab shows current state; the Deliveries and Counts logs keep every record, which is what makes usage and trend analytics possible
- **Duplicate protection:** an invoice number or a night's counts can't be logged twice
- **Business date:** closing after midnight still counts as the previous night's service
- **Messy data handling:** typos like `,5` and placeholders like `-` are cleaned in code, so the bar's sheet never has to change
- **Batch writes:** updates go to Google in one request to stay within API rate limits
- **Tested with a simulator:** resets a test sheet to par and simulates deliveries and sales, so the analytics can be checked against known answers

## Tech stack

Python · Gemini API · Pydantic · pandas · Streamlit · Google Sheets API (gspread)

## Project structure

| File | Purpose |
|---|---|
| `invoice_reader.py` | Reads an invoice photo into structured data with Gemini |
| `matcher.py` | Matches item codes to sheet products and learns new ones |
| `scan_invoice.py` | Photo → reviewable `sample_invoice.txt` |
| `main.py` | Applies an invoice to the sheet and the Deliveries Log |
| `close_day.py` | Night: save the count snapshot |
| `dashboard.py` | Streamlit analytics dashboard |
| `sheet_utils.py` | Shared helpers: connect, load products, clean values |
| `simulate.py` | Test-only: reset to par and simulate days |
| `product_map.csv` | Learned item code → product matches |

## Running it

```
pip install -r requirements.txt
python scan_invoice.py invoices/photo.jpeg   # photo -> sample_invoice.txt
python main.py                               # apply it to the sheet
python close_day.py                          # save tonight's counts
streamlit run dashboard.py
```

Requires a Google service account key (`credentials.json`) with access to the sheet, and a Gemini API key in a `.env` file (`GEMINI_API_KEY=...`). Neither is included in the repo, and invoice photos are kept out of version control.

## Roadmap

- Track the actual price paid per invoice, for price-change alerts
- Profit and pour cost % from menu prices
- Variance: compare usage to Square POS sales to find over-pouring and waste
- A "resolve" button in the dashboard for items flagged for review