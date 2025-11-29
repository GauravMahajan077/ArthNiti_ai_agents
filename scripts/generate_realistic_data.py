# scripts/generate_realistic_data.py
import csv
import random
from datetime import datetime, timedelta
import os

os.makedirs("data", exist_ok=True)

# Users with realistic financial profiles
users = [
    {"user_id": "ef7d54dc-a660-463e-bc43-820d07b213a9", "name": "Rahul Sharma", "aadhaar": "123456789012", "pan": "PANAB1234K", "monthly_income": 75000, "user_number": "1"},
    {"user_id": "971874e0-0310-4864-bfa5-c78e79dc0da2", "name": "Preety Desai", "aadhaar": "234567890123", "pan": "PANCD2345T", "monthly_income": 45000, "user_number": "2"},
    {"user_id": "18ad851e-ffed-40da-b564-92077f1abbb8", "name": "Amit Kumar", "aadhaar": "345678901234", "pan": "PANEF3456A", "monthly_income": 35000, "user_number": "3"},
    {"user_id": "4a18e8f4-b2e4-4742-ae7d-32fe52e52e98", "name": "Sunita Verma", "aadhaar": "456789012345", "pan": "PANGH4567O", "monthly_income": 55000, "user_number": "4"},
    {"user_id": "2163bc2d-eaaf-4238-8e07-649959198931", "name": "Vikash Singh", "aadhaar": "567890123456", "pan": "PANIJ5678D", "monthly_income": 25000, "user_number": "5"},
    {"user_id": "a1b2c3d4-e5f6-7890-g1h2-i3j4k5l6m7n8", "name": "Meera Patel", "aadhaar": "678901234567", "pan": "PANKL6789P", "monthly_income": 65000, "user_number": "6"},
    {"user_id": "b2c3d4e5-f6g7-8901-h2i3-j4k5l6m7n8o9", "name": "Deepak Rao", "aadhaar": "789012345678", "pan": "PANMN7890Q", "monthly_income": 85000, "user_number": "7"},
    {"user_id": "c3d4e5f6-g7h8-9012-i3j4-k5l6m7n8o9p0", "name": "Anita Reddy", "aadhaar": "890123456789", "pan": "PANOP8901R", "monthly_income": 40000, "user_number": "8"},
    {"user_id": "d4e5f6g7-h8i9-0123-j4k5-l6m7n8o9p0q1", "name": "Rajesh Gupta", "aadhaar": "901234567890", "pan": "PANQR9012S", "monthly_income": 50000, "user_number": "9"},
    {"user_id": "e5f6g7h8-i9j0-1234-k5l6-m7n8o9p0q1r2", "name": "Pooja Mehta", "aadhaar": "012345678901", "pan": "PANST0123T", "monthly_income": 30000, "user_number": "10"}
]

# Write users CSV
with open("data/users.csv","w",newline="",encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(["user_id","full_name","dob","phone","email","aadhaar_number","pan_number","password","created_at","user_number","monthly_income"])
    for i, user in enumerate(users):
        # Generate realistic data for each user
        phone = f"98765{random.randint(10000, 99999)}"
        email = f"{user['name'].lower().replace(' ', '.')}@example.com"
        dob = f"19{random.randint(80, 99)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
        password = f"password{100 + i}"
        created_at = "2025-11-25T06:43:37.971321"
        w.writerow([
            user["user_id"],
            user["name"],
            dob,
            phone,
            email,
            user["aadhaar"],
            user["pan"],
            password,
            created_at,
            user["user_number"],
            user["monthly_income"]
        ])

# Generate realistic transactions for each user
txs = []
start_date = datetime.now() - timedelta(days=365)

for user in users:
    user_id = user["user_id"]
    user_number = user["user_number"]
    monthly_income = float(user["monthly_income"])
    
    # Generate 30-50 transactions per user over the past year
    num_transactions = random.randint(30, 50)
    
    for i in range(num_transactions):
        # Transaction date
        days_ago = random.randint(0, 365)
        tx_date = (start_date + timedelta(days=days_ago)).strftime("%Y-%m-%d")
        
        # Transaction types with realistic probabilities
        tx_type = random.choices(
            ["salary", "rent", "grocery", "utilities", "emi", "shopping", "entertainment", "medical", "investment", "other"],
            weights=[0.05, 0.08, 0.15, 0.12, 0.15, 0.15, 0.10, 0.05, 0.05, 0.10]
        )[0]
        
        # Transaction amounts based on type
        if tx_type == "salary":
            amount = round(monthly_income, 2)
            description = "Salary Credit"
            credit_debit = "C"
        elif tx_type == "rent":
            amount = round(monthly_income * 0.3, 2)
            description = "House Rent Payment"
            credit_debit = "D"
        elif tx_type == "grocery":
            amount = round(random.uniform(500, 3000), 2)
            description = "Grocery Shopping"
            credit_debit = "D"
        elif tx_type == "utilities":
            amount = round(random.uniform(800, 2500), 2)
            description = random.choice(["Electricity Bill", "Water Bill", "Gas Bill", "Internet Bill"])
            credit_debit = "D"
        elif tx_type == "emi":
            amount = round(monthly_income * 0.2, 2)
            description = random.choice(["Home Loan EMI", "Car Loan EMI", "Personal Loan EMI"])
            credit_debit = "D"
        elif tx_type == "shopping":
            amount = round(random.uniform(1000, 8000), 2)
            description = random.choice(["Online Shopping", "Clothing Store", "Electronics Purchase"])
            credit_debit = "D"
        elif tx_type == "entertainment":
            amount = round(random.uniform(500, 3000), 2)
            description = random.choice(["Movie Tickets", "Restaurant", "Streaming Service", "Travel Booking"])
            credit_debit = "D"
        elif tx_type == "medical":
            amount = round(random.uniform(1000, 10000), 2)
            description = random.choice(["Medical Expenses", "Pharmacy", "Hospital Bills"])
            credit_debit = "D"
        elif tx_type == "investment":
            amount = round(random.uniform(2000, monthly_income * 0.2), 2)
            description = random.choice(["Mutual Fund SIP", "Fixed Deposit", "Insurance Premium"])
            credit_debit = "D"
        else:  # other
            amount = round(random.uniform(100, 5000), 2)
            description = random.choice(["ATM Withdrawal", "Transfer", "Service Charge", "Miscellaneous"])
            credit_debit = "D" if random.random() > 0.3 else "C"
            if credit_debit == "C":
                amount = round(random.uniform(100, 3000), 2)
        
        # Status (mostly posted, some pending)
        status = random.choices(["posted", "pending"], weights=[0.9, 0.1])[0]
        
        tx_id = f"tx_{user_number}_{i:03d}_{random.randint(1000, 9999)}"
        profile_id = user_id
        
        txs.append([
            tx_id,
            profile_id,
            tx_date,
            amount,
            credit_debit,
            "",  # balance
            description,
            "",  # raw_doc_ref
            user_number
        ])

# Write transactions CSV
with open("data/transactions.csv","w",newline="",encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(["txn_id","profile_id","txn_date","amount","credit_debit","balance","description","raw_doc_ref","user_number"])
    w.writerows(txs)

# Loans data (same as before but with updated header)
banks = ["State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak Mahindra Bank"]
loans = []

# Personal Loans
for i in range(1, 21):
    lid = f"PL{i:03d}"
    bank = random.choice(banks)
    prod = "Personal Loan"
    amount_min = 50000
    amount_max = random.choice([500000, 1000000, 1500000])
    rate = round(random.uniform(10.5, 24.5), 2)
    tenure = random.choice([12, 24, 36, 48, 60])
    min_score = random.choice([300, 500, 600, 650, 700])
    fees = random.choice([0, 500, 1000, 2000, 5000])
    loans.append([lid, bank, prod, amount_min, amount_max, rate, tenure, min_score, fees])

# Home Loans
for i in range(1, 16):
    lid = f"HL{i:03d}"
    bank = random.choice(banks)
    prod = "Home Loan"
    amount_min = 1000000
    amount_max = random.choice([25000000, 50000000, 75000000])
    rate = round(random.uniform(8.5, 12.5), 2)
    tenure = random.choice([120, 180, 240, 300, 360])
    min_score = random.choice([650, 700, 750, 800])
    fees = random.choice([0, 10000, 25000, 50000])
    loans.append([lid, bank, prod, amount_min, amount_max, rate, tenure, min_score, fees])

# Car Loans
for i in range(1, 16):
    lid = f"CL{i:03d}"
    bank = random.choice(banks)
    prod = "Car Loan"
    amount_min = 200000
    amount_max = random.choice([5000000, 10000000, 15000000])
    rate = round(random.uniform(8.0, 15.0), 2)
    tenure = random.choice([36, 48, 60, 72, 84])
    min_score = random.choice([500, 600, 650, 700])
    fees = random.choice([0, 5000, 10000, 15000])
    loans.append([lid, bank, prod, amount_min, amount_max, rate, tenure, min_score, fees])

# Write loans CSV
with open("data/loans.csv","w",newline="",encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(["loan_id","bank","product","amount_min","amount_max","annual_rate","tenure_months","min_score","fees"])
    w.writerows(loans)

print("Realistic data generated in data/ folder.")
print(f"Generated {len(users)} users with {len(txs)} transactions and {len(loans)} loan products.")