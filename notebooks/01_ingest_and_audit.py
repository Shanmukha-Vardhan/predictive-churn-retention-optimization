"""
01_ingest_and_audit.py
Step 1: Ingest Online Retail II Excel sheets, audit the data, 
and export to a high-speed SQLite database and compressed CSV.
"""

import os
import sqlite3
import pandas as pd
from datetime import datetime

RAW_FILE = "project_1/data/raw/online_retail_II.xlsx"
DB_FILE = "project_1/data/retail.db"
PROCESSED_CSV = "project_1/data/processed/online_retail_combined.csv.gz"

print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting data ingestion from {RAW_FILE}...")

# Read both sheets
# Year 2009-2010: 2009-12-01 to 2010-12-09
# Year 2010-2011: 2010-12-01 to 2011-12-09
excel_file = pd.ExcelFile(RAW_FILE)
print(f"Found sheets: {excel_file.sheet_names}")

df_list = []
for sheet in excel_file.sheet_names:
    print(f"Reading sheet '{sheet}'...")
    df_sheet = pd.read_excel(excel_file, sheet_name=sheet)
    df_sheet["sheet_source"] = sheet
    df_list.append(df_sheet)
    print(f" -> Sheet '{sheet}' loaded: {len(df_sheet):,} rows.")

df = pd.concat(df_list, ignore_index=True)
print(f"\nTotal rows ingested: {len(df):,}")

# Standardize column names to snake_case
column_mapping = {
    'Invoice': 'invoice',
    'StockCode': 'stock_code',
    'Description': 'description',
    'Quantity': 'quantity',
    'InvoiceDate': 'invoice_date',
    'Price': 'price',
    'Customer ID': 'customer_id',
    'Country': 'country',
    'sheet_source': 'sheet_source'
}
df.rename(columns=column_mapping, inplace=True)

# Coerce customer_id to float/nullable int
df['customer_id'] = pd.to_numeric(df['customer_id'], errors='coerce')

# Convert invoice_date to datetime
df['invoice_date'] = pd.to_datetime(df['invoice_date'])

# Ensure string types
df['invoice'] = df['invoice'].astype(str)
df['stock_code'] = df['stock_code'].astype(str)
df['description'] = df['description'].astype(str)
df['country'] = df['country'].astype(str)

# Calculate Line Total Revenue
df['line_total'] = df['quantity'] * df['price']

# Flag cancellations (Invoice starting with 'C')
df['is_cancellation'] = df['invoice'].str.startswith('C').astype(int)

# --- AUDIT METRICS ---
print("\n" + "="*50)
print("             DATA AUDIT SUMMARY")
print("="*50)
print(f"Total Transactions (Rows):      {len(df):,}")
print(f"Date Range:                     {df['invoice_date'].min().strftime('%Y-%m-%d')} to {df['invoice_date'].max().strftime('%Y-%m-%d')}")
print(f"Unique Invoices:                {df['invoice'].nunique():,}")
print(f"Unique Stock Codes:             {df['stock_code'].nunique():,}")
print(f"Unique Customers:               {df['customer_id'].dropna().nunique():,}")
print(f"Unique Countries:               {df['country'].nunique():,}")

missing_cust = df['customer_id'].isna().sum()
pct_missing_cust = (missing_cust / len(df)) * 100
print(f"Missing Customer IDs:           {missing_cust:,} ({pct_missing_cust:.2f}%)")

cancellations = df['is_cancellation'].sum()
pct_canc = (cancellations / len(df)) * 100
print(f"Cancellations (Invoice starts 'C'): {cancellations:,} ({pct_canc:.2f}%)")

negative_qty = (df['quantity'] <= 0).sum()
print(f"Rows with Quantity <= 0:        {negative_qty:,} ({(negative_qty / len(df))*100:.2f}%)")

zero_price = (df['price'] <= 0).sum()
print(f"Rows with Price <= 0:           {zero_price:,} ({(zero_price / len(df))*100:.2f}%)")

print("="*50)

# Export compressed CSV for fast future loads
print(f"\nSaving consolidated dataset to {PROCESSED_CSV}...")
df.to_csv(PROCESSED_CSV, index=False, compression='gzip')

# Export to SQLite database
print(f"Creating SQLite database at {DB_FILE}...")
os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
conn = sqlite3.connect(DB_FILE)

# Write to raw_transactions table
df.to_sql("raw_transactions", conn, if_exists="replace", index=False)

# Create indices for high-performance SQL analytics
print("Building SQL indexes for fast query execution...")
cursor = conn.cursor()
cursor.execute("CREATE INDEX IF NOT EXISTS idx_cust_id ON raw_transactions(customer_id);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_invoice ON raw_transactions(invoice);")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_date ON raw_transactions(invoice_date);")
conn.commit()
conn.close()

print(f"\n[DONE] Ingestion complete. SQLite DB ready for SQL queries at {DB_FILE}!")
