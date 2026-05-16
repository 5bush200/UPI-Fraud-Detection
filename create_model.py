#!/usr/bin/env python
import sys
sys.path.insert(0, '.')

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle
import numpy as np

# Enhanced dataset with UPI fraud indicators
data = {
    'amount': [100, 5000, 200, 10000, 150, 7000, 500, 50000, 1000, 3000, 2000, 15000],
    'old_balance': [1000, 20000, 1500, 30000, 1200, 25000, 5000, 100000, 10000, 8000, 5000, 50000],
    'new_balance': [900, 15000, 1300, 20000, 1050, 18000, 4500, 50000, 9000, 5000, 3000, 35000],
    'qr_trust_score': [0.9, 0.3, 0.95, 0.2, 0.92, 0.15, 0.85, 0.1, 0.88, 0.7, 0.6, 0.05],
    'amount_deviation': [0.1, 0.8, 0.05, 0.75, 0.08, 0.7, 0.2, 0.9, 0.15, 0.5, 0.6, 0.85],
    'is_suspicious_id': [0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1],
    'is_fraud': [0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1]
}

try:
    df = pd.DataFrame(data)
    X = df[['amount', 'old_balance', 'new_balance', 'qr_trust_score', 'amount_deviation', 'is_suspicious_id']]
    y = df['is_fraud']
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("Model trained and saved successfully!")
    print(f"Model accuracy: {model.score(X, y):.2f}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
