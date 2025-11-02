# Research Methodology

## 1. Dataset Description

### 1.1 Synthetic Data Generation

**Purpose**: To create a representative dataset covering diverse water quality scenarios.

**Method**: 
- Generated 2,000 synthetic samples using probability distributions based on WHO standards
- Temperature: Normal distributions centered at safe (20°C), moderate (5-35°C), and unsafe (0-45°C) ranges
- Turbidity: Gamma distributions for safe (mean ~1 NTU), moderate (~10 NTU), and unsafe (>15 NTU) ranges
- pH: Normal distributions for safe (7.5 ± 0.5), moderate (6.0-9.0), and unsafe (<5.5 or >9.5) ranges

**Class Distribution**:
- Safe: 60% (1,200 samples)
- Moderate Risk: 20% (400 samples)
- Unsafe/Hazard: 20% (400 samples)

**Labeling Criteria** (Based on WHO Standards):
- **Safe (0)**: Temperature 10-30°C, Turbidity ≤5 NTU, pH 6.5-8.5
- **Moderate (1)**: Temperature 5-35°C, Turbidity ≤10 NTU, pH 5.5-9.5
- **Unsafe (2)**: Outside moderate ranges

### 1.2 Data Preprocessing

1. **Feature Scaling**: StandardScaler (mean=0, std=1) applied to all features
2. **Data Splitting**: 80% training, 20% testing with stratified sampling
3. **Random Seed**: 42 (for reproducibility)

## 2. Model Architecture

### 2.1 Logistic Regression

**Hyperparameters**:
- Max iterations: 1000
- Solver: Default (lbfgs)
- Random state: 42
- Multi-class: 'ovr' (one-vs-rest)

**Purpose**: Baseline classifier with good interpretability

### 2.2 Random Forest

**Hyperparameters**:
- Number of estimators: 100
- Random state: 42
- Max depth: None (unlimited)
- Min samples split: 2
- Min samples leaf: 1
- Criterion: 'gini'

**Purpose**: Robust classification with feature importance analysis

### 2.3 LSTM Neural Network

**Architecture**:
- Input shape: (sequence_length=10, features=3)
- LSTM layer: 50 units, ReLU activation
- Dropout: 0.2
- Dense output: 3 units (for temperature, turbidity, pH prediction)

**Training Parameters**:
- Optimizer: Adam
- Learning rate: 0.001 (default)
- Batch size: 32
- Epochs: 50
- Loss function: Mean Squared Error (MSE)
- Validation split: 20%

**Purpose**: Time-series forecasting for predictive analytics

## 3. Evaluation Methodology

### 3.1 Metrics

**Classification Metrics**:
- Accuracy: Overall correctness
- Precision (weighted): Positive predictive value
- Recall (weighted): Sensitivity
- F1-Score (weighted): Harmonic mean of precision and recall
- ROC-AUC: Area under ROC curve (one-vs-rest for multi-class)
- Per-class metrics: Precision, Recall, F1 for each class

**Forecasting Metrics**:
- Mean Squared Error (MSE)
- Mean Absolute Error (MAE)

### 3.2 Validation Strategy

1. **Train-Test Split**: 80-20 split with stratification
2. **Cross-Validation**: 5-fold stratified cross-validation for robustness assessment
3. **Confusion Matrices**: Visual representation of classification performance
4. **ROC Curves**: Receiver Operating Characteristic curves for each class

### 3.3 Feature Importance Analysis

- Random Forest feature importance scores
- Visualization of parameter contributions to classification

## 4. Experimental Setup

### 4.1 Hardware

- **Arduino**: Uno/Nano with ATmega328P
- **Sensors**: 
  - DS18B20 (Temperature, 0.5°C accuracy)
  - SEN0189 (Turbidity, analog)
  - pH Sensor (analog, 0-14 range)

### 4.2 Software

- **Backend**: Node.js 18+, MongoDB
- **AI Server**: Python 3.8+, Flask
- **Frontend**: React 18+, Chart.js
- **ML Libraries**: scikit-learn, TensorFlow 2.20

### 4.3 Data Collection

- **Sampling Rate**: 2 seconds per reading
- **Serial Communication**: 9600 baud
- **Data Format**: JSON with timestamp

## 5. WHO Standards Implementation

### 5.1 Classification Logic

The system implements a three-tier classification system based on WHO guidelines:

**Safe Water**:
- Temperature: 10-30°C
- Turbidity: < 5 NTU
- pH: 6.5-8.5

**Moderate Risk**:
- Temperature: 5-10°C or 30-35°C
- Turbidity: 5-10 NTU
- pH: 5.5-6.5 or 8.5-9.5

**Unsafe/Hazard**:
- Any parameter outside moderate ranges
- Temperature < 5°C or > 35°C
- Turbidity > 10 NTU
- pH < 5.5 or > 9.5

### 5.2 Use Case Adaptation

The system adapts thresholds for different use cases:

- **Human Consumption**: Strictest standards (WHO guidelines)
- **Agricultural Use**: Relaxed turbidity (≤50 NTU), wider pH (5.5-8.5)
- **Industrial Use**: Widest acceptable ranges

## 6. Reproducibility

### 6.1 Random Seeds

- Random seed: 42 (NumPy, scikit-learn)
- TensorFlow random seed: Not explicitly set (may vary)

### 6.2 Environment

See `requirements_exact.txt` for precise package versions.

### 6.3 Data Generation

The synthetic data generation function uses fixed random seed (42) ensuring identical datasets across runs.

## 7. Limitations

1. **Synthetic Data**: Models trained on synthetic data may not generalize to all real-world scenarios
2. **Limited Sensors**: Only 3 parameters monitored (many water quality systems monitor 10+ parameters)
3. **Calibration**: Sensors require periodic calibration
4. **LSTM Forecasting**: Trained on simulated time-series, may not capture all temporal patterns
5. **No Validation Data**: No independent validation set from real-world sources

## 8. Future Validation

### 8.1 Real-World Testing Required

1. **Data Collection**: Minimum 30 days of continuous monitoring from real water sources
2. **Laboratory Validation**: Compare sensor readings with certified laboratory instruments
3. **Multiple Locations**: Test across different water sources (tap, river, lake, well)
4. **Environmental Factors**: Document ambient conditions affecting sensor performance

### 8.2 Comparative Evaluation

- Compare with existing water quality monitoring systems
- Benchmark against laboratory-grade instruments
- Evaluate against WHO-certified testing methods


