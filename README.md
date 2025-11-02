# WHO-Guided Water Quality Classification Dashboard

This project implements an IoT-based water quality monitoring system using Arduino with WHO standards classification and AI-powered predictions. The system monitors multiple water parameters including temperature, turbidity, and pH level, classifies water quality according to WHO guidelines, and provides predictive analytics.

## Hardware Components

- Arduino board (Uno, Nano, or similar)
- DS18B20 waterproof temperature sensor
- SEN0189 turbidity sensor
- pH sensor (analog)
- Buzzer for alarm
- 4.7kΩ resistor (for DS18B20)
- Jumper wires
- Breadboard
- Power supply

## Connections

| Component | Arduino Pin |
|-----------|-------------|
| DS18B20 Temperature Sensor | Digital Pin 2 (with 4.7kΩ pullup resistor) |
| SEN0189 Turbidity Sensor | Analog Pin A0 |
| pH Sensor | Analog Pin A1 |
| Buzzer | Digital Pin 8 |

## Features

- Real-time monitoring of water temperature (°C)
- Turbidity measurement (NTU - Nephelometric Turbidity Units)
- pH level measurement
- WHO-based water quality classification (Safe, Moderate, Unsafe)
- AI-powered risk assessment and forecasting
- Automatic alarm when parameters exceed safe thresholds
- Email alerts for abnormal water quality readings
- Historical data visualization and trend analysis
- Support for different use cases (human consumption, agriculture, industrial)
- MongoDB database for data storage
- Web dashboard for real-time visualization

## How to Run the Project

You can start all servers at once using the provided batch file:

```bash
./start_servers.bat
```

Or follow these steps to start each component separately:

### Step 1: Arduino Setup

1. Connect the sensors according to the circuit diagram
2. Open the Arduino IDE
3. Install required libraries:
   - OneWire
   - DallasTemperature
4. Upload the `water_monitoring_system.ino` sketch to your Arduino
5. Note the COM port your Arduino is connected to (e.g., COM3)

### Step 2: Backend Setup

1. Navigate to the backend directory:
   ```
   cd backend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Create a `.env` file with the following variables:
   ```
   MONGO_URI=mongodb://localhost:27017/water_quality
   EMAIL_USER=your-email@example.com
   EMAIL_PASS=your-email-password
   SERIAL_PORT=COM3  # Change to your Arduino port
   ```

4. Start the backend server:
   ```
   npm start
   ```

### Step 3: AI Model Setup

1. Navigate to the ai_model directory:
   ```
   cd ai_model
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Start the AI model server:
   ```
   python api.py
   ```

### Step 4: Frontend Setup

1. Navigate to the frontend directory:
   ```
   cd frontend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Start the frontend development server:
   ```
   npm start
   ```

4. Open your browser and navigate to:
   ```
   http://localhost:3000
   ```

## Dashboard Components

- **Parameter Display**: Shows current temperature, turbidity, and pH values
- **WHO Safety Indicator**: Color-coded classification based on WHO standards
- **AI Risk Gauge**: Displays risk score calculated by the AI model
- **Prediction Chart**: Shows forecasted trends for water quality parameters
- **Historical Charts**: Visualizes parameter trends over time
- **Alerts**: Notifications for abnormal water quality readings

## Documentation

For detailed information about the system architecture, WHO standards implementation, and AI models, see the [documentation.md](documentation.md) file.

## Troubleshooting

See the [troubleshooting.md](troubleshooting.md) file for common issues and solutions.

## Alternative: Using the Python Visualizer

If you prefer a simpler setup without the web dashboard, you can use the Python visualizer:

1. Install required Python packages:
   ```
   pip install pyserial matplotlib numpy
   ```

2. Run the visualizer (update the COM port if needed):
   ```
   python data_visualizer.py -p COM3
   ```

## Calibration

### Turbidity Sensor Calibration

The turbidity sensor requires calibration with known samples:

1. Place the sensor in clean water and note the raw ADC value (default: 750)
2. Place the sensor in water with known high turbidity or use a calibration solution and note the raw ADC value (default: 300)
3. Update the `RAW_CLEAR_WATER` and `RAW_DIRTY_WATER` constants in the code

### pH Sensor Calibration

The pH sensor requires two-point calibration:

1. Place the sensor in pH 7 buffer solution and note the voltage
2. Place the sensor in pH 4 buffer solution and note the voltage
3. Update the `PH_7_VOLTAGE` and `PH_4_VOLTAGE` constants in the code
4. Adjust `PH_CALIBRATION_SLOPE` and `PH_CALIBRATION_OFFSET` if needed

See `pH_sensor_calibration.md` for detailed calibration instructions.

## Thresholds

The system has the following default thresholds:

- Temperature: > 40°C triggers alarm
- Turbidity: > 1000 NTU triggers alarm
- pH: < 6.5 or > 8.5 triggers alarm

These thresholds can be adjusted in the code based on your specific requirements.

## Troubleshooting

If you encounter issues, please refer to the `troubleshooting.md` file for common problems and solutions.

## License

This project is open-source and available under the MIT License.