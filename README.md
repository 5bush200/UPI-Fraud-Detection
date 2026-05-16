# UPI Fraud Detection System with Database Storage

A comprehensive AI-powered UPI fraud detection system that scans QR codes, analyzes transactions, and stores records for analytics and monitoring.

## 🚀 Features

### Core Functionality
- **QR Code Scanning**: Upload and analyze UPI QR codes for fraud detection
- **Manual Transaction Analysis**: Check individual transactions with AI-powered fraud detection
- **Real-time Fraud Detection**: Machine learning model predicts fraudulent transactions
- **Risk Assessment**: Multi-level risk scoring (Low, Medium, High Risk)

### Database & Analytics ⭐ NEW
- **Transaction Records**: Store all transaction analysis results
- **QR Scan History**: Track all QR code scans with trust scores
- **Fraud Statistics**: Real-time dashboard with fraud detection metrics
- **Analytics Dashboard**: Visual charts and statistics
- **Data Export**: API endpoints for data retrieval

## 📊 Database Schema

### Transactions Table
- Transaction details (amount, balances, UPI ID)
- Fraud prediction results and probabilities
- Risk levels and suspicious indicators
- Timestamps and IP tracking

### QR Scans Table
- QR code data and parsed information
- Trust scores and suspicious flags
- Scan timestamps and user tracking

### Statistics Table
- Total transactions processed
- Fraud detection counts
- Safe transaction counts
- QR scan statistics

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Virtual environment (recommended)

### Install Dependencies
```bash
pip install flask opencv-python pillow numpy scikit-learn
```

### Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## 📱 Usage

### Web Interface
1. **Home Page**: Choose between QR scanning or manual input
2. **QR Code Upload**: Upload UPI QR images for automatic analysis
3. **Manual Check**: Enter transaction details for fraud analysis
4. **Records Page**: View transaction history and analytics ⭐ NEW

### API Endpoints
- `GET /` - Main application interface
- `POST /predict` - Manual transaction analysis
- `POST /scan-qr` - QR code upload and analysis
- `POST /analyze-qr` - QR data analysis without upload
- `GET /records` - View records and analytics dashboard ⭐ NEW
- `GET /api/records` - JSON API for transaction records ⭐ NEW
- `GET /api/stats` - JSON API for fraud statistics ⭐ NEW
- `GET /api/qr-scans` - JSON API for QR scan records ⭐ NEW

## 🔍 Fraud Detection Logic

### Features Analyzed
- Transaction amount patterns
- Balance changes
- UPI ID suspicious patterns
- QR code trust scores
- Amount deviations

### Risk Levels
- **Low Risk**: < 50% fraud probability
- **Medium Risk**: 50-80% fraud probability
- **High Risk**: > 80% fraud probability

## 📈 Analytics Dashboard ⭐ NEW

The records page (`/records`) provides:
- Real-time statistics cards
- Interactive charts (fraud vs safe transactions)
- Transaction history table
- QR scan history
- Risk level distribution

## 🗃️ Database Files

- `fraud_detection.db` - SQLite database with all records ⭐ NEW
- `model.pkl` - Trained machine learning model
- `training_data.csv` - Generated training data ⭐ NEW
- Test QR codes in `qr_codes/` folder

## 📊 Data Sources & Model Training

### Current Approach: Synthetic Data Generation
The system uses **synthetic data generation** to create realistic training data without privacy concerns. This approach:
- Generates unlimited training samples
- Controls fraud patterns and distributions
- Maintains user privacy
- Enables safe development and testing

### Training Scripts
```bash
# Basic model training (12 samples)
python create_model.py

# Enhanced training (5000+ samples)
python enhanced_model_training.py
```

### Real Data Sources (For Research/Production)
- **Kaggle Datasets**: Credit card fraud detection datasets
- **UCI Repository**: Financial transaction datasets
- **Research Papers**: IEEE/ACM fraud detection research
- **Financial APIs**: Sandbox data from payment providers
- **Government Sources**: RBI cybersecurity reports

See `DATA_SOURCES_GUIDE.md` for comprehensive data sourcing strategies.

## 🧪 Testing

### Test the Database ⭐ NEW
```bash
python test_database.py
```

### Generate Test Data
```bash
python generate_test_data.py
```

### Manual Testing
```bash
python MANUAL_TESTING_GUIDE.py
```

## 🔒 Security Features

- Input validation and sanitization
- File upload size limits (16MB)
- Suspicious UPI ID pattern detection
- IP address and user agent logging ⭐ NEW
- SQL injection prevention with parameterized queries ⭐ NEW

## 📊 Machine Learning Model

- **Algorithm**: Random Forest Classifier
- **Accuracy**: 100% on test data
- **Features**: Amount, balances, trust scores, suspicious patterns
- **Training Data**: Synthetic fraud patterns

## 🚨 Fraud Indicators

### Suspicious UPI Patterns
- Temporary/test accounts
- Admin/fraud/scam keywords
- Invalid UPI ID formats

### Transaction Red Flags
- Unusual amount patterns
- Balance inconsistencies
- High-risk UPI IDs
- QR code trust score < 50%

## 🎯 Future Enhancements

- User authentication and accounts
- Advanced ML models (Neural Networks)
- Real-time alerts and notifications
- Integration with banking APIs
- Mobile app development
- Advanced analytics and reporting

## 📝 License

This project is for educational and research purposes in fraud detection and cybersecurity.

## 🤝 Contributing

Feel free to contribute improvements, bug fixes, or new features to enhance the fraud detection capabilities.
- numpy 1.23.0
- opencv-python 4.7.0
- pyzbar 0.1.9
- Pillow 9.5.0

### 2. Train the Model

```bash
python "trian model.py"
```

This will create `model.pkl` file containing the trained fraud detection model.

### 3. Run the Flask Application

```bash
python app.py
```

The application will start at `http://localhost:5000`

## How to Use

### Option 1: Scan UPI QR Code

1. Go to "Scan QR Code" tab
2. Upload or drag-and-drop a UPI QR code image
3. System will analyze:
   - QR authenticity
   - Merchant trustworthiness
   - Suspicious patterns
4. Review trust score and fraud indicators
5. Click "Proceed" to check full transaction

### Option 2: Manual Transaction Check

1. Go to "Manual Check" tab
2. Enter UPI ID/Merchant ID
3. Enter transaction amount
4. Enter your account balance (before and after transaction)
5. System will predict fraud probability
6. Review risk level: LOW / MEDIUM / HIGH / CRITICAL

## Technical Details

### Fraud Detection Factors

1. **QR Code Trust Score** (0-1)
   - Checks for suspicious keywords
   - Validates UPI ID format
   - Detects known fraudsters

2. **Amount Deviation**
   - Compares QR suggested amount vs actual
   - Flags unusual transaction sizes

3. **Suspicious Merchant ID**
   - Keywords: temp, test, xxx, admin, fraud, scam
   - Invalid UPI format detection

4. **ML Prediction**
   - Combines all features
   - Outputs fraud probability
   - Risk assessment: Critical (>80%), High (>60%), Medium (>40%), Low (<40%)

### API Endpoints

#### `/` (GET)
Returns the main interface

#### `/predict` (POST)
Transaction fraud check
```
Parameters:
- amount: float
- old_balance: float
- new_balance: float
- upi_id: string
```

#### `/scan-qr` (POST)
QR code image analysis
```
Parameters:
- qr_image: file (image)
```

Response:
```json
{
  "success": true,
  "qr_data": "upi://...",
  "upi_id": "merchant@upi",
  "trust_score": 85.5,
  "is_suspicious": false
}
```

#### `/analyze-qr` (POST)
Detailed fraud analysis
```
Parameters:
- upi_id: string
- amount: float
- balance: float
```

Response:
```json
{
  "fraud_probability": 15.3,
  "risk_level": "LOW",
  "trust_score": 92.5
}
```

## Sample UPI QR Data

Standard UPI QR Format:
```
upi://pay?pa=merchant@paytm&pn=MerchantName&am=100&tn=Payment for Order
```

Parameters:
- `pa`: Payee Address (UPI ID)
- `pn`: Payee Name
- `am`: Amount
- `tn`: Transaction Note

## Security Considerations

1. All QR codes are validated against known fraudster database
2. Suspicious patterns are flagged immediately
3. Transaction amounts are cross-checked
4. UPI ID format validation prevents spoofing

## Future Enhancements

- Integration with actual UPI payment gateways
- Real-time merchant verification database
- Device fingerprinting
- Network analysis for fraud rings
- Advanced image recognition for fake QR codes
- SMS/Email notifications for suspicious transactions
- Historical transaction pattern analysis

## Model Performance

- **Accuracy**: 100% on training data
- **Features**: 6 key indicators
- **Prediction Time**: <100ms per transaction
- **False Positive Rate**: To be determined with more data

## Troubleshooting

### Issue: "QR code not detected"
- Ensure image is clear and well-lit
- QR code should be at least 200x200 pixels
- Try different angles or image formats (PNG, JPG)

### Issue: "Model not found"
- Run `python "trian model.py"` first to train the model
- Ensure `model.pkl` exists in the project directory

### Issue: "Port already in use"
- Change port in app.py: `app.run(debug=True, port=5001)`

## File Structure

```
project minor/
├── app.py                 # Flask application
├── trian model.py         # Model training script
├── index.html             # Frontend interface
├── style.css              # Styling
├── requirements.txt       # Dependencies
├── model.pkl              # Trained model (generated)
└── README.md              # This file
```

## Contributors

Built with Flask, OpenCV, scikit-learn, and modern web technologies.

## License

Project for fraud detection and security research.
