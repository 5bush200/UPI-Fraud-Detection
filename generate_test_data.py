"""
Generate fake UPI QR codes and fraudulent IDs for testing
"""
import qrcode
import os

# Create qr_codes directory if it doesn't exist
os.makedirs('qr_codes', exist_ok=True)

# Test cases: (description, upi_data, should_be_fraud)
test_cases = [
    # LEGITIMATE Transactions
    ("legitimate_paytm", "upi://pay?pa=merchant@paytm&pn=PizzaHut&am=500&tn=Food", False),
    ("legitimate_google", "upi://pay?pa=store@googleupi&pn=GooglePlay&am=1000&tn=App Purchase", False),
    ("legitimate_bank", "upi://pay?pa=shop@hdfc&pn=HDFCBank&am=2500&tn=Purchase", False),
    ("legitimate_airline", "upi://pay?pa=booking@indigo&pn=IndigoAirlines&am=5000&tn=Flight Booking", False),
    
    # FRAUDULENT Transactions
    ("fraud_admin", "upi://pay?pa=admin@paytm&pn=AdminAccess&am=10000&tn=Payment", True),
    ("fraud_test", "upi://pay?pa=test@bank&pn=TestUser&am=50000&tn=Test", True),
    ("fraud_temp", "upi://pay?pa=temp123@upi&pn=TempMerchant&am=15000&tn=Temporary", True),
    ("fraud_xxx", "upi://pay?pa=xxx@fraud&pn=XxxMerchant&am=25000&tn=Unknown", True),
    ("fraud_scam", "upi://pay?pa=scammer@upi&pn=ScamAlert&am=50000&tn=Scam", True),
    ("fraud_known", "upi://pay?pa=fraudster@upi&pn=KnownFraud&am=100000&tn=Fraud", True),
    ("fraud_suspicious_format", "upi://pay?pa=!@#$%^&pn=BadFormat&am=5000&tn=Bad", True),
    ("fraud_high_amount", "upi://pay?pa=merchant@upi&pn=HighAmount&am=500000&tn=HighRisk", True),
]

print("Generating Test UPI QR Codes...\n")

for name, upi_data, is_fraud in test_cases:
    try:
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(upi_data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save with descriptive name
        fraud_status = "FRAUD" if is_fraud else "SAFE"
        filename = f"qr_codes/{name}_{fraud_status}.png"
        img.save(filename)
        
        print(f"✅ Generated: {name}")
        print(f"   File: {filename}")
        print(f"   Type: {'FRAUDULENT' if is_fraud else 'LEGITIMATE'}")
        print(f"   Data: {upi_data}")
        print()
        
    except Exception as e:
        print(f"❌ Error generating {name}: {e}\n")

print("\n" + "="*80)
print("TEST UPI IDs FOR MANUAL TESTING")
print("="*80 + "\n")

# Fake UPI IDs for testing
upi_ids = {
    "LEGITIMATE": [
        "amazon@okhdfcbank",
        "flipkart@axisvisa",
        "walmart@ybl",
        "bigbasket@okaxis",
        "uber@upi",
        "zomato@paytm",
        "netflix@hdfc",
    ],
    "FRAUDULENT": [
        "admin@paytm",
        "test@bank",
        "temp@upi",
        "xxx@transaction",
        "fraud@scam",
        "fraudster@upi",
        "scammer@upi",
        "tempuser@test",
        "admin123@gateway",
        "testmerchant@upi",
    ]
}

print("LEGITIMATE TEST IDs (Should show LOW RISK):")
print("-" * 40)
for upi_id in upi_ids["LEGITIMATE"]:
    print(f"  • {upi_id}")

print("\n\nFRAUDULENT TEST IDs (Should show HIGH RISK/FRAUD):")
print("-" * 40)
for upi_id in upi_ids["FRAUDULENT"]:
    print(f"  • {upi_id}")

print("\n\n" + "="*80)
print("HOW TO TEST")
print("="*80)
print("""
1. Upload QR Codes:
   - Go to http://localhost:5000
   - Click "📱 Scan QR Code" tab
   - Upload any PNG file from qr_codes/ folder
   - System should detect and analyze the QR

2. Manual Testing with UPI IDs:
   - Go to "📝 Manual Check" tab
   - Copy any UPI ID from the lists above
   - Enter:
     * UPI ID: paste the fraudulent/legitimate ID
     * Amount: 1000 (or any amount)
     * Old Balance: 50000
     * New Balance: 49000
   - Click "Check Transaction"

3. Expected Results:
   - LEGITIMATE IDs → "TRANSACTION SAFE ✅"
   - FRAUDULENT IDs → "FRAUD DETECTED 🚨"
""")

print("\nTest data generated successfully! ✨")
