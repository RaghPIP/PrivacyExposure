# Privacy Exposure Analysis - How to Run

## 🚀 Quick Start (From Scratch)

### Step 1: Setup Environment
```bash
# Navigate to project directory
cd /path/to/PrivacyExposure

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows
```

### Step 2: Install Dependencies
```bash
# Install core dependencies
pip install streamlit pandas plotly numpy requests

# Install additional dependencies
pip install blinker click toml tornado altair cachetools gitpython pillow protobuf tenacity
```

### Step 3: Run the Web Application
```bash
# Start the Streamlit web app
python -m streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
```

### Step 4: Access the Application
Open your browser and go to: `http://localhost:8501`

## 🔧 Alternative Running Methods

### Method 1: Basic Usage
```bash
# Run the main analysis
python run_analysis.py

# Run the main analysis script
python main_analysis.py
```

### 2. Custom Analysis
```python
from privacy_score.scoring import PrivacyScoreCalculator
from privacy_score.api_clients import APIClient
from privacy_score.ner_extractor import NERExtractor
from privacy_score.ml_model import MLModel

# Initialize
api_client = APIClient()
ner_extractor = NERExtractor()
ml_model = MLModel()
calculator = PrivacyScoreCalculator(api_client, ner_extractor, ml_model)

# Analyze an email
result = calculator.calculate_comprehensive_score("your.email@example.com")
print(f"Risk Level: {result['risk_level']}")
```

## 📊 What the System Does

### 1. **Check What Details Leaked** 🔍
- Identifies specific data types exposed in breaches
- Tracks timeline of when data was compromised
- Highlights sensitive information (SSN, credit cards, etc.)
- Analyzes personal data risk from text input

### 2. **Check Where Data Leaked** 🌍
- Categorizes breach sources (social media, financial, etc.)
- Calculates risk scores for each source
- Maps geographical distribution of breaches
- Identifies high-risk data sources

### 3. **Predict Future Leaks** 🔮
- Uses ML model to predict future breach risk
- Analyzes email patterns and breach history
- Provides confidence scores for predictions
- Suggests preventive measures

## 📈 Output Explained

```json
{
  "overall_score": 65,        // 0-100 (lower is better)
  "risk_level": "high",       // low/medium/high/critical
  "leaked_details": {...},    // What data was leaked
  "leak_locations": {...},    // Where leaks occurred
  "future_risk_prediction": {...}, // ML prediction
  "recommendations": [...]    // Action items
}
```

## 🛠️ File Structure

```
privacy_score/
├── api_clients.py     # Data breach API integration
├── ner_extractor.py   # Text analysis for PII
├── ml_model.py        # Future risk prediction
└── scoring.py         # Main analysis engine (SHORTENED!)
```

## ⚡ Performance Notes

- **Shorter scoring.py**: Reduced from ~400 lines to ~200 lines
- **Faster execution**: Simplified algorithms
- **Same functionality**: All three core features maintained
- **Better readability**: Cleaner, more focused code

## 🔧 Troubleshooting

If you get import errors:
```bash
export PYTHONPATH="${PYTHONPATH}:/Users/ragotmaragavendarnandagopal/Desktop/PrivacyExposure"
```

## 📝 Examples

### Check Single Email
```bash
python -c "
from privacy_score.scoring import PrivacyScoreCalculator
from privacy_score.api_clients import APIClient
from privacy_score.ner_extractor import NERExtractor

calculator = PrivacyScoreCalculator(APIClient(), NERExtractor())
result = calculator.calculate_comprehensive_score('test@gmail.com')
print('Score:', result['overall_score'])
"
```

### Analyze Personal Data
```python
personal_data = {
    "text": "My name is John Doe, SSN: 123-45-6789, phone: 555-1234"
}
result = calculator.calculate_comprehensive_score("john@email.com", personal_data)
```