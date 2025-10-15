import os
import re
import json
import pandas as pd
from PyPDF2 import PdfReader

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STATEMENTS_DIR = os.path.join(BASE_DIR, "statements")
RESULTS_DIR = os.path.join(BASE_DIR, "parsed_results")

if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)

def extract_text_from_pdf(pdf_path):
    """Extract all text from a PDF file."""
    text = ""
    with open(pdf_path, "rb") as file:
        reader = PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text


def parse_credit_card_statement(text):
    """Parse text from credit card statement and extract key details."""

    data = {}

    # Extract card number (masking except last 4 digits)
    card_number = re.search(r"Card Number:\s*([Xx* ]+\d{4})", text)
    if card_number:
        data["Card Number"] = card_number.group(1)

    # Extract statement period
    period = re.search(r"Statement Period:\s*([\d/-]+)\s*to\s*([\d/-]+)", text)
    if period:
        data["Statement Period Start"] = period.group(1)
        data["Statement Period End"] = period.group(2)

    # Extract payment due date
    due_date = re.search(r"Payment Due Date:\s*([\d/-]+)", text)
    if due_date:
        data["Payment Due Date"] = due_date.group(1)

    # Extract total amount due
    total_due = re.search(r"Total Amount Due:\s*₹?([\d,]+\.\d{2})", text)
    if total_due:
        data["Total Amount Due"] = total_due.group(1)

    # Extract minimum amount due
    min_due = re.search(r"Minimum Amount Due:\s*₹?([\d,]+\.\d{2})", text)
    if min_due:
        data["Minimum Amount Due"] = min_due.group(1)

    # Extract transaction details (Date, Description, Amount)
    transactions = []
    transaction_pattern = re.compile(
        r"(\d{2}-\d{2}-\d{4})\s+([A-Za-z0-9 ,&()'\-/.]+?)\s+₹?([\d,]+\.\d{2})"
    )

    for match in transaction_pattern.finditer(text):
        transactions.append({
            "Date": match.group(1),
            "Description": match.group(2).strip(),
            "Amount": match.group(3)
        })

    data["Transactions"] = transactions
    return data


def save_results(data, bank_name):
    """Save parsed data as JSON and CSV."""
    json_path = os.path.join(RESULTS_DIR, f"{bank_name}.json")
    csv_path = os.path.join(RESULTS_DIR, f"{bank_name}.csv")

    # Save as JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    # Save transactions as CSV
    if data.get("Transactions"):
        df = pd.DataFrame(data["Transactions"])
        df.to_csv(csv_path, index=False, encoding="utf-8")

    print(f"[✅] Parsed results saved for {bank_name}")


def main():
    """Main driver function."""
    print("🔍 Starting Credit Card PDF Parsing...\n")

    for filename in os.listdir(STATEMENTS_DIR):
        if filename.lower().endswith(".pdf"):
            bank_name = filename.replace(".pdf", "")
            pdf_path = os.path.join(STATEMENTS_DIR, filename)
            print(f"📄 Parsing: {bank_name}")

            text = extract_text_from_pdf(pdf_path)
            parsed_data = parse_credit_card_statement(text)
            save_results(parsed_data, bank_name)

    print("\n✅ All PDF statements parsed successfully!")


if __name__ == "__main__":
    main()
