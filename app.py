from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np
import base64
import cv2
from io import BytesIO
from PIL import Image
import re
import sqlite3
from datetime import datetime
import json

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Load trained model
try:
    with open('model.pkl', 'rb') as f:
        model = pickle.load(f)
    print(" ML Model loaded successfully")
except Exception as e:
    print(f" Error loading model: {e}")
    model = None

# Database setup
DATABASE = 'fraud_detection.db'

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database tables"""
    with get_db() as conn:
        conn.execute('''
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

        conn.execute('''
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

        conn.execute('''
            CREATE TABLE IF NOT EXISTS fraud_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_transactions INTEGER DEFAULT 0,
                fraud_detected INTEGER DEFAULT 0,
                safe_transactions INTEGER DEFAULT 0,
                qr_scans INTEGER DEFAULT 0,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Insert initial stats if not exists
        conn.execute('INSERT OR IGNORE INTO fraud_stats (id) VALUES (1)')

        conn.commit()

# Initialize database on startup
try:
    init_db()
    print("✅ Database initialized successfully")
except Exception as e:
    print(f"❌ Error initializing database: {e}")

def save_transaction(upi_id, amount, old_balance, new_balance, qr_trust_score, is_suspicious_id, fraud_prediction, fraud_probability, risk_level):
    """Save transaction to database"""
    try:
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')

        with get_db() as conn:
            conn.execute('''
                INSERT INTO transactions 
                (upi_id, amount, old_balance, new_balance, qr_trust_score, is_suspicious_id, 
                 fraud_prediction, fraud_probability, risk_level, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (upi_id, amount, old_balance, new_balance, qr_trust_score, is_suspicious_id,
                  fraud_prediction, fraud_probability, risk_level, ip_address, user_agent))

            # Update statistics
            if fraud_prediction == 1:
                conn.execute('UPDATE fraud_stats SET fraud_detected = fraud_detected + 1 WHERE id = 1')
            else:
                conn.execute('UPDATE fraud_stats SET safe_transactions = safe_transactions + 1 WHERE id = 1')

            conn.execute('UPDATE fraud_stats SET total_transactions = total_transactions + 1, last_updated = CURRENT_TIMESTAMP WHERE id = 1')
            conn.commit()

    except Exception as e:
        print(f"Database error: {e}")

def save_qr_scan(qr_data, upi_id, payee_name, suggested_amount, trust_score, is_suspicious):
    """Save QR scan to database"""
    try:
        ip_address = request.remote_addr

        with get_db() as conn:
            conn.execute('''
                INSERT INTO qr_scans 
                (qr_data, upi_id, payee_name, suggested_amount, trust_score, is_suspicious, ip_address)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (qr_data, upi_id, payee_name, suggested_amount, trust_score, is_suspicious, ip_address))

            conn.execute('UPDATE fraud_stats SET qr_scans = qr_scans + 1, last_updated = CURRENT_TIMESTAMP WHERE id = 1')
            conn.commit()

    except Exception as e:
        print(f"Database error: {e}")

def get_recent_transactions(limit=10):
    """Get recent transactions"""
    with get_db() as conn:
        rows = conn.execute('''
            SELECT * FROM transactions 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,)).fetchall()
        return [dict(row) for row in rows]

def get_fraud_stats():
    """Get fraud statistics"""
    with get_db() as conn:
        row = conn.execute('SELECT * FROM fraud_stats WHERE id = 1').fetchone()
        return dict(row) if row else {}

def get_recent_qr_scans(limit=10):
    """Get recent QR scans"""
    with get_db() as conn:
        rows = conn.execute('''
            SELECT * FROM qr_scans 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,)).fetchall()
        return [dict(row) for row in rows]

# UPI ID patterns and fraud indicators
SUSPICIOUS_PATTERNS = ['temp', 'test', 'xxx', 'admin', 'fraud', 'scam']
KNOWN_FRAUDSTERS = ['fraudster@upi', 'scammer@upi']

def parse_upi_qr(qr_text):
    """
    Parse UPI QR code data
    UPI QR Format: upi://pay?pa=RECEIVER_ID&pn=NAME&am=AMOUNT&tn=NOTE
    """
    try:
        upi_data = {}
        params = qr_text.split('?')[1] if '?' in qr_text else ''
        
        for param in params.split('&'):
            if '=' in param:
                key, value = param.split('=', 1)
                upi_data[key] = value
        
        return upi_data
    except:
        return {}

def calculate_qr_trust_score(upi_data):
    """
    Calculate trust score for UPI ID (0-1, higher = safer)
    """
    trust_score = 0.8  # Start with high trust
    
    upi_id = upi_data.get('pa', '').lower()
    
    # Check for suspicious patterns
    for pattern in SUSPICIOUS_PATTERNS:
        if pattern in upi_id:
            trust_score -= 0.3
    
    # Check for known fraudsters
    if upi_id in KNOWN_FRAUDSTERS:
        trust_score -= 0.5
    
    # Check UPI ID format validity
    if not re.match(r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9]+$', upi_id):
        trust_score -= 0.2
    
    return max(0, min(1, trust_score))  # Keep between 0-1

def detect_amount_deviation(amount, upi_data):
    """
    Detect if amount seems suspicious
    Returns deviation score (0-1, higher = more deviation)
    """
    try:
        qr_amount = float(upi_data.get('am', amount))
        deviation = abs(amount - qr_amount) / max(amount, qr_amount)
        return min(1, deviation)
    except:
        return 0

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Handle transaction form submission"""
    try:
        amount = float(request.form.get('amount', 0))
        old_balance = float(request.form.get('old_balance', 0))
        new_balance = float(request.form.get('new_balance', 0))
        upi_id = request.form.get('upi_id', '')
        
        # Calculate fraud indicators
        qr_trust_score = calculate_qr_trust_score({'pa': upi_id})
        amount_deviation = 0
        is_suspicious_id = 1 if any(pattern in upi_id.lower() for pattern in SUSPICIOUS_PATTERNS) else 0
        
        features = np.array([[amount, old_balance, new_balance, qr_trust_score, amount_deviation, is_suspicious_id]])
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0][1]
        
        # Determine risk level
        if probability > 0.8:
            risk_level = 'High Risk'
        elif probability > 0.5:
            risk_level = 'Medium Risk'
        else:
            risk_level = 'Low Risk'
        
        # Save transaction to database
        save_transaction(upi_id, amount, old_balance, new_balance, qr_trust_score,
                        is_suspicious_id, int(prediction), float(probability), risk_level)
        
        result = "FRAUD DETECTED " if prediction == 1 else "TRANSACTION SAFE ✅"
        confidence = risk_level
        
        return render_template('index.html', 
                             prediction_text=result,
                             confidence=confidence,
                             upi_id=upi_id,
                             amount=amount)
    except Exception as e:
        return render_template('index.html', prediction_text=f"Error: {str(e)}")

@app.route('/scan-qr', methods=['POST'])
def scan_qr():
    """
    Handle QR code image upload and detection
    Returns parsed UPI data
    """
    try:
        data = None

        # 1. JSON QR text directly (camera mode)
        if request.is_json:
            json_data = request.get_json()
            qr_text = json_data.get('qr_data', '')
            if qr_text:
                data = qr_text

        # 2. File upload mode
        if data is None:
            if 'qr_image' not in request.files:
                return jsonify({'success': False, 'message': 'No image provided'}), 400

            file = request.files['qr_image']
            if not file or file.filename == '':
                return jsonify({'success': False, 'message': 'No file selected'}), 400

            img = Image.open(file.stream).convert('RGB')
            img_np = np.array(img, dtype=np.uint8)
            img_cv = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
            detector = cv2.QRCodeDetector()
            data, points, _ = detector.detectAndDecode(img_cv)

        if not data:
            return jsonify({'success': False, 'message': 'QR code not detected. Ensure the image is clear or try camera scan.'}), 400

        upi_data = parse_upi_qr(data)
        qr_trust_score = calculate_qr_trust_score(upi_data)
        is_suspicious = qr_trust_score < 0.5

        save_qr_scan(data, upi_data.get('pa', ''), upi_data.get('pn', ''), 
                     upi_data.get('am', ''), qr_trust_score, int(is_suspicious))

        return jsonify({
            'success': True,
            'qr_data': data,
            'upi_data': upi_data,
            'upi_id': upi_data.get('pa', ''),
            'payee_name': upi_data.get('pn', ''),
            'suggested_amount': upi_data.get('am', ''),
            'trust_score': round(qr_trust_score * 100, 2),
            'is_suspicious': is_suspicious
        })

    except Exception as e:
        import traceback
        print(f"QR Scan Error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'success': False, 'message': f'Error processing QR: {str(e)}'}), 500

@app.route('/analyze-qr', methods=['POST'])
def analyze_qr():
    """
    Analyze UPI QR data for fraud without full transaction
    """
    try:
        data = request.json
        upi_id = data.get('upi_id', '')
        amount = float(data.get('amount', 0))
        user_balance = float(data.get('balance', 0))
        
        # Calculate fraud scores
        qr_trust_score = calculate_qr_trust_score({'pa': upi_id})
        is_suspicious_id = 1 if any(pattern in upi_id.lower() for pattern in SUSPICIOUS_PATTERNS) else 0
        
        # Estimate based on features
        features = np.array([[amount, user_balance, user_balance - amount, qr_trust_score, 0, is_suspicious_id]])
        fraud_probability = model.predict_proba(features)[0][1]
        
        risk_level = "CRITICAL" if fraud_probability > 0.8 else \
                    "HIGH" if fraud_probability > 0.6 else \
                    "MEDIUM" if fraud_probability > 0.4 else \
                    "LOW"
        
        return jsonify({
            'success': True,
            'fraud_probability': round(fraud_probability * 100, 2),
            'risk_level': risk_level,
            'trust_score': round(qr_trust_score * 100, 2),
            'is_suspicious_id': bool(is_suspicious_id)
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/records')
def records():
    """Display transaction records"""
    transactions = get_recent_transactions(50)  # Get last 50 transactions
    qr_scans = get_recent_qr_scans(20)  # Get last 20 QR scans
    return render_template('records.html', transactions=transactions, qr_scans=qr_scans)

@app.route('/api/records')
def api_records():
    """API endpoint for transaction records"""
    transactions = get_recent_transactions(100)
    return jsonify({'transactions': transactions})

@app.route('/api/stats')
def api_stats():
    """API endpoint for fraud statistics"""
    stats = get_fraud_stats()
    return jsonify(stats)

@app.route('/api/qr-scans')
def api_qr_scans():
    """API endpoint for QR scan records"""
    qr_scans = get_recent_qr_scans(50)
    return jsonify({'qr_scans': qr_scans})

if __name__ == "__main__":
    app.run(debug=True)
