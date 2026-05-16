#!/usr/bin/env python
"""
Enhanced Fraud Detection Model Training with Synthetic Data Generation
This script generates realistic synthetic data for training the fraud detection model.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import pickle
import matplotlib.pyplot as plt
import seaborn as sns

def generate_synthetic_data(n_samples=5000):
    """
    Generate synthetic transaction data for fraud detection training
    """
    np.random.seed(42)

    # Split into normal and fraudulent transactions
    n_normal = n_samples // 2
    n_fraud = n_samples - n_normal

    # Normal transactions (legitimate)
    normal_amounts = np.random.normal(500, 300, n_normal)
    normal_amounts = np.clip(normal_amounts, 10, 5000)

    normal_old_balances = np.random.normal(10000, 4000, n_normal)
    normal_old_balances = np.clip(normal_old_balances, 100, 50000)

    normal_qr_trust = np.random.beta(3, 1, n_normal)  # High trust scores
    normal_deviations = np.random.normal(0.05, 0.1, n_normal)
    normal_deviations = np.clip(normal_deviations, 0, 0.3)
    normal_suspicious = np.zeros(n_normal)

    # Fraudulent transactions
    fraud_amounts = np.random.normal(2500, 1500, n_fraud)
    fraud_amounts = np.clip(fraud_amounts, 100, 15000)

    fraud_old_balances = np.random.normal(8000, 3000, n_fraud)
    fraud_old_balances = np.clip(fraud_old_balances, 100, 30000)

    fraud_qr_trust = np.random.beta(1, 2, n_fraud)  # Low trust scores
    fraud_deviations = np.random.normal(0.4, 0.3, n_fraud)
    fraud_deviations = np.clip(fraud_deviations, 0.1, 1.0)
    fraud_suspicious = np.random.choice([0, 1], n_fraud, p=[0.2, 0.8])

    # Combine all data
    amounts = np.concatenate([normal_amounts, fraud_amounts])
    old_balances = np.concatenate([normal_old_balances, fraud_old_balances])
    qr_trust_scores = np.concatenate([normal_qr_trust, fraud_qr_trust])
    amount_deviations = np.concatenate([normal_deviations, fraud_deviations])
    suspicious_ids = np.concatenate([normal_suspicious, fraud_suspicious])

    # Calculate new balances
    new_balances = old_balances - amounts
    new_balances = np.clip(new_balances, 0, 50000)

    # Create target variable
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
    Train and evaluate the fraud detection model
    """
    # Prepare features and target
    feature_cols = ['amount', 'old_balance', 'new_balance', 'qr_trust_score',
                   'amount_deviation', 'is_suspicious_id']
    X = df[feature_cols]
    y = df['is_fraud']

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Train model
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight='balanced'
    )

    model.fit(X_train, y_train)

    # Evaluate
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)

    print("Model Performance:")
    print(f"Training Accuracy: {train_score:.3f}")
    print(f"Testing Accuracy: {test_score:.3f}")

    # Detailed metrics
    y_pred = model.predict(X_test)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Normal', 'Fraud']))

    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\nFeature Importance:")
    print(feature_importance)

    return model, feature_importance

def main():
    """
    Main function to generate data and train model
    """
    print("🔄 Generating synthetic transaction data...")

    # Generate data
    df = generate_synthetic_data(5000)

    print(f"✅ Generated {len(df)} transactions")
    print(f"   Normal transactions: {len(df[df['is_fraud'] == 0])}")
    print(f"   Fraudulent transactions: {len(df[df['is_fraud'] == 1])}")

    # Display sample data
    print("\n📊 Sample Data:")
    print(df.head(10))

    # Train model
    print("\n🤖 Training fraud detection model...")
    model, feature_importance = train_model(df)

    # Save model
    print("\n💾 Saving model...")
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)

    print("✅ Model saved as 'model.pkl'")

    # Save training data for reference
    df.to_csv('training_data.csv', index=False)
    print("✅ Training data saved as 'training_data.csv'")

    print("\n🎉 Model training complete!")
    print("You can now run: python app.py")

if __name__ == "__main__":
    main()