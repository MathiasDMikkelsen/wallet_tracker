import sqlite3
import os

# 1. Define the path to your database file
DB_PATH = 'data/polymarket_wallets.db'

# 2. Create the data directory if it doesn't exist
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# 3. Connect to SQLite (this automatically creates the file)
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 4. Create a table to store the wallet profiles
cursor.execute('''
    CREATE TABLE IF NOT EXISTS wallet_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        wallet_address TEXT UNIQUE NOT NULL,
        first_seen_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        markets_won INTEGER DEFAULT 0,
        smart_money_score REAL DEFAULT 0.0
    )
''')

# 5. Create a table to store individual trades
cursor.execute('''
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        wallet_address TEXT NOT NULL,
        token_id TEXT NOT NULL,
        block_number INTEGER NOT NULL,
        FOREIGN KEY (wallet_address) REFERENCES wallet_profiles (wallet_address)
    )
''')

conn.commit()
conn.close()

print(f"Database successfully created at {DB_PATH}!")