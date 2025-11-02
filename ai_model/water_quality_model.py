import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM, Dropout
import joblib
import os

# Create directory for saving models and outputs
os.makedirs('models', exist_ok=True)
os.makedirs('outputs', exist_ok=True)

# Generate synthetic water quality data
def generate_synthetic_data(n_samples=1000):
    np.random.seed(42)
    
    # Generate temperature data (°C)
    temp_safe = np.random.normal(20, 3, int(n_samples * 0.6))  # Safe range centered around 20°C
    temp_moderate = np.random.normal(loc=np.concatenate([
        np.random.uniform(5, 10, int(n_samples * 0.1)),  # Below safe range
        np.random.uniform(30, 35, int(n_samples * 0.1))   # Above safe range
    ]))
    temp_unsafe = np.random.normal(loc=np.concatenate([
        np.random.uniform(0, 5, int(n_samples * 0.1)),   # Well below safe range
        np.random.uniform(35, 45, int(n_samples * 0.1))  # Well above safe range
    ]))
    
    # Generate turbidity data (NTU)
    turb_safe = np.random.gamma(1, 1, int(n_samples * 0.6))  # Safe range (0-5 NTU)
    turb_moderate = np.random.gamma(5, 2, int(n_samples * 0.2))  # Moderate range (5-15 NTU)
    turb_unsafe = np.random.gamma(15, 3, int(n_samples * 0.2))   # Unsafe range (>15 NTU)
    
    # Generate pH data
    ph_safe = np.random.normal(7.5, 0.5, int(n_samples * 0.6))  # Safe range (6.5-8.5)
    ph_moderate = np.concatenate([
        np.random.normal(6.0, 0.3, int(n_samples * 0.1)),  # Slightly acidic
        np.random.normal(9.0, 0.3, int(n_samples * 0.1))   # Slightly alkaline
    ])
    ph_unsafe = np.concatenate([
        np.random.normal(4.5, 0.5, int(n_samples * 0.1)),  # Very acidic
        np.random.normal(10.5, 0.5, int(n_samples * 0.1))  # Very alkaline
    ])
    
    # Combine data
    temperature = np.concatenate([temp_safe, temp_moderate, temp_unsafe])
    turbidity = np.concatenate([turb_safe, turb_moderate, turb_unsafe])
    ph = np.concatenate([ph_safe, ph_moderate, ph_unsafe])
    
    # Ensure pH is within realistic bounds (0-14)
    ph = np.clip(ph, 0, 14)
    
    # Ensure turbidity is positive
    turbidity = np.abs(turbidity)
    
    # Ensure temperature is realistic
    temperature = np.clip(temperature, 0, 50)
    
    # Create labels based on WHO standards
    labels = []
    for i in range(len(temperature)):
        if (temperature[i] >= 10 and temperature[i] <= 30 and 
            turbidity[i] <= 5 and 
            ph[i] >= 6.5 and ph[i] <= 8.5):
            labels.append(0)  # Safe
        elif (temperature[i] >= 5 and temperature[i] <= 35 and 
              turbidity[i] <= 10 and 
              ph[i] >= 5.5 and ph[i] <= 9.5):
            labels.append(1)  # Moderate risk
        else:
            labels.append(2)  # Unsafe/Hazard
    
    # Create DataFrame
    data = pd.DataFrame({
        'temperature': temperature,
        'turbidity': turbidity,
        'ph': ph,
        'water_class': labels
    })
    
    return data

# Generate data
df = generate_synthetic_data(2000)

# Display data summary
print("Data Summary:")
print(df.describe())
print("\nClass Distribution:")
print(df['water_class'].value_counts())

# Plot distributions
plt.figure(figsize=(15, 10))

# Temperature distribution by class
plt.subplot(3, 1, 1)
sns.boxplot(x='water_class', y='temperature', data=df)
plt.title('Temperature Distribution by Water Quality Class')
plt.ylabel('Temperature (°C)')
plt.xlabel('Water Class (0=Safe, 1=Moderate, 2=Unsafe)')

# Turbidity distribution by class
plt.subplot(3, 1, 2)
sns.boxplot(x='water_class', y='turbidity', data=df)
plt.title('Turbidity Distribution by Water Quality Class')
plt.ylabel('Turbidity (NTU)')
plt.xlabel('Water Class (0=Safe, 1=Moderate, 2=Unsafe)')

# pH distribution by class
plt.subplot(3, 1, 3)
sns.boxplot(x='water_class', y='ph', data=df)
plt.title('pH Distribution by Water Quality Class')
plt.ylabel('pH')
plt.xlabel('Water Class (0=Safe, 1=Moderate, 2=Unsafe)')

plt.tight_layout()
plt.savefig('outputs/parameter_distributions.png')

# Prepare data for modeling
X = df[['temperature', 'turbidity', 'ph']]
y = df['water_class']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Save scaler for future use
joblib.dump(scaler, 'models/scaler.pkl')

# 1. Logistic Regression Model
print("\nTraining Logistic Regression Model...")
log_reg = LogisticRegression(max_iter=1000, random_state=42)
log_reg.fit(X_train_scaled, y_train)

# Evaluate Logistic Regression
y_pred_lr = log_reg.predict(X_test_scaled)
print("Logistic Regression Accuracy:", accuracy_score(y_test, y_pred_lr))
print("\nClassification Report:")
print(classification_report(y_test, y_pred_lr))

# Save Logistic Regression model
joblib.dump(log_reg, 'models/logistic_regression_model.pkl')

# 2. Random Forest Model
print("\nTraining Random Forest Model...")
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train_scaled, y_train)

# Evaluate Random Forest
y_pred_rf = rf_model.predict(X_test_scaled)
print("Random Forest Accuracy:", accuracy_score(y_test, y_pred_rf))
print("\nClassification Report:")
print(classification_report(y_test, y_pred_rf))

# Feature importance
feature_importance = pd.DataFrame({
    'Feature': X.columns,
    'Importance': rf_model.feature_importances_
}).sort_values('Importance', ascending=False)

print("\nFeature Importance:")
print(feature_importance)

# Plot feature importance
plt.figure(figsize=(10, 6))
sns.barplot(x='Importance', y='Feature', data=feature_importance)
plt.title('Feature Importance for Water Quality Classification')
plt.tight_layout()
plt.savefig('outputs/feature_importance.png')

# Save Random Forest model
joblib.dump(rf_model, 'models/random_forest_model.pkl')

# 3. LSTM Model for Time Series Forecasting
print("\nPreparing data for LSTM model...")

# Create time series data (simulate time series from our synthetic data)
def create_sequences(data, seq_length):
    X_seq, y_seq = [], []
    for i in range(len(data) - seq_length):
        X_seq.append(data[i:i+seq_length])
        y_seq.append(data[i+seq_length])
    return np.array(X_seq), np.array(y_seq)

# Use a subset of data to simulate time series
time_series_data = X_train_scaled[:1000]
seq_length = 10  # Look back 10 time steps

X_lstm, y_lstm = create_sequences(time_series_data, seq_length)

# Split LSTM data
X_lstm_train, X_lstm_test, y_lstm_train, y_lstm_test = train_test_split(
    X_lstm, y_lstm, test_size=0.2, random_state=42
)

# Build LSTM model
print("Training LSTM Model...")
lstm_model = Sequential()
lstm_model.add(LSTM(50, activation='relu', input_shape=(X_lstm_train.shape[1], X_lstm_train.shape[2])))
lstm_model.add(Dropout(0.2))
lstm_model.add(Dense(3))  # 3 features: temperature, turbidity, pH

lstm_model.compile(optimizer='adam', loss='mse')

# Train LSTM model
history = lstm_model.fit(
    X_lstm_train, y_lstm_train,
    epochs=50,
    batch_size=32,
    validation_data=(X_lstm_test, y_lstm_test),
    verbose=1
)

# Plot LSTM training history
plt.figure(figsize=(10, 6))
plt.plot(history.history['loss'], label='Training Loss')
plt.plot(history.history['val_loss'], label='Validation Loss')
plt.title('LSTM Model Loss')
plt.ylabel('Loss')
plt.xlabel('Epoch')
plt.legend()
plt.savefig('outputs/lstm_training_history.png')

# Save LSTM model
lstm_model.save('models/lstm_forecast_model.h5')

# Generate forecast example
def generate_forecast_chart():
    # Use the last sequence from test data as starting point
    start_seq = X_lstm_test[0]
    forecast_steps = 24  # Forecast 24 steps ahead
    forecast = []
    
    current_seq = start_seq.copy()
    
    for _ in range(forecast_steps):
        # Reshape for LSTM input [samples, time steps, features]
        current_seq_reshaped = current_seq.reshape(1, seq_length, 3)
        
        # Predict next step
        next_step = lstm_model.predict(current_seq_reshaped)[0]
        
        # Add to forecast
        forecast.append(next_step)
        
        # Update sequence (remove first, add new prediction at end)
        current_seq = np.vstack([current_seq[1:], next_step])
    
    # Convert forecasted values back to original scale
    forecast_array = np.array(forecast)
    forecast_original = scaler.inverse_transform(forecast_array)
    
    # Plot forecast
    plt.figure(figsize=(15, 10))
    
    # Temperature forecast
    plt.subplot(3, 1, 1)
    plt.plot(range(forecast_steps), forecast_original[:, 0])
    plt.title('Temperature Forecast')
    plt.ylabel('Temperature (°C)')
    
    # Turbidity forecast
    plt.subplot(3, 1, 2)
    plt.plot(range(forecast_steps), forecast_original[:, 1])
    plt.title('Turbidity Forecast')
    plt.ylabel('Turbidity (NTU)')
    
    # pH forecast
    plt.subplot(3, 1, 3)
    plt.plot(range(forecast_steps), forecast_original[:, 2])
    plt.title('pH Forecast')
    plt.ylabel('pH')
    
    plt.tight_layout()
    plt.savefig('outputs/forecast_chart.png')
    
    return forecast_original

# Generate and save forecast chart
forecast_data = generate_forecast_chart()
print("\nForecast chart saved to outputs/forecast_chart.png")

# Create a function to predict water quality class and risk score
def predict_water_quality(temperature, turbidity, ph):
    # Create input array
    input_data = np.array([[temperature, turbidity, ph]])
    
    # Scale input
    input_scaled = scaler.transform(input_data)
    
    # Get predictions from both models
    rf_class = rf_model.predict(input_scaled)[0]
    
    # Get probability scores (risk score)
    rf_proba = rf_model.predict_proba(input_scaled)[0]
    
    # Calculate risk score (higher probability of unsafe classes = higher risk)
    # Weight: Safe=0, Moderate=0.5, Unsafe=1.0
    risk_score = rf_proba[0] * 0.0 + rf_proba[1] * 0.5 + rf_proba[2] * 1.0
    
    # Map class to label
    quality_labels = {0: "Safe", 1: "Risk", 2: "Hazard"}
    quality_label = quality_labels[rf_class]
    
    return {
        'risk_score': float(risk_score),
        'quality_label': quality_label,
        'class_probabilities': {
            'Safe': float(rf_proba[0]),
            'Risk': float(rf_proba[1]),
            'Hazard': float(rf_proba[2])
        }
    }

# Example prediction
sample_data = {
    'temperature': 25.0,
    'turbidity': 3.0,
    'ph': 7.2
}

print("\nSample Prediction:")
print(f"Input: Temperature={sample_data['temperature']}°C, Turbidity={sample_data['turbidity']} NTU, pH={sample_data['ph']}")
result = predict_water_quality(sample_data['temperature'], sample_data['turbidity'], sample_data['ph'])
print(f"Prediction: {result['quality_label']} (Risk Score: {result['risk_score']:.2f})")
print(f"Class Probabilities: {result['class_probabilities']}")

print("\nAll models trained and saved successfully!")