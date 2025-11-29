# scripts/init_db_users.py
import sqlite3
import os
import hashlib

# Sample user data for database
users_data = [
    {
        "user_id": "ef7d54dc-a660-463e-bc43-820d07b213a9",
        "full_name": "Rahul Sharma",
        "aadhaar_number": "123456789012",
        "pan_number": "PANAB1234K",
        "password_hash": hashlib.sha256("password100".encode()).hexdigest(),
        "monthly_income": 75000,
        "email": "rahul.sharma@example.com",
        "phone": "9876573947"
    },
    {
        "user_id": "971874e0-0310-4864-bfa5-c78e79dc0da2",
        "full_name": "Preety Desai",
        "aadhaar_number": "234567890123",
        "pan_number": "PANCD2345T",
        "password_hash": hashlib.sha256("password101".encode()).hexdigest(),
        "monthly_income": 45000,
        "email": "preety.desai@example.com",
        "phone": "9876513651"
    },
    {
        "user_id": "18ad851e-ffed-40da-b564-92077f1abbb8",
        "full_name": "Amit Kumar",
        "aadhaar_number": "345678901234",
        "pan_number": "PANEF3456A",
        "password_hash": hashlib.sha256("password102".encode()).hexdigest(),
        "monthly_income": 35000,
        "email": "amit.kumar@example.com",
        "phone": "9876575000"
    },
    {
        "user_id": "4a18e8f4-b2e4-4742-ae7d-32fe52e52e98",
        "full_name": "Sunita Verma",
        "aadhaar_number": "456789012345",
        "pan_number": "PANGH4567O",
        "password_hash": hashlib.sha256("password103".encode()).hexdigest(),
        "monthly_income": 55000,
        "email": "sunita.verma@example.com",
        "phone": "9876510073"
    },
    {
        "user_id": "2163bc2d-eaaf-4238-8e07-649959198931",
        "full_name": "Vikash Singh",
        "aadhaar_number": "567890123456",
        "pan_number": "PANIJ5678D",
        "password_hash": hashlib.sha256("password104".encode()).hexdigest(),
        "monthly_income": 25000,
        "email": "vikash.singh@example.com",
        "phone": "9876539174"
    },
    {
        "user_id": "a1b2c3d4-e5f6-7890-g1h2-i3j4k5l6m7n8",
        "full_name": "Meera Patel",
        "aadhaar_number": "678901234567",
        "pan_number": "PANKL6789P",
        "password_hash": hashlib.sha256("password105".encode()).hexdigest(),
        "monthly_income": 65000,
        "email": "meera.patel@example.com",
        "phone": "9876512345"
    },
    {
        "user_id": "b2c3d4e5-f6g7-8901-h2i3-j4k5l6m7n8o9",
        "full_name": "Deepak Rao",
        "aadhaar_number": "789012345678",
        "pan_number": "PANMN7890Q",
        "password_hash": hashlib.sha256("password106".encode()).hexdigest(),
        "monthly_income": 85000,
        "email": "deepak.rao@example.com",
        "phone": "9876567890"
    }
]

# Connect to database
DB_PATH = "arthniti_batch.db"
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create users table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id TEXT PRIMARY KEY,
        full_name TEXT NOT NULL,
        aadhaar_number TEXT UNIQUE NOT NULL,
        pan_number TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        monthly_income REAL,
        email TEXT,
        phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

# Insert sample users
for user in users_data:
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO users 
            (user_id, full_name, aadhaar_number, pan_number, password_hash, monthly_income, email, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user["user_id"],
            user["full_name"],
            user["aadhaar_number"],
            user["pan_number"],
            user["password_hash"],
            user["monthly_income"],
            user["email"],
            user["phone"]
        ))
    except sqlite3.IntegrityError as e:
        print(f"Skipping user {user['full_name']}: {e}")

# Commit changes
conn.commit()

# Verify data
cursor.execute("SELECT full_name, aadhaar_number, pan_number FROM users")
rows = cursor.fetchall()
print("Users in database:")
for row in rows:
    print(f"  - {row[0]}: Aadhaar {row[1]}, PAN {row[2]}")

print(f"\nTotal users in database: {len(rows)}")

# Close connection
conn.close()

print("\nDatabase initialized with sample user data!")
print("\nSample login credentials:")
print("1. Aadhaar: 123456789012, PAN: PANAB1234K, Password: password100")
print("2. Aadhaar: 234567890123, PAN: PANCD2345T, Password: password101")
print("3. Aadhaar: 345678901234, PAN: PANEF3456A, Password: password102")