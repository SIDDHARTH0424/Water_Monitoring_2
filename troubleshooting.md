# WHO-Guided Water Quality Classification Dashboard - Troubleshooting Guide

This guide helps you diagnose and resolve common issues with your WHO-guided water quality classification dashboard.

## General Troubleshooting Steps

1. **Check Power Supply**: Ensure your Arduino has stable power.
2. **Check Connections**: Verify all sensors are properly connected according to the circuit diagram.
3. **Restart System**: Sometimes simply resetting the Arduino and servers can resolve issues.
4. **Serial Monitor**: Use the Arduino IDE's Serial Monitor to view raw output and debug messages.
5. **Check Server Logs**: Review logs from Node.js backend and Flask AI model server.
6. **Check MongoDB**: Ensure MongoDB service is running and accessible.
7. **Browser Console**: Check browser developer tools for frontend errors.

## Specific Issues

### Temperature Sensor Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Reading -127.0°C | Sensor disconnected | Check wiring connections |
| Erratic readings | Poor connection | Check for loose wires, ensure proper 4.7kΩ pullup resistor |
| Readings stuck at one value | Damaged sensor | Replace DS18B20 sensor |
| Readings too high/low | Incorrect calibration | Verify sensor is properly submerged |

### Turbidity Sensor Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Always reading 0 NTU | Sensor not submerged | Ensure sensor is properly submerged in water |
| Reading -1 NTU | Sensor disconnected | Check wiring connections |
| Erratic readings | Air bubbles | Remove air bubbles from sensor surface |
| Readings too high | Dirty sensor | Clean sensor lens carefully |
| Readings don't change | Incorrect calibration | Recalibrate using known samples |

### pH Sensor Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Reading always 7.0 | Sensor not submerged | Ensure sensor is properly submerged |
| Readings stuck at 0 or 14 | Damaged sensor | Replace pH sensor |
| Unstable readings | Electrical interference | Keep wires away from motors or high current lines |
| Inaccurate readings | Poor calibration | Recalibrate using fresh buffer solutions |
| Slow response | Dirty electrode | Clean electrode according to manufacturer instructions |

### Alarm Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| No alarm when expected | Incorrect threshold values | Check threshold definitions in code |
| Buzzer not working | Faulty connection | Check buzzer wiring |
| False alarms | Sensor calibration issues | Recalibrate sensors |

### Serial Output Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| No serial output | Communication issue | Check baud rate (9600) |
| Garbled JSON | Serial buffer overflow | Ensure receiving system can handle data rate |
| Missing data fields | Code error | Check for syntax errors in JSON formatting |

## Backend Server Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Server won't start | Missing dependencies | Run `npm install` |
| MongoDB connection error | MongoDB not running | Start MongoDB service |
| Serial port error | Wrong port or permission issue | Check port in `.env` file, try running as admin |
| Email alerts not sending | Incorrect credentials | Check email settings in `.env` file |

## AI Model Server Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Flask server won't start | Missing dependencies | Run `pip install -r requirements.txt` |
| Model prediction errors | Missing model files | Run `water_quality_model.py` to generate models |
| Port conflict | Port 5000 in use | Change port in `api.py` or close conflicting application |
| Forecast chart not generating | Missing matplotlib | Ensure matplotlib is installed |

## Frontend Dashboard Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Dashboard not loading | Backend not running | Start backend server |
| No real-time updates | Socket.io connection issue | Check network, firewall settings |
| WHO indicator not showing | Classification error | Check WHO standards implementation in backend |
| AI risk gauge empty | AI model server not running | Start Flask server |
| Prediction chart not loading | CORS issues | Check CORS settings in Flask API |

## Data Visualizer Issues

| Problem | Possible Causes | Solutions |
|---------|----------------|----------|
| Script won't start | Missing dependencies | Run `pip install pyserial matplotlib numpy` |
| No data displayed | Wrong COM port | Specify correct port with `-p` parameter |
| Connection error | Arduino not connected | Check USB connection |
| Script crashes | Invalid JSON data | Check Arduino output format |

## Advanced Troubleshooting

### Using a Multimeter

1. **Check Power**: Verify 5V across power and ground pins
2. **Check Sensor Outputs**: 
   - Temperature sensor should output a digital signal on data pin
   - Turbidity sensor should output 0-5V on analog pin
   - pH sensor should output 0-5V on analog pin

### Serial Debugging

Add these lines to your code for additional debugging:

```cpp
// Add at the beginning of loop()
Serial.println("DEBUG: Reading sensors...");

// Add after each sensor reading
Serial.print("DEBUG: Raw temperature reading: ");
Serial.println(tempSensor.getTempCByIndex(0));

Serial.print("DEBUG: Raw turbidity reading: ");
Serial.println(turbidityRaw);

Serial.print("DEBUG: Raw pH reading: ");
Serial.println(phRaw);
```

### Backend Debugging

Enable detailed logging in the Node.js backend:

```bash
# Windows
set DEBUG=water-quality:* && npm start

# Linux/Mac
DEBUG=water-quality:* npm start
```

### AI Model Debugging

Test the AI model API directly using curl or Postman:

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"temperature":25,"turbidity":2,"ph":7.2}'
```

### MongoDB Debugging

Check MongoDB connection and data:

```bash
# Connect to MongoDB shell
mongo

# Select database
use water_quality

# View stored records
db.waterqualities.find().sort({timestamp: -1}).limit(10)
```

## When to Seek Help

If you've tried the solutions above and still experience issues:

1. **Document the Problem**: Record exact symptoms and any error messages
2. **Take Photos**: Photograph your circuit setup
3. **Share Code**: Make sure you're using the latest version
4. **Seek Community Help**: Arduino forums or water quality monitoring communities

## Maintenance Tips

- **Regular Calibration**: Calibrate sensors monthly
- **Clean Sensors**: Rinse with distilled water after each use
- **Check Connections**: Periodically inspect for corrosion or loose wires
- **Update Code**: Check for improved versions of the monitoring software
- **Backup Data**: If logging data, ensure regular backups