# Test MTS endpoint logic
from src.cli import load_input
from src.agents.mts_score import get_mts_score
import traceback

try:
    # Simulate what the API endpoint does
    USERS_CSV = "data/users.csv"
    TX_CSV = "data/transactions.csv"
    LOANS_CSV = "data/loans.csv"
    
    users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
    
    user_id = "ef7d54dc-a660-463e-bc43-820d07b213a9"
    
    # Find user
    user_row = users[users['user_id']==user_id]
    if user_row.empty:
        # If not found, try to find by user_number (u1, u2, etc.)
        if user_id.startswith('u'):
            try:
                user_num_str = user_id[1:]
                user_row = users[users['user_number']==user_num_str]
            except (ValueError, IndexError):
                pass
        else:
            try:
                user_num_str = user_id
                user_row = users[users['user_number']==user_num_str]
            except ValueError:
                pass
    if user_row.empty:
        print(f"User {user_id} not found.")
        exit(1)
    
    user_row = user_row.iloc[0]
    
    # Match transactions
    user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
    print(f"Found {len(user_txs)} transactions for user {user_id}")
    
    # Compute MTS score
    mts_out = get_mts_score(user_row, user_txs)
    print("MTS result:", mts_out)
    
except Exception as e:
    print("Error:", e)
    traceback.print_exc()