# scripts/generate_fake_data.py
import csv, random, os
from datetime import datetime, timedelta

os.makedirs("data", exist_ok=True)

# Users
users = []
for i in range(1, 11):
    uid = f"u{i}"
    users.append([uid, f"User{i}", f"user{i}@example.com", str(random.randint(20000,120000))])
with open("data/users.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["user_id","name","email","monthly_income"])
    w.writerows(users)

# Transactions (~50)
txs = []
start = datetime.now() - timedelta(days=180)
for i in range(1, 51):
    uid = random.choice(users)[0]
    date = (start + timedelta(days=random.randint(0,180))).strftime("%Y-%m-%d")
    amt = round(random.choice([ -1,1 ]) * random.randint(100,20000), 2)
    ttype = "debit" if amt < 0 else "credit"
    desc = random.choice(["grocery","salary","emi-homebank","card-payment","upi-transfer","bill"])
    status = random.choice(["posted","pending","posted","posted"])
    txs.append([f"t{i}", uid, date, str(amt), ttype, desc, status])
with open("data/transactions.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["tx_id","user_id","date","amount","type","description","status"])
    w.writerows(txs)

# Loans (~100 across 3 banks)
banks = ["BankA","BankB","BankC"]
loans = []
for i in range(1,101):
    lid = f"L{i}"
    bank = random.choice(banks)
    prod = random.choice(["Personal Loan","Home Loan","Auto Loan","Salary Advance"])
    amount_min = random.choice([10000,50000,100000])
    amount_max = random.choice([200000,500000,1000000])
    rate = round(random.uniform(7.5,16.5),2)
    tenure = random.choice([12,24,36,60,120])
    min_score = random.choice([300,500,600,650,700])
    fees = random.choice([0,500,1000,2000,5000])
    loans.append([lid, bank, prod, amount_min, amount_max, rate, tenure, min_score, fees])
with open("data/loans.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["loan_id","bank","product","amount_min","amount_max","annual_rate","tenure_months","min_score","fees"])
    w.writerows(loans)

print("Fake data generated in data/ folder.")
