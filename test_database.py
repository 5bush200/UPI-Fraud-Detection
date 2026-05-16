# UPI Fraud Detection System - Database Test
import sqlite3
import os

DATABASE = 'fraud_detection.db'

def test_database():
    """Test database functionality"""
    try:
        # Create database connection
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                upi_id TEXT NOT NULL,
                amount REAL NOT NULL,
                old_balance REAL NOT NULL,
                new_balance REAL NOT NULL,
                qr_trust_score REAL,
                is_suspicious_id INTEGER,
                fraud_prediction INTEGER,
                fraud_probability REAL,
                risk_level TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS qr_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                qr_data TEXT,
                upi_id TEXT,
                payee_name TEXT,
                suggested_amount TEXT,
                trust_score REAL,
                is_suspicious INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fraud_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_transactions INTEGER DEFAULT 0,
                fraud_detected INTEGER DEFAULT 0,
                safe_transactions INTEGER DEFAULT 0,
                qr_scans INTEGER DEFAULT 0,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Insert initial stats
        cursor.execute('INSERT OR IGNORE INTO fraud_stats (id) VALUES (1)')

        # Test insert transaction
        cursor.execute('''
            INSERT INTO transactions
            (upi_id, amount, old_balance, new_balance, qr_trust_score, is_suspicious_id,
             fraud_prediction, fraud_probability, risk_level, ip_address, user_agent)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('test@upi', 100.0, 500.0, 400.0, 0.8, 0, 0, 0.2, 'Low Risk', '127.0.0.1', 'Test'))

        # Test insert QR scan
        cursor.execute('''
            INSERT INTO qr_scans
            (qr_data, upi_id, payee_name, suggested_amount, trust_score, is_suspicious, ip_address)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('upi://pay?pa=test@upi&pn=Test', 'test@upi', 'Test User', '100', 0.8, 0, '127.0.0.1'))

        # Update stats
        cursor.execute('UPDATE fraud_stats SET total_transactions = total_transactions + 1, safe_transactions = safe_transactions + 1, qr_scans = qr_scans + 1, last_updated = CURRENT_TIMESTAMP WHERE id = 1')

        conn.commit()

        # Test queries
        transactions = cursor.execute('SELECT * FROM transactions ORDER BY timestamp DESC LIMIT 5').fetchall()
        qr_scans = cursor.execute('SELECT * FROM qr_scans ORDER BY timestamp DESC LIMIT 5').fetchall()
        stats = cursor.execute('SELECT * FROM fraud_stats WHERE id = 1').fetchone()

        print("✅ Database test successful!")
        print(f"📊 Stats: {dict(stats)}")
        print(f"💳 Transactions: {len(transactions)} records")
        print(f"📱 QR Scans: {len(qr_scans)} records")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing UPI Fraud Detection Database...")
    test_database()