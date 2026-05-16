#!/usr/bin/env python3
"""
Generate QR codes for real-time fraud dataset transactions
Saves QR codes to the qr_codes directory for offline verification
"""

import csv
import json
import qrcode
import os
from pathlib import Path

# Configuration
DATASET_PATH = 'real_time_fraud_dataset.csv'
OUTPUT_DIR = 'qr_codes'
MAX_QRCODES = 50  # Limit to first 50 transactions for performance

def ensure_output_directory():
    """Create qr_codes directory if it doesn't exist"""
    Path(OUTPUT_DIR).mkdir(exist_ok=True)
    print(f"✓ QR codes directory ready: {OUTPUT_DIR}/")

def generate_qr_for_transaction(transaction_data, filename):
    """Generate a single QR code for a transaction"""
    try:
        # Create QR code
        qr = qrcode.QRCode(
            version=2,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=8,
            border=2,
        )
        qr.add_data(json.dumps(transaction_data, indent=2))
        qr.make(fit=True)
        
        # Save as image
        img = qr.make_image(fill_color="black", back_color="white")
        filepath = os.path.join(OUTPUT_DIR, filename)
        img.save(filepath)
        return True
    except Exception as e:
        print(f"  ✗ Error generating QR for {filename}: {e}")
        return False

def load_and_process_dataset():
    """Load dataset and generate QR codes"""
    try:
        with open(DATASET_PATH, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            transactions = list(reader)
        
        if not transactions:
            print("✗ Dataset is empty!")
            return 0
        
        print(f"📊 Loaded {len(transactions)} transactions from dataset")
        print(f"🔄 Generating QR codes for first {min(MAX_QRCODES, len(transactions))} transactions...\n")
        
        success_count = 0
        
        for idx, txn in enumerate(transactions[:MAX_QRCODES]):
            # Prepare data for QR code
            qr_data = {
                'Transaction_ID': txn.get('transaction_id', f'TXN{idx}'),
                'UPI_ID': txn.get('upi_id', 'N/A'),
                'Amount': f"₹{txn.get('amount', '0')}",
                'Payee': txn.get('payee_name', 'Unknown'),
                'Trust_Score': f"{float(txn.get('qr_trust_score', 0)) * 100:.1f}%",
                'Risk_Level': txn.get('risk_level', 'Unknown'),
                'Location': txn.get('location', 'N/A'),
                'Device': txn.get('device', 'N/A'),
                'Timestamp': txn.get('timestamp', 'N/A'),
                'Fraud_Risk': txn.get('fraud_prediction', '0')
            }
            
            # Generate filename
            txn_id = txn.get('transaction_id', f'TXN{idx}')
            filename = f"transaction_{txn_id.replace('/', '_')}.png"
            
            # Generate QR code
            if generate_qr_for_transaction(qr_data, filename):
                success_count += 1
                status = "✓"
                print(f"{status} {filename:40} | Amount: ₹{txn.get('amount', 'N/A'):8} | Risk: {qr_data['Risk_Level']}")
            else:
                print(f"✗ {filename:40} | Failed to generate")
        
        print(f"\n{'='*70}")
        print(f"✓ Successfully generated {success_count}/{min(MAX_QRCODES, len(transactions))} QR codes")
        print(f"📁 All QR codes saved to: {OUTPUT_DIR}/")
        print(f"{'='*70}\n")
        
        # Generate summary QR code
        print("📊 Generating summary analytics QR code...")
        
        # Calculate statistics
        fraud_count = sum(1 for t in transactions if t.get('fraud_prediction') == '1')
        safe_count = len(transactions) - fraud_count
        
        summary_data = {
            'Dataset_Analytics': {
                'Total_Transactions': len(transactions),
                'Fraud_Detected': fraud_count,
                'Safe_Transactions': safe_count,
                'Fraud_Rate': f"{(fraud_count/len(transactions)*100):.2f}%",
                'Average_Amount': f"₹{sum(float(t.get('amount', 0)) for t in transactions) / len(transactions):.2f}",
                'Average_Trust_Score': f"{(sum(float(t.get('qr_trust_score', 0)) for t in transactions) / len(transactions)) * 100:.1f}%",
                'Generated': 'PaySafe Nexus Analytics'
            }
        }
        
        qr_data_summary = qrcode.QRCode(version=3, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=2)
        qr_data_summary.add_data(json.dumps(summary_data, indent=2))
        qr_data_summary.make(fit=True)
        
        img_summary = qr_data_summary.make_image(fill_color="black", back_color="white")
        summary_filepath = os.path.join(OUTPUT_DIR, 'ANALYTICS_SUMMARY.png')
        img_summary.save(summary_filepath)
        
        print(f"✓ Summary QR code saved: {summary_filepath}\n")
        
        return success_count
        
    except FileNotFoundError:
        print(f"✗ Dataset file not found: {DATASET_PATH}")
        return 0
    except Exception as e:
        print(f"✗ Error processing dataset: {e}")
        return 0

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🔐 PaySafe Nexus - QR Code Generator for Real Data")
    print("="*70 + "\n")
    
    ensure_output_directory()
    generated = load_and_process_dataset()
    
    if generated > 0:
        print("✅ QR code generation completed successfully!")
        print(f"   Scan these QR codes in the Analytics portal to verify transaction data")
        print(f"   Location: {os.path.abspath(OUTPUT_DIR)}/")
    else:
        print("❌ No QR codes were generated")
    
    print("\n" + "="*70 + "\n")
