"""
Mock Data Generator for Finance Sales Automation
Generates sample CSV files for bank statements, invoices, and sales data.
"""

import os
import random
import csv
from datetime import datetime, timedelta

# Ensure reproducibility
random.seed(42)

# Output directory
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")


def ensure_output_dir():
    """Create output directory if it doesn't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_bank_statement(num_records=200):
    """Generate bank_statement.csv with Dates, Descriptions (some messy), and Amounts."""
    
    # Clean descriptions
    clean_descriptions = [
        "Salary Deposit",
        "Utility Payment - Electric",
        "Grocery Store Purchase",
        "Office Supplies",
        "Client Payment Received",
        "Insurance Premium",
        "Software Subscription",
        "Rent Payment",
        "Travel Expense Reimbursement",
        "Marketing Services",
    ]
    
    # Messy descriptions (typos, inconsistent formatting, extra spaces)
    messy_descriptions = [
        "  CHCK DEP   ",
        "POS PYMNT #38291 ref:unknown",
        "WIRE TRF - acct ending 4421  ",
        "ATM WTHDRWL  loc: downtown",
        "PAYROLL    -  empl#2933",
        "VNDR PMT - inv##2391",
        "Misc. expense???",
        "REFND  -  order canceled  ",
        "fee: overdraft ($35)",
        "Unknown - pending review...",
        "CC PYMT - stmt 01/15",
        "  transfer from  savings  ",
        "AUTOPAY - loan #8812",
        "adjustment (see notes)",
        "DEBIT POS     ",
    ]
    
    all_descriptions = clean_descriptions + messy_descriptions
    
    # Generate date range (last 6 months)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=180)
    
    records = []
    for _ in range(num_records):
        # Random date
        days_offset = random.randint(0, 180)
        date = start_date + timedelta(days=days_offset)
        
        # Random description (40% chance of messy)
        if random.random() < 0.4:
            description = random.choice(messy_descriptions)
        else:
            description = random.choice(clean_descriptions)
        
        # Random amount (mix of positive and negative)
        if random.random() < 0.3:
            # Income/deposit (positive)
            amount = round(random.uniform(500, 15000), 2)
        else:
            # Expense (negative)
            amount = round(-random.uniform(10, 5000), 2)
        
        records.append({
            "Date": date.strftime("%Y-%m-%d"),
            "Description": description,
            "Amount": amount
        })
    
    # Sort by date
    records.sort(key=lambda x: x["Date"])
    
    # Write to CSV
    filepath = os.path.join(OUTPUT_DIR, "bank_statement.csv")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Date", "Description", "Amount"])
        writer.writeheader()
        writer.writerows(records)
    
    print(f"Generated: {filepath} ({num_records} records)")


def generate_invoices(num_records=150):
    """Generate invoices.csv with Invoice IDs, Client Names, Amounts Due, and Status."""
    
    client_names = [
        "Acme Corporation",
        "TechStart Inc.",
        "Global Logistics Ltd.",
        "Summit Healthcare",
        "Blue Ocean Retail",
        "Pioneer Manufacturing",
        "Vertex Solutions",
        "Cascade Enterprises",
        "Horizon Media Group",
        "Atlas Construction",
        "Stellar Finance",
        "Quantum Analytics",
        "Metro Services Co.",
        "Apex Consulting",
        "Riverdale Partners",
    ]
    
    statuses = ["Paid", "Pending", "Overdue", "Cancelled", "Partial"]
    status_weights = [0.45, 0.25, 0.15, 0.05, 0.10]
    
    records = []
    for i in range(1, num_records + 1):
        invoice_id = f"INV-{2024000 + i}"
        client_name = random.choice(client_names)
        amount_due = round(random.uniform(250, 50000), 2)
        status = random.choices(statuses, weights=status_weights, k=1)[0]
        
        records.append({
            "Invoice_ID": invoice_id,
            "Client_Name": client_name,
            "Amount_Due": amount_due,
            "Status": status
        })
    
    # Write to CSV
    filepath = os.path.join(OUTPUT_DIR, "invoices.csv")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Invoice_ID", "Client_Name", "Amount_Due", "Status"])
        writer.writeheader()
        writer.writerows(records)
    
    print(f"Generated: {filepath} ({num_records} records)")


def generate_sales_data():
    """Generate sales_data.csv with daily sales for 12 months across 3 regions."""
    
    regions = ["North", "South", "West"]
    
    # Date range: last 12 months
    end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=365)
    
    records = []
    current_date = start_date
    
    while current_date <= end_date:
        for region in regions:
            # Base sales with some regional variation
            base_sales = {
                "North": 8000,
                "South": 6500,
                "West": 7200
            }[region]
            
            # Add seasonality (higher in Q4)
            month = current_date.month
            if month in [10, 11, 12]:
                seasonal_factor = 1.3
            elif month in [6, 7, 8]:
                seasonal_factor = 0.85
            else:
                seasonal_factor = 1.0
            
            # Weekend effect (lower sales)
            day_of_week = current_date.weekday()
            weekend_factor = 0.6 if day_of_week >= 5 else 1.0
            
            # Random daily variation
            daily_variation = random.uniform(0.8, 1.2)
            
            # Calculate daily sales
            daily_sales = round(base_sales * seasonal_factor * weekend_factor * daily_variation, 2)
            
            # Competitor price (base around $45-55 with small variation)
            competitor_price = round(random.uniform(45, 55), 2)
            
            # Our price (usually slightly lower, sometimes higher)
            price_diff = random.uniform(-5, 3)
            our_price = round(competitor_price + price_diff, 2)
            
            records.append({
                "Date": current_date.strftime("%Y-%m-%d"),
                "Region": region,
                "Daily_Sales": daily_sales,
                "Competitor_Price": competitor_price,
                "Our_Price": our_price
            })
        
        current_date += timedelta(days=1)
    
    # Write to CSV
    filepath = os.path.join(OUTPUT_DIR, "sales_data.csv")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Date", "Region", "Daily_Sales", "Competitor_Price", "Our_Price"])
        writer.writeheader()
        writer.writerows(records)
    
    print(f"Generated: {filepath} ({len(records)} records)")


def main():
    """Generate all mock data files."""
    print("=" * 50)
    print("Mock Data Generator")
    print("=" * 50)
    
    ensure_output_dir()
    
    generate_bank_statement()
    generate_invoices()
    generate_sales_data()
    
    print("=" * 50)
    print("All files generated successfully!")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    main()
