# src/cli.py
import argparse
import pandas as pd
from src.processors.batch_processor import generate_user_report

def load_input(users_path, tx_path, loans_path):
    users = pd.read_csv(users_path, dtype=str).fillna('')
    tx = pd.read_csv(tx_path, dtype=str).fillna('')
    # normalize tx
    def safe_float(x):
        try:
            if isinstance(x, str):
                return float(x.replace(',',''))
            return float(x)
        except:
            return 0.0
    tx['amount'] = tx['amount'].apply(safe_float)
    # Handle date column (could be 'date' or 'txn_date')
    date_col = 'date' if 'date' in tx.columns else 'txn_date'
    tx['date'] = pd.to_datetime(tx[date_col], errors='coerce')
    # Map 'profile_id' to 'user_id' for consistency
    if 'profile_id' in tx.columns and 'user_id' not in tx.columns:
        tx['user_id'] = tx['profile_id']
    
    # Link transactions to users based on user_number
    # Create a mapping from user_number to user_id
    user_mapping = dict(zip(users['user_number'], users['user_id']))
    
    # Update transaction user_id based on user_number
    tx['user_id'] = tx['user_number'].map(user_mapping)
    # Map 'credit_debit' to status information
    if 'credit_debit' in tx.columns and 'status' not in tx.columns:
        # Create a basic status column - for now just mark all as 'posted'
        # In a real system, this would come from the data
        tx['status'] = 'posted'
        # Update status for transactions marked as pending in the original data
        if 'status' in tx.columns:
            tx.loc[tx['status'].str.lower().str.contains('pending', na=False), 'status'] = 'pending'
    # Ensure description column exists
    if 'description' not in tx.columns:
        tx['description'] = ''
    loans = pd.read_csv(loans_path, dtype=str).fillna('')
    # numeric columns conversion
    for col in ['amount_min','amount_max','annual_rate','tenure_months','min_score','fees']:
        if col in loans.columns:
            loans[col] = loans[col].apply(lambda v: float(v) if str(v).strip()!="" else None)
        else:
            loans[col] = None
    if 'monthly_income' in users.columns:
        users['monthly_income'] = users['monthly_income'].apply(lambda v: float(v) if str(v).strip()!="" else 0.0)
    else:
        users['monthly_income'] = 0.0
    return users, tx, loans

def run_for_user(uid, users, tx, loans):
    # First try to find by user_id (UUID)
    user_row = users[users['user_id']==uid]
    if user_row.empty:
        # If not found, try to find by user_number (u1, u2, etc.)
        user_row = users[users['user_number']==uid[1:] if uid.startswith('u') else uid]
    if user_row.empty:
        print(f"[WARN] User {uid} not found.")
        return
    
    # Use batch processor to generate full report
    try:
        from src.processors.batch_processor import generate_user_report
        user_row = user_row.iloc[0]
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        report = generate_user_report(user_row, user_txs, loans)
        print(f"[OK] Report generated for {uid}. Credit score: {report['credit_score']}")
    except Exception as e:
        print(f"[ERROR] Failed to generate report for {uid}: {e}")
        return

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--users", required=True)
    parser.add_argument("--tx", required=True)
    parser.add_argument("--loans", required=True)
    parser.add_argument("--user-id", required=False)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    users, tx, loans = load_input(args.users, args.tx, args.loans)
    if args.all:
        for uid in users['user_id'].unique():
            run_for_user(uid, users, tx, loans)
    elif args.user_id:
        run_for_user(args.user_id, users, tx, loans)
    else:
        print("Provide --user-id <id> or --all")

if __name__ == "__main__":
    main()
