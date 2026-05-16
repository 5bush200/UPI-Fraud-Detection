#!/usr/bin/env python
"""
Simple Enhanced Fraud Detection Model Training
Generates synthetic data without matplotlib dependency
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle

def generate_synthetic_data(n_samples=2000):
    """
    Generate synthetic transaction data for fraud detection
    """
    np.random.seed(42)

    # Split into normal and fraudulent transactions
    n_normal = n_samples // 2
    n_fraud = n_samples - n_normal

    print(f"Generating {n_normal} normal and {n_fraud} fraudulent transactions...")

    # Normal transactions
    normal_amounts = np.random.normal(500, 300, n_normal)
    normal_amounts = np.clip(normal_amounts, 10, 5000)

    normal_old_balances = np.random.normal(10000, 4000, n_normal)
    normal_old_balances = np.clip(normal_old_balances, 100, 50000)

    normal_qr_trust = np.random.beta(3, 1, n_normal)  # High trust
    normal_deviations = np.random.normal(0.05, 0.1, n_normal)
    normal_deviations = np.clip(normal_deviations, 0, 0.3)
    normal_suspicious = np.zeros(n_normal)

    # Fraudulent transactions
    fraud_amounts = np.random.normal(2500, 1500, n_fraud)
    fraud_amounts = np.clip(fraud_amounts, 100, 15000)

    fraud_old_balances = np.random.normal(8000, 3000, n_fraud)
    fraud_old_balances = np.clip(fraud_old_balances, 100, 30000)

    fraud_qr_trust = np.random.beta(1, 2, n_fraud)  # Low trust
    fraud_deviations = np.random.normal(0.4, 0.3, n_fraud)
    fraud_deviations = np.clip(fraud_deviations, 0.1, 1.0)
    fraud_suspicious = np.random.choice([0, 1], n_fraud, p=[0.2, 0.8])

    # Combine data
    amounts = np.concatenate([normal_amounts, fraud_amounts])
    old_balances = np.concatenate([normal_old_balances, fraud_old_balances])
    qr_trust_scores = np.concatenate([normal_qr_trust, fraud_qr_trust])
    amount_deviations = np.concatenate([normal_deviations, fraud_deviations])
    suspicious_ids = np.concatenate([normal_suspicious, fraud_suspicious])

    # Calculate new balances
    new_balances = old_balances - amounts
    new_balances = np.clip(new_balances, 0, 50000)

    # Target variable
    is_fraud = np.concatenate([np.zeros(n_normal), np.ones(n_fraud)])

    # Create DataFrame
    df = pd.DataFrame({
        'amount': amounts,
        'old_balance': old_balances,
        'new_balance': new_balances,
        'qr_trust_score': qr_trust_scores,
        'amount_deviation': amount_deviations,
        'is_suspicious_id': suspicious_ids,
        'is_fraud': is_fraud
    })

    return df

def train_model(df):
    """
    Train the fraud detection model
    """
    feature_cols = ['amount', 'old_balance', 'new_balance', 'qr_trust_score',
                   'amount_deviation', 'is_suspicious_id']
    X = df[feature_cols]
    y = df['is_fraud']

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Train model
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight='balanced'
    )

    model.fit(X_train, y_train)

    # Evaluate
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)

    print("\n🤖 Model Performance:")
    print(f"Training Accuracy: {train_score:.3f}")
    print(f"Testing Accuracy: {test_score:.3f}")

    # Detailed metrics
    y_pred = model.predict(X_test)
    print("\n📊 Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Normal', 'Fraud']))

    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\n🔍 Top Features by Importance:")
    for i, row in feature_importance.head().iterrows():
        print(f"{row['feature']}: {row['importance']:.3f}")

    return model

def main():
    print("🔄 Generating enhanced synthetic transaction data...")

    # Generate data
    df = generate_synthetic_data(2000)

    print(f"✅ Generated {len(df)} transactions")
    print(f"   Normal: {len(df[df['is_fraud'] == 0])}")
    print(f"   Fraud: {len(df[df['is_fraud'] == 1])}")

    # Show sample
    print("\n📊 Sample Data (first 5 rows):")
    print(df.head())

    # Train model
    print("\n🚀 Training fraud detection model...")
    model = train_model(df)

    # Save model
    print("\n💾 Saving model...")
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)

    # Save training data
    df.to_csv('training_data.csv', index=False)

    print("✅ Model saved as 'model.pkl'")
    print("✅ Training data saved as 'training_data.csv'")
    print("\n🎉 Enhanced model training complete!")
    print("You can now run: python app.py")

if __name__ == "__main__":
    main()