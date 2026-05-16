"""
MANUAL TRANSACTION TESTING GUIDE
Test the UPI Fraud Detection System without QR codes
"""

print("="*80)
print("FRAUD DETECTION SYSTEM - MANUAL TESTING GUIDE")
print("="*80)

# Test scenarios with exact values
test_scenarios = [
    {
        "name": "Test 1: LEGITIMATE - Amazon Purchase",
        "upi_id": "amazon@okhdfcbank",
        "amount": 1000,
        "old_balance": 50000,
        "new_balance": 49000,
        "expected": "TRANSACTION SAFE ✅",
        "reason": "Legitimate merchant ID, normal amount"
    },
    {
        "name": "Test 2: LEGITIMATE - Netflix Subscription",
        "upi_id": "netflix@hdfc",
        "amount": 599,
        "old_balance": 25000,
        "new_balance": 24401,
        "expected": "TRANSACTION SAFE ✅",
        "reason": "Known legitimate service"
    },
    {
        "name": "Test 3: LEGITIMATE - Uber Ride",
        "upi_id": "uber@upi",
        "amount": 485,
        "old_balance": 15000,
        "new_balance": 14515,
        "expected": "TRANSACTION SAFE ✅",
        "reason": "Major ride-sharing app"
    },
    {
        "name": "Test 4: FRAUDULENT - Admin Access",
        "upi_id": "admin@paytm",
        "amount": 10000,
        "old_balance": 50000,
        "new_balance": 40000,
        "expected": "FRAUD DETECTED 🚨",
        "reason": "Contains 'admin' keyword (suspicious)"
    },
    {
        "name": "Test 5: FRAUDULENT - Test Account",
        "upi_id": "test@bank",
        "amount": 5000,
        "old_balance": 30000,
        "new_balance": 25000,
        "expected": "FRAUD DETECTED 🚨",
        "reason": "Contains 'test' keyword (suspicious)"
    },
    {
        "name": "Test 6: FRAUDULENT - Temp Merchant",
        "upi_id": "temp123@upi",
        "amount": 15000,
        "old_balance": 100000,
        "new_balance": 85000,
        "expected": "FRAUD DETECTED 🚨",
        "reason": "Contains 'temp' keyword (temporary/fake)"
    },
    {
        "name": "Test 7: FRAUDULENT - xxx Merchant",
        "upi_id": "xxx@fraud",
        "amount": 25000,
        "old_balance": 75000,
        "new_balance": 50000,
        "expected": "FRAUD DETECTED 🚨",
        "reason": "Contains 'xxx' keyword (suspicious pattern)"
    },
    {
        "name": "Test 8: FRAUDULENT - Known Scammer",
        "upi_id": "fraudster@upi",
        "amount": 50000,
        "old_balance": 200000,
        "new_balance": 150000,
        "expected": "FRAUD DETECTED 🚨",
        "reason": "Known fraudster in database"
    },
    {
        "name": "Test 9: FRAUDULENT - Scam Alert",
        "upi_id": "scammer@upi",
        "amount": 100000,
        "old_balance": 500000,
        "new_balance": 400000,
        "expected": "FRAUD DETECTED 🚨",
        "reason": "Known fraudster (scammer@upi in KNOWN_FRAUDSTERS list)"
    },
]

print("\n📋 STEP-BY-STEP TESTING INSTRUCTIONS:\n")
print("1. Open your browser and go to: http://localhost:5000")
print("2. Click on the '📝 Manual Check' tab")
print("3. Copy the values below and paste them into the form")
print("4. Click 'Check Transaction'")
print("5. Compare the actual result with expected result")
print("\n" + "="*80 + "\n")

for i, test in enumerate(test_scenarios, 1):
    print(f"\n{'='*80}")
    print(f"{test['name']}")
    print(f"{'='*80}")
    print(f"\nForm Values:")
    print(f"  UPI ID:              {test['upi_id']}")
    print(f"  Amount:              ₹{test['amount']}")
    print(f"  Old Balance:         ₹{test['old_balance']}")
    print(f"  New Balance:         ₹{test['new_balance']}")
    print(f"\nExpected Result:   {test['expected']}")
    print(f"Reason:            {test['reason']}")
    print()

print("\n" + "="*80)
print("QUICK COPY-PASTE GUIDE")
print("="*80)

for i, test in enumerate(test_scenarios, 1):
    print(f"\n[Test {i}] {test['name']}")
    print(f"UPI ID: {test['upi_id']}")
    print(f"Amount: {test['amount']}")
    print(f"Old Balance: {test['old_balance']}")
    print(f"New Balance: {test['new_balance']}")

print("\n" + "="*80)
print("TESTING CHECKLIST")
print("="*80)
print("""
□ Test 1: Amazon transaction (should PASS)
□ Test 2: Netflix transaction (should PASS)
□ Test 3: Uber transaction (should PASS)
□ Test 4: Admin payment (should FAIL)
□ Test 5: Test payment (should FAIL)
□ Test 6: Temp merchant (should FAIL)
□ Test 7: xxx merchant (should FAIL)
□ Test 8: Fraudster payment (should FAIL)
□ Test 9: Scammer payment (should FAIL)

Success Rate: If 3/3 legitimate pass and 6/6 fraudulent fail = 100% Accuracy!
""")

print("\n" + "="*80)
print("FRAUD DETECTION FACTORS")
print("="*80)
print("""
Your system detects fraud by checking:

1. Suspicious Keywords:
   - 'temp' → Temporary/Fake account
   - 'test' → Testing/Dev account
   - 'xxx' → Placeholder/Fake
   - 'admin' → Admin access (unusual for payment)
   - 'fraud' → Obvious fraud
   - 'scam' → Obvious scam

2. Known Fraudsters:
   - fraudster@upi
   - scammer@upi

3. UPI ID Format:
   - Must be like: word@provider
   - Invalid format = less trusted

4. Machine Learning Model:
   - Analyzes all factors together
   - Predictions based on training data
""")
