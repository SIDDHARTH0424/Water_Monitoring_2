from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import joblib
import os
# Try to import TensorFlow (optional)
try:
  from tensorflow.keras.models import load_model
  TENSORFLOW_AVAILABLE = True
except Exception:
  print("TensorFlow not available. LSTM forecasting disabled.")
  TENSORFLOW_AVAILABLE = False
import matplotlib.pyplot as plt
import base64
from io import BytesIO

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})  # Enable CORS for all routes with explicit configuration

# Load models
model_dir = 'models'

# Attempt to load scaler and RF model; avoid auto-training to prevent heavy deps
scaler = None
rf_model = None
RF_AVAILABLE = False
try:
  scaler = joblib.load(os.path.join(model_dir, 'scaler.pkl'))
  rf_model = joblib.load(os.path.join(model_dir, 'random_forest_model.pkl'))
  RF_AVAILABLE = True
except Exception as e:
  print(f"Warning: ML models not available ({e}). The API will use heuristic fallback.")

# Try to load LSTM model if TensorFlow available
if TENSORFLOW_AVAILABLE:
  try:
    lstm_model = load_model(os.path.join(model_dir, 'lstm_forecast_model.h5'))
    lstm_available = True
    print("LSTM model loaded successfully. Forecasting is enabled.")
  except Exception as e:
    print(f"LSTM model not available: {str(e)}. Forecasting will be disabled.")
    lstm_available = False
else:
  lstm_available = False

@app.route('/health', methods=['GET'])
def health_check():
  return jsonify({'status': 'ok', 'message': 'AI model API is running'})

@app.route('/predict', methods=['OPTIONS'])
def options_predict():
  response_headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type'
  }
  return '', 204, response_headers

@app.route('/predict', methods=['POST'])
def predict():
  try:
    data = request.get_json()
    
    # Extract features
    temperature = float(data.get('temperature', 0))
    turbidity = float(data.get('turbidity', 0))
    ph = float(data.get('ph', 0))
    
    # Add CORS headers
    response_headers = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type'
    }
    
    response = {}

    if RF_AVAILABLE and scaler is not None:
      # Create input array
      input_data = np.array([[temperature, turbidity, ph]])
      # Scale input
      input_scaled = scaler.transform(input_data)
      # Get predictions from Random Forest model
      rf_class = rf_model.predict(input_scaled)[0]
      # Get probability scores (risk score)
      rf_proba = rf_model.predict_proba(input_scaled)[0]
      # Calculate risk score (higher probability of unsafe classes = higher risk)
      # Weight: Safe=0, Moderate=0.5, Unsafe=1.0
      risk_score = rf_proba[0] * 0.0 + rf_proba[1] * 0.5 + rf_proba[2] * 1.0
      # Map class to label
      quality_labels = {0: "Safe", 1: "Risk", 2: "Hazard"}
      quality_label = quality_labels.get(int(rf_class), "Unknown")
      response = {
        'risk_score': float(risk_score),
        'quality_label': quality_label,
        'class_probabilities': {
          'Safe': float(rf_proba[0]),
          'Risk': float(rf_proba[1]),
          'Hazard': float(rf_proba[2])
        }
      }
    else:
      # Heuristic fallback when ML models are unavailable
      # Compute deviations based on WHO guidelines
      turbidity_dev = max(0.0, turbidity - 5.0) / 10.0
      ph_center = 7.5
      ph_dev = max(0.0, abs(ph - ph_center) - 1.0) / 3.0
      temp_dev = 0.0
      if temperature < 10:
        temp_dev = (10 - temperature) / 20.0
      elif temperature > 30:
        temp_dev = (temperature - 30) / 20.0
      # Aggregate risk score (clamped 0..1)
      risk_score = float(max(0.0, min(1.0, turbidity_dev + ph_dev + temp_dev)))
      if risk_score < 0.3:
        quality_label = "Safe"
      elif risk_score < 0.7:
        quality_label = "Risk"
      else:
        quality_label = "Hazard"
      response = {
        'risk_score': risk_score,
        'quality_label': quality_label,
        'class_probabilities': {
          'Safe': float(max(0.0, 1.0 - risk_score)),
          'Risk': float(max(0.0, min(1.0, 0.7 - abs(risk_score - 0.5)))) ,
          'Hazard': float(max(0.0, risk_score))
        },
        'note': 'Heuristic fallback used due to missing ML models.'
      }
    
    # Generate forecast if requested
    if data.get('generate_forecast', False):
      # Simple forecast data when LSTM is not available
      import random
      forecast_steps = 24
      response['forecast_data'] = {
        'steps': list(range(1, forecast_steps + 1)),
        'temperature': [round(temperature + random.uniform(-0.5, 0.5), 2) for _ in range(forecast_steps)],
        'turbidity': [round(max(0.1, turbidity + random.uniform(-0.2, 0.2)), 2) for _ in range(forecast_steps)],
        'ph': [round(ph + random.uniform(-0.1, 0.1), 2) for _ in range(forecast_steps)]
      }
    
    return jsonify(response), 200, response_headers
  
  except Exception as e:
    response_headers = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type'
    }
    return jsonify({'error': str(e)}), 500, response_headers


def generate_forecast(temperature, turbidity, ph):
  """Generate forecast chart based on current values"""
  if not lstm_available:
    return None
  
  # Create a sequence using the current values repeated
  seq_length = 10  # Must match the sequence length used in training
  current_values = scaler.transform([[temperature, turbidity, ph]])[0]
  start_seq = np.tile(current_values, (seq_length, 1))
  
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
  plt.grid(True)
  
  # Turbidity forecast
  plt.subplot(3, 1, 2)
  plt.plot(range(forecast_steps), forecast_original[:, 1])
  plt.title('Turbidity Forecast')
  plt.ylabel('Turbidity (NTU)')
  plt.grid(True)
  
  # pH forecast
  plt.subplot(3, 1, 3)
  plt.plot(range(forecast_steps), forecast_original[:, 2])
  plt.title('pH Forecast')
  plt.ylabel('pH')
  plt.grid(True)
  
  plt.tight_layout()
  
  # Save plot to a base64 string
  buffer = BytesIO()
  plt.savefig(buffer, format='png')
  buffer.seek(0)
  image_png = buffer.getvalue()
  buffer.close()
  plt.close()
  
  # Encode the image to base64 string
  encoded_image = base64.b64encode(image_png).decode('utf-8')
  
  return encoded_image

if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000, debug=True)