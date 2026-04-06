import sqlite3
import os

db_path = 'e:/dbms/backend/dex_aggregator.db'
tokens = ['ETH', 'WBTC', 'USDT', 'USDC', 'DOGE', 'LINK', 'UNI']

if not os.path.exists(db_path):
    print(f"Error: Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get existing pairs
cursor.execute('SELECT base_currency_code, quote_currency_code FROM Market_Pair')
existing = cursor.fetchall()
existing_set = {f"{b}/{q}" for b, q in existing}

import datetime

now = datetime.datetime.now()
added = 0
for b in tokens:
    for q in tokens:
        if b != q and f"{b}/{q}" not in existing_set:
            cursor.execute('''
                INSERT INTO Market_Pair (base_currency_code, quote_currency_code, pair_code, is_active, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (b, q, f"{b}/{q}", 1, now))
            added += 1

conn.commit()
conn.close()

print(f"Added {added} missing market pairs to the database. Total mesh is now complete.")
