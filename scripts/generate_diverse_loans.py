# scripts/generate_diverse_loans.py
import csv
import random
from datetime import datetime
import os

os.makedirs("data", exist_ok=True)

# Diverse financial institutions
banks = [
    "State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank", 
    "Kotak Mahindra Bank", "Punjab National Bank", "Bank of Baroda",
    "Canara Bank", "Union Bank of India", "Bank of India"
]

nbfc = [
    "HDFC Ltd", "Muthoot Finance", "Shriram Transport Finance",
    "Bajaj Finance", "Mahindra Finance", "Cholamandalam Investment",
    "IndusInd Bank", "Aditya Birla Finance", "Tata Capital",
    "L&T Finance", "Hero FinCorp", "CAPITAL FIRST LIMITED",
    "IIFL Finance", "Reliance Commercial Finance"
]

microfinance = [
    "Gram Seva Mandal", "Bachhat GAT", "Self Employed Women's Association (SEWA)",
    "Grameen Koota Financial Services", "Annapurna Micro Finance", "Sarvodaya Microfinance",
    "Janalakshmi Financial Services", "Ujjivan Financial Services",
    "Bandhan Financial Services", "SKS Microfinance"
]

local_vendors = [
    "Local Money Lender - Rajesh", "Village Cooperative Society",
    "Local Gold Merchant - Ahmed", "Community Loan Group - Mumbai",
    "Temple Trust Loan Facility", "Local Business Association Fund",
    "Cooperative Credit Society - Delhi", "Gramin Bank Branch"
]

# Loan types with characteristics
loan_types = {
    "Home Loan": {
        "amount_range": (500000, 50000000),
        "rate_range": (8.5, 12.5),
        "tenure_range": (120, 360),  # 10-30 years
        "min_score_range": (650, 800),
        "fees_range": (0, 50000),
        "collateral": "Property"
    },
    "Personal Loan": {
        "amount_range": (50000, 1500000),
        "rate_range": (10.5, 24.5),
        "tenure_range": (12, 60),  # 1-5 years
        "min_score_range": (300, 700),
        "fees_range": (0, 25000),
        "collateral": "None"
    },
    "Education Loan": {
        "amount_range": (100000, 5000000),
        "rate_range": (9.5, 15.5),
        "tenure_range": (60, 240),  # 5-20 years
        "min_score_range": (500, 750),
        "fees_range": (0, 15000),
        "collateral": "Guarantor/Future Income"
    },
    "Business Loan": {
        "amount_range": (200000, 20000000),
        "rate_range": (12.0, 22.0),
        "tenure_range": (12, 120),  # 1-10 years
        "min_score_range": (400, 750),
        "fees_range": (0, 100000),
        "collateral": "Business Assets"
    },
    "Gold Loan": {
        "amount_range": (25000, 2000000),
        "rate_range": (10.0, 18.0),
        "tenure_range": (6, 60),  # 6 months - 5 years
        "min_score_range": (300, 800),
        "fees_range": (0, 5000),
        "collateral": "Gold Jewelry"
    },
    "Vehicle Loan": {
        "amount_range": (100000, 5000000),
        "rate_range": (8.0, 15.0),
        "tenure_range": (12, 84),  # 1-7 years
        "min_score_range": (500, 800),
        "fees_range": (0, 20000),
        "collateral": "Vehicle"
    },
    "Micro Credit": {
        "amount_range": (5000, 100000),
        "rate_range": (15.0, 30.0),
        "tenure_range": (3, 24),  # 3 months - 2 years
        "min_score_range": (300, 600),
        "fees_range": (0, 2000),
        "collateral": "Group Guarantee"
    }
}

# Generate diverse loan products
loans = []
loan_id_counter = 1

# Generate loans for each institution type and loan category
for loan_type, params in loan_types.items():
    # Banks (30% of total loans)
    for i in range(8):
        lender = random.choice(banks)
        lid = f"{loan_type[:2].upper()}{loan_id_counter:03d}B"
        amount_min = params["amount_range"][0]
        amount_max = random.choice([params["amount_range"][1]//4, params["amount_range"][1]//2, params["amount_range"][1]])
        rate = round(random.uniform(params["rate_range"][0], params["rate_range"][1]), 2)
        
        # Safe tenure generation
        tenure_values = list(range(params["tenure_range"][0], params["tenure_range"][1]+1, 12))
        if tenure_values:
            tenure = random.choice(tenure_values)
        else:
            tenure = params["tenure_range"][0]
            
        min_score = random.choice(range(params["min_score_range"][0], params["min_score_range"][1]+1, 50))
        fees = random.choice(range(params["fees_range"][0], params["fees_range"][1]+1, 500))
        
        loans.append([lid, lender, loan_type, amount_min, amount_max, rate, tenure, min_score, fees])
        loan_id_counter += 1
    
    # NBFCs (25% of total loans)
    for i in range(6):
        lender = random.choice(nbfc)
        lid = f"{loan_type[:2].upper()}{loan_id_counter:03d}N"
        amount_min = params["amount_range"][0]
        amount_max = random.choice([params["amount_range"][1]//4, params["amount_range"][1]//2, params["amount_range"][1]])
        rate = round(random.uniform(params["rate_range"][0], params["rate_range"][1]), 2)
        
        # Safe tenure generation
        tenure_values = list(range(params["tenure_range"][0], params["tenure_range"][1]+1, 12))
        if tenure_values:
            tenure = random.choice(tenure_values)
        else:
            tenure = params["tenure_range"][0]
            
        min_score = random.choice(range(params["min_score_range"][0], params["min_score_range"][1]+1, 50))
        fees = random.choice(range(params["fees_range"][0], params["fees_range"][1]+1, 500))
        
        loans.append([lid, lender, loan_type, amount_min, amount_max, rate, tenure, min_score, fees])
        loan_id_counter += 1
    
    # Microfinance Institutions (25% of total loans)
    for i in range(6):
        lender = random.choice(microfinance)
        lid = f"{loan_type[:2].upper()}{loan_id_counter:03d}M"
        amount_min = params["amount_range"][0] // 10  # Smaller amounts for microfinance
        amount_max = min(params["amount_range"][1] // 5, 500000)  # Cap for microfinance
        rate = round(random.uniform(params["rate_range"][0], params["rate_range"][1]), 2)
        
        # Safe tenure generation for microfinance (shorter tenures)
        tenure_values = list(range(params["tenure_range"][0], min(params["tenure_range"][1], 60)+1, 6))
        if tenure_values:
            tenure = random.choice(tenure_values)
        else:
            tenure = params["tenure_range"][0]
            
        min_score = random.choice(range(params["min_score_range"][0]-100, params["min_score_range"][1]+1, 50))
        fees = random.choice(range(params["fees_range"][0], min(params["fees_range"][1], 5000)+1, 100))
        
        loans.append([lid, lender, loan_type, amount_min, amount_max, rate, tenure, min_score, fees])
        loan_id_counter += 1
    
    # Local Vendors (20% of total loans)
    for i in range(5):
        lender = random.choice(local_vendors)
        lid = f"{loan_type[:2].upper()}{loan_id_counter:03d}L"
        amount_min = params["amount_range"][0] // 20  # Very small amounts
        amount_max = min(params["amount_range"][1] // 10, 200000)  # Cap for local vendors
        rate = round(random.uniform(params["rate_range"][0], params["rate_range"][1] + 5), 2)  # Higher rates
        
        # Safe tenure generation for local vendors (very short tenures)
        tenure_values = list(range(max(params["tenure_range"][0]//4, 1), min(params["tenure_range"][1]//2, 36)+1, 3))
        if tenure_values:
            tenure = random.choice(tenure_values)
        else:
            tenure = max(params["tenure_range"][0]//4, 1)
            
        min_score = random.choice(range(params["min_score_range"][0]-200, params["min_score_range"][1]+1, 50))
        fees = random.choice(range(params["fees_range"][0], min(params["fees_range"][1], 10000)+1, 100))
        
        loans.append([lid, lender, loan_type, amount_min, amount_max, rate, tenure, min_score, fees])
        loan_id_counter += 1

# Add some special loan products
special_loans = [
    # Emergency loans
    [f"EM{loan_id_counter:03d}B", "HDFC Bank", "Emergency Personal Loan", 10000, 200000, 18.5, 12, 400, 1000],
    [f"EM{loan_id_counter+1:03d}M", "Gram Seva Mandal", "Emergency Micro Loan", 5000, 50000, 22.0, 6, 300, 200],
]

loan_id_counter += 2

# Festival loans
special_loans.extend([
    [f"FL{loan_id_counter:03d}B", "ICICI Bank", "Festival Advance", 25000, 500000, 12.0, 12, 500, 2000],
    [f"FL{loan_id_counter+1:03d}L", "Local Money Lender - Rajesh", "Festival Loan", 10000, 100000, 25.0, 6, 300, 500],
])

loan_id_counter += 2

# Agricultural loans
special_loans.extend([
    [f"AL{loan_id_counter:03d}B", "State Bank of India", "Agriculture Loan", 50000, 2000000, 7.0, 60, 400, 0],
    [f"AL{loan_id_counter+1:03d}M", "Bachhat GAT", "Farmers Credit", 10000, 200000, 14.0, 24, 300, 100],
])

# Add special loans to the list
for loan in special_loans:
    loans.append(loan)

# Write loans CSV
with open("data/loans.csv","w",newline="",encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(["loan_id","lender","loan_type","amount_min","amount_max","annual_rate","tenure_months","min_score","fees"])
    w.writerows(loans)

print("Diverse loan data generated in data/loans.csv")
print(f"Generated {len(loans)} loan products from {len(banks)+len(nbfc)+len(microfinance)+len(local_vendors)} financial institutions")
print("\nLoan Types Available:")
for loan_type in loan_types.keys():
    count = len([loan for loan in loans if loan[2] == loan_type])
    print(f"  - {loan_type}: {count} products")

print("\nInstitution Types:")
bank_loans = len([loan for loan in loans if any(bank in loan[1] for bank in banks)])
nbfc_loans = len([loan for loan in loans if any(n in loan[1] for n in nbfc)])
mf_loans = len([loan for loan in loans if any(mf in loan[1] for mf in microfinance)])
lv_loans = len([loan for loan in loans if any(lv in loan[1] for lv in local_vendors)])
print(f"  - Banks: {bank_loans} products")
print(f"  - NBFCs: {nbfc_loans} products")
print(f"  - Microfinance Institutions: {mf_loans} products")
print(f"  - Local Vendors: {lv_loans} products")

# Show sample loan products
print("\nSample Loan Products:")
print("ID\tLender\t\t\t\tLoan Type\tAmount Range\t\tRate\tTenure\tMin Score")
print("-" * 100)
for i, loan in enumerate(loans[:15]):
    print(f"{loan[0]}\t{loan[1][:25]:<25}\t{loan[2][:15]:<15}\tRs{loan[3]:<8}-Rs{loan[4]:<8}\t{loan[5]}%\t{loan[6]}m\t{loan[7]}")