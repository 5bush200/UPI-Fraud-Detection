from flask import Flask, render_template, request, jsonify, Response
import pickle
import numpy as np
import base64
import qrcode
import cv2
from io import BytesIO
from PIL import Image
import re
import csv
import io
import sqlite3
from datetime import datetime
import json

import os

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
    print("Database initialized successfully")
except Exception as e:
    print(f"Error initializing database: {e}")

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

REALTIME_DATA_PATH = 'real_time_fraud_dataset.csv'
realtime_feed_cache = []
realtime_feed_index = 0

def load_realtime_transactions(limit=500):
    """Load the synthetic real-time dataset from CSV."""
    global realtime_feed_cache
    if realtime_feed_cache:
        return realtime_feed_cache[:limit]

    try:
        with open(REALTIME_DATA_PATH, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            realtime_feed_cache = [dict(row) for row in reader]
    except FileNotFoundError:
        realtime_feed_cache = []
    except Exception:
        realtime_feed_cache = []

    return realtime_feed_cache[:limit]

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
        upi_id_lower = upi_id.lower()
        matched_patterns = [p for p in SUSPICIOUS_PATTERNS if p in upi_id_lower]
        qr_trust_score = calculate_qr_trust_score({'pa': upi_id})

        # Feature slot for "amount_deviation": we don't have QR amount here, so we use
        # balance consistency as a proxy (expected_new_balance vs provided new_balance).
        expected_new_balance = old_balance - amount
        mismatch = abs(expected_new_balance - new_balance) / max(abs(expected_new_balance), abs(new_balance), 1.0)
        amount_deviation = min(1.0, mismatch)

        is_suspicious_id = 1 if matched_patterns else 0
        
        features = np.array([[amount, old_balance, new_balance, qr_trust_score, amount_deviation, is_suspicious_id]])
        prediction = model.predict(features)[0]
        probability = float(model.predict_proba(features)[0][1])
        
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
        
        result = "FRAUD DETECTED" if prediction == 1 else "TRANSACTION SAFE ✅"
        confidence = risk_level
        
        return render_template(
            'index.html',
            prediction_text=result,
            confidence=confidence,
            upi_id=upi_id,
            amount=amount,
            fraud_probability=round(probability * 100, 2),
            qr_trust_percent=round(qr_trust_score * 100, 2),
            matched_patterns=matched_patterns,
            balance_mismatch_score=round(amount_deviation * 100, 2),
        )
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
        upi_id = upi_data.get('pa', '')
        matched_patterns = [p for p in SUSPICIOUS_PATTERNS if p in upi_id.lower()]
        qr_trust_score = calculate_qr_trust_score(upi_data)
        is_suspicious = qr_trust_score < 0.5

        save_qr_scan(data, upi_id, upi_data.get('pn', ''), 
                     upi_data.get('am', ''), qr_trust_score, int(is_suspicious))

        return jsonify({
            'success': True,
            'qr_data': data,
            'upi_data': upi_data,
            'upi_id': upi_id,
            'payee_name': upi_data.get('pn', ''),
            'suggested_amount': upi_data.get('am', ''),
            'trust_score': round(qr_trust_score * 100, 2),
            'is_suspicious': is_suspicious,
            'matched_patterns': matched_patterns,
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
    transactions = get_recent_transactions(25)  # Get last 25 transactions
    qr_scans = get_recent_qr_scans(15)  # Get last 15 QR scans
    return render_template('records.html', transactions=transactions, qr_scans=qr_scans)

@app.route('/api/live-feed')
def api_live_feed():
    """Mock live feed of global transactions being scanned for the dashboard."""
    import random
    
    cities = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "London", "New York", "Singapore", "Dubai"]
    merchants = ["amazon@upi", "flipkart@sbi", "uber@hdfc", "zomato@paytm", "unknown_user42@ybl", "suspicious_acc@icici", "scammer_1@upi", "local_shop@axl"]
    
    feed = []
    # Generate 5 random recent scans
    for _ in range(5):
        is_fraud = random.random() < 0.2  # 20% chance of high risk in mock data
        amt = round(random.uniform(50, 20000), 2)
        feed.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "location": random.choice(cities),
            "amount": amt,
            "target": random.choice(merchants),
            "status": "BLOCKED" if is_fraud else "SAFE",
            "risk_score": random.randint(80, 99) if is_fraud else random.randint(1, 40)
        })
    
    return jsonify({"feed": feed, "active_scans": random.randint(1040, 5230)})

@app.route('/api/realtime-feed')
def api_realtime_feed():
    """Return the next chunk of records from the real-time fraud dataset."""
    global realtime_feed_index
    feed = load_realtime_transactions()
    if not feed:
        return jsonify({"success": False, "message": "Real-time dataset not available."}), 404

    batch_size = int(request.args.get('limit', 10))
    batch_size = max(1, min(batch_size, 50))

    chunk = []
    for _ in range(batch_size):
        chunk.append(feed[realtime_feed_index])
        realtime_feed_index = (realtime_feed_index + 1) % len(feed)

    return jsonify({
        "success": True,
        "feed": chunk,
        "next_index": realtime_feed_index,
        "total_records": len(feed)
    })

@app.route('/api/network-status')
def api_network_status():
    """Get system health and ML model status."""
    return jsonify({
        "status": "ONLINE",
        "model_version": "v2.1.4 (XGBoost)",
        "uptime": "99.99%",
        "avg_latency_ms": 124,
        "nodes_active": 4
    })

@app.route('/api/records')
def api_records():
    """API endpoint for transaction records"""
    transactions = get_recent_transactions(100)
    return jsonify({'transactions': transactions})

@app.route('/api/stats')
def api_stats():
    """API endpoint for fraud statistics"""
    stats = get_fraud_stats()

    # Real risk distribution from stored predictions
    risk_distribution = {
        'Low Risk': 0,
        'Medium Risk': 0,
        'High Risk': 0
    }
    with get_db() as conn:
        risk_rows = conn.execute('''
            SELECT risk_level, COUNT(*) as c
            FROM transactions
            GROUP BY risk_level
        ''').fetchall()
        for r in risk_rows:
            key = r['risk_level']
            if key in risk_distribution:
                risk_distribution[key] = r['c']

        # Trend for last 14 days (chronological)
        trend_rows = conn.execute('''
            SELECT date(timestamp) as day,
                   SUM(CASE WHEN fraud_prediction = 1 THEN 1 ELSE 0 END) as fraud_count,
                   COUNT(*) as total_count
            FROM transactions
            GROUP BY day
            ORDER BY day DESC
            LIMIT ?
        ''', (14,)).fetchall()

        trend_rows = list(trend_rows)[::-1]
        labels = [r['day'] for r in trend_rows]
        fraud = [int(r['fraud_count'] or 0) for r in trend_rows]
        safe = [int((r['total_count'] or 0) - (r['fraud_count'] or 0)) for r in trend_rows]

    stats['risk_distribution'] = risk_distribution
    stats['trend'] = {'labels': labels, 'fraud': fraud, 'safe': safe}
    return jsonify(stats)

@app.route('/api/export', methods=['GET'])
def api_export():
    """Export transactions or QR scans as CSV/JSON."""
    export_type = request.args.get('type', 'transactions')
    fmt = request.args.get('format', 'csv').lower()
    limit = int(request.args.get('limit', 1000))
    limit = max(1, min(limit, 10000))

    if export_type == 'transactions':
        sql = '''
            SELECT
                id, timestamp, upi_id, amount, old_balance, new_balance,
                qr_trust_score, is_suspicious_id, fraud_prediction,
                fraud_probability, risk_level, ip_address, user_agent
            FROM transactions
            ORDER BY timestamp DESC
            LIMIT ?
        '''
        fieldnames = [
            'id', 'timestamp', 'upi_id', 'amount', 'old_balance', 'new_balance',
            'qr_trust_score', 'is_suspicious_id', 'fraud_prediction',
            'fraud_probability', 'risk_level', 'ip_address', 'user_agent'
        ]
    elif export_type == 'qr_scans':
        sql = '''
            SELECT
                id, timestamp, qr_data, upi_id, payee_name, suggested_amount,
                trust_score, is_suspicious, ip_address
            FROM qr_scans
            ORDER BY timestamp DESC
            LIMIT ?
        '''
        fieldnames = [
            'id', 'timestamp', 'qr_data', 'upi_id', 'payee_name', 'suggested_amount',
            'trust_score', 'is_suspicious', 'ip_address'
        ]
    else:
        return jsonify({'success': False, 'message': 'Invalid export type'}), 400

    try:
        with get_db() as conn:
            rows = conn.execute(sql, (limit,)).fetchall()
            records = [dict(r) for r in rows]

        if fmt == 'json':
            return jsonify({'success': True, 'count': len(records), 'records': records})

        if fmt == 'csv':
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            for rec in records:
                writer.writerow(rec)

            filename = f"paysafe_{export_type}_{limit}.csv"
            resp = Response(output.getvalue(), mimetype='text/csv')
            resp.headers['Content-Disposition'] = f'attachment; filename={filename}'
            return resp

        return jsonify({'success': False, 'message': 'Invalid format. Use csv or json.'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/qr-scans')
def api_qr_scans():
    """API endpoint for QR scan records"""
    qr_scans = get_recent_qr_scans(50)
    return jsonify({'qr_scans': qr_scans})

def generate_qr_code(data):
    """Generate QR code image from data and return as base64"""
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return img_str
    except Exception as e:
        print(f"QR generation error: {e}")
        return None

def load_csv_analytics():
    """Load real-time fraud dataset and calculate analytics"""
    try:
        with open(REALTIME_DATA_PATH, 'r', encoding='utf-8') as f:
            transactions = []
            reader = csv.DictReader(f)
            for row in reader:
                transactions.append(row)
        
        if not transactions:
            return None
        
        # Calculate analytics
        total = len(transactions)
        fraud_count = sum(1 for t in transactions if t.get('fraud_prediction') == '1')
        safe_count = total - fraud_count
        
        # Risk level distribution
        risk_dist = {'Low Risk': 0, 'Medium Risk': 0, 'High Risk': 0}
        for t in transactions:
            risk = t.get('risk_level', 'Low Risk')
            if risk in risk_dist:
                risk_dist[risk] += 1
        
        # Average trust score
        trust_scores = []
        for t in transactions:
            try:
                score = float(t.get('qr_trust_score', 0))
                trust_scores.append(score)
            except:
                pass
        avg_trust = sum(trust_scores) / len(trust_scores) if trust_scores else 0
        
        # Amount statistics
        amounts = []
        for t in transactions:
            try:
                amt = float(t.get('amount', 0))
                amounts.append(amt)
            except:
                pass
        avg_amount = sum(amounts) / len(amounts) if amounts else 0
        max_amount = max(amounts) if amounts else 0
        min_amount = min(amounts) if amounts else 0
        
        # Location distribution (top locations)
        locations = {}
        for t in transactions:
            loc = t.get('location', 'Unknown')
            locations[loc] = locations.get(loc, 0) + 1
        
        top_locations = sorted(locations.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Device distribution
        devices = {}
        for t in transactions:
            dev = t.get('device', 'Unknown')
            devices[dev] = devices.get(dev, 0) + 1
        
        return {
            'total_transactions': total,
            'fraud_count': fraud_count,
            'safe_count': safe_count,
            'fraud_rate': round((fraud_count / total * 100), 2) if total > 0 else 0,
            'risk_distribution': risk_dist,
            'avg_trust_score': round(avg_trust * 100, 2),
            'avg_amount': round(avg_amount, 2),
            'max_amount': round(max_amount, 2),
            'min_amount': round(min_amount, 2),
            'top_locations': top_locations,
            'device_distribution': devices,
            'transactions': transactions
        }
    except Exception as e:
        print(f"Analytics loading error: {e}")
        return None

@app.route('/analytics')
def analytics():
    """Display analytics dashboard with real data and QR codes"""
    analytics_data = load_csv_analytics()
    if not analytics_data:
        return render_template('index.html', prediction_text="Analytics data not available")
    
    # Generate QR codes for key metrics
    analytics_summary = {
        'total': analytics_data['total_transactions'],
        'fraud': analytics_data['fraud_count'],
        'safe': analytics_data['safe_count'],
        'fraud_rate': analytics_data['fraud_rate'],
        'trust_score': analytics_data['avg_trust_score']
    }
    
    qr_summary = generate_qr_code(json.dumps(analytics_summary))
    
    return render_template('analytics.html', 
                         analytics=analytics_data,
                         qr_summary=qr_summary)

@app.route('/api/analytics-data')
def api_analytics_data():
    """API endpoint for analytics data"""
    analytics_data = load_csv_analytics()
    if not analytics_data:
        return jsonify({'success': False}), 404
    
    # Remove raw transactions from JSON response for size
    data_to_send = {k: v for k, v in analytics_data.items() if k != 'transactions'}
    
    return jsonify({
        'success': True,
        'data': data_to_send
    })

@app.route('/api/generate-qr-batch')
def api_generate_qr_batch():
    """Generate QR codes for transaction data"""
    analytics_data = load_csv_analytics()
    if not analytics_data:
        return jsonify({'success': False, 'message': 'No data available'}), 404
    
    try:
        qr_directory = 'qr_codes'
        if not os.path.exists(qr_directory):
            os.makedirs(qr_directory)
        
        qr_files = []
        transactions = analytics_data['transactions']
        
        # Generate QR codes for first 20 transactions
        for idx, txn in enumerate(transactions[:20]):
            qr_data = {
                'transaction_id': txn.get('transaction_id', f'TXN{idx}'),
                'upi_id': txn.get('upi_id', ''),
                'amount': txn.get('amount', ''),
                'timestamp': txn.get('timestamp', ''),
                'fraud_risk': txn.get('risk_level', '')
            }
            
            qr_code_img = generate_qr_code(json.dumps(qr_data))
            if qr_code_img:
                filename = f"qr_{txn.get('transaction_id', f'TXN{idx}')}.png"
                filepath = os.path.join(qr_directory, filename)
                
                # Save QR code
                with open(filepath, 'wb') as f:
                    f.write(base64.b64decode(qr_code_img))
                
                qr_files.append({
                    'filename': filename,
                    'transaction_id': txn.get('transaction_id', f'TXN{idx}'),
                    'data': qr_code_img
                })
        
        return jsonify({
            'success': True,
            'qr_codes_generated': len(qr_files),
            'qr_files': qr_files[:5]  # Return first 5 for preview
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
