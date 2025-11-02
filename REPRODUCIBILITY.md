# Reproducibility Guide

This document provides step-by-step instructions to reproduce all experimental results and system functionality.

## 1. Environment Setup

### 1.1 Python Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install exact dependencies
cd ai_model
pip install -r requirements_exact.txt
```

**Python Version**: 3.8 or higher

### 1.2 Node.js Environment

```bash
# Install Node.js 18+ from nodejs.org

# Install backend dependencies
cd backend
npm install

# Install frontend dependencies
cd ../frontend
npm install
```

### 1.3 MongoDB

```bash
# Install MongoDB Community Edition
# Start MongoDB service:
mongod --dbpath /path/to/data
```

**Version**: MongoDB 6.0 or higher

## 2. Reproducing Model Training

### 2.1 Generate Synthetic Dataset

```bash
cd ai_model
python water_quality_model.py
```

**Expected Output**:
- Models saved to `models/` directory
- Visualization outputs in `outputs/` directory
- Console output showing training progress

**Random Seed**: 42 (hardcoded in script)

### 2.2 Run Comprehensive Evaluation

```bash
cd ai_model
python evaluate_models.py
```

**Expected Output**:
- `outputs/evaluation/evaluation_report.txt` - Detailed metrics
- `outputs/evaluation/confusion_matrix_*.png` - Confusion matrices
- `outputs/evaluation/roc_curves.png` - ROC curves
- `outputs/evaluation/metrics_comparison.png` - Comparison chart

**Expected Results** (approximate):
- Logistic Regression: ~87% accuracy
- Random Forest: ~93% accuracy
- LSTM MSE: ~0.15-0.25

## 3. Reproducing System Operation

### 3.1 Arduino Setup

1. **Hardware Connections**:
   - DS18B20 → Pin D2 (with 4.7kΩ pullup)
   - SEN0189 → Pin A0
   - pH Sensor → Pin A1
   - Buzzer → Pin D8

2. **Upload Code**:
   ```bash
   # Open water_monitoring_system.ino in Arduino IDE
   # Install libraries: OneWire, DallasTemperature
   # Upload to Arduino
   # Note COM port (e.g., COM3)
   ```

### 3.2 Backend Setup

```bash
cd backend

# Create .env file:
echo "MONGO_URI=mongodb://localhost:27017/water_quality" > .env
echo "SERIAL_PORT=COM3" >> .env  # Change to your port
echo "EMAIL_USER=your-email@example.com" >> .env
echo "EMAIL_PASS=your-password" >> .env

# Start server
npm start
```

**Expected Output**:
```
Server running on port 3001
Connected to MongoDB
Connected to serial port COM3
```

### 3.3 AI Model Service

```bash
cd ai_model
python api.py
```

**Expected Output**:
```
AI model API is running
* Running on http://0.0.0.0:5000
```

### 3.4 Frontend

```bash
cd frontend
npm start
```

**Expected Output**:
- Browser opens to http://localhost:3000
- Dashboard displays real-time data

## 4. Verification Steps

### 4.1 Model Verification

```python
# Test model loading and prediction
python -c "
import joblib
import numpy as np
scaler = joblib.load('ai_model/models/scaler.pkl')
rf = joblib.load('ai_model/models/random_forest_model.pkl')
test_data = np.array([[25.0, 3.0, 7.2]])
scaled = scaler.transform(test_data)
pred = rf.predict(scaled)
proba = rf.predict_proba(scaled)
print(f'Prediction: {pred[0]}')
print(f'Probabilities: {proba[0]}')
"
```

**Expected**: Prediction = 0 (Safe), probabilities show high confidence

### 4.2 API Verification

```bash
# Test AI API
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"temperature":25,"turbidity":3,"ph":7.2}'
```

**Expected Response**:
```json
{
  "risk_score": 0.05,
  "quality_label": "Safe",
  "class_probabilities": {
    "Safe": 0.95,
    "Risk": 0.04,
    "Hazard": 0.01
  }
}
```

### 4.3 Backend Verification

```bash
# Test backend API
curl http://localhost:3001/api/data
```

**Expected**: JSON object with latest sensor data

## 5. Data Collection Reproducibility

### 5.1 Synthetic Data Generation

The synthetic data generation uses fixed random seed (42), ensuring identical datasets across runs:

```python
import numpy as np
np.random.seed(42)
# Generate data...
```

### 5.2 Model Training Reproducibility

All models use `random_state=42`:
- Logistic Regression: `random_state=42`
- Random Forest: `random_state=42`
- Train-test split: `random_state=42`

### 5.3 Sensor Data

For reproducibility in sensor data collection:
- Use same sensors and calibration values
- Maintain consistent environmental conditions
- Document sampling rate (2 seconds)
- Record COM port and Arduino board type

## 6. Known Issues and Variations

### 6.1 TensorFlow Randomness

TensorFlow may produce slightly different results due to:
- CUDA/cuDNN non-deterministic operations
- Multi-threading randomness

**Solution**: Set TensorFlow seeds (not implemented in current version)

### 6.2 Sensor Variations

Different sensor units may produce slightly different readings:
- Calibrate each sensor individually
- Document calibration values

### 6.3 System Timing

Network latency may cause slight timing variations:
- Serial communication: ~2 second intervals
- Dashboard updates: Real-time via Socket.io

## 7. Expected File Structure

```
WATERMONITORING_F/
├── ai_model/
│   ├── models/
│   │   ├── logistic_regression_model.pkl
│   │   ├── random_forest_model.pkl
│   │   ├── lstm_forecast_model.h5
│   │   └── scaler.pkl
│   ├── outputs/
│   │   ├── evaluation/
│   │   │   ├── evaluation_report.txt
│   │   │   ├── confusion_matrix_*.png
│   │   │   ├── roc_curves.png
│   │   │   └── metrics_comparison.png
│   │   ├── feature_importance.png
│   │   ├── forecast_chart.png
│   │   └── lstm_training_history.png
│   ├── evaluate_models.py
│   ├── water_quality_model.py
│   └── api.py
├── backend/
│   ├── models/
│   │   └── WaterQuality.js
│   └── server.js
├── frontend/
│   └── src/
├── documentation.md
├── METHODOLOGY.md
├── RESEARCH_PAPER_TEMPLATE.md
└── REPRODUCIBILITY.md
```

## 8. Troubleshooting

### Issue: Models not found
**Solution**: Run `python water_quality_model.py` first to generate models

### Issue: Port already in use
**Solution**: Change ports in:
- Backend: `backend/server.js` (line 76)
- AI API: `ai_model/api.py` (line 226)
- Frontend: `frontend/package.json` (proxy setting)

### Issue: Serial port error
**Solution**: 
- Check COM port in Arduino IDE
- Update `SERIAL_PORT` in backend `.env` or `server.js`

### Issue: MongoDB connection failed
**Solution**: 
- Ensure MongoDB is running: `mongod`
- Check connection string in backend

## 9. Verification Checklist

- [ ] Python dependencies installed
- [ ] Node.js dependencies installed
- [ ] MongoDB running
- [ ] Models generated and saved
- [ ] Evaluation script produces results
- [ ] Arduino code uploaded
- [ ] Backend server running
- [ ] AI API server running
- [ ] Frontend dashboard accessible
- [ ] Real-time data flow working
- [ ] Predictions appearing in dashboard

## 10. Contact

For issues with reproduction, document:
1. Operating system and version
2. Python version (`python --version`)
3. Node.js version (`node --version`)
4. Error messages
5. Steps already completed


