# Backend System - Complete Guide

## 📋 Overview

The backend is a **Node.js server** that connects Arduino sensors to a web dashboard. It receives sensor data, classifies water quality, stores it in a database, and sends real-time updates to the frontend.

---

## 🔧 Technology Stack

### Core Technologies
- **Node.js**: JavaScript runtime environment
- **Express.js**: Web framework for API routes
- **Socket.io**: Real-time bidirectional communication
- **MongoDB**: Database for storing sensor readings
- **Mongoose**: MongoDB object modeling
- **SerialPort**: Communication with Arduino
- **Nodemailer**: Email alerts for water quality issues

### Package Versions
```
express: ^4.18.2
socket.io: ^4.6.1
mongoose: ^7.0.3
serialport: ^10.5.0
nodemailer: ^6.9.1
cors: ^2.8.5
```

---

## 📁 File Structure

```
backend/
├── server.js           # Main backend server file
├── models/
│   └── WaterQuality.js # Database schema/model
└── package.json        # Dependencies and scripts
```

---

## 🏗️ Architecture

```
Arduino Sensors
    ↓ (Serial/USB)
Node.js Backend Server
    ├─→ MongoDB (Storage)
    ├─→ Socket.io (Real-time to Frontend)
    ├─→ Email Alerts (if unsafe)
    └─→ WHO Classification
```

---

## 📡 Main Components

### 1. **Express Server** (Lines 13-14)
- Creates HTTP server
- Handles API requests
- Serves on port 3001 (default)

### 2. **MongoDB Connection** (Lines 19-26)
- Connects to MongoDB database
- Database name: `water_quality`
- Stores all sensor readings with timestamps

### 3. **Serial Communication** (Lines 152-159)
- Connects to Arduino via USB/Serial port
- Default port: COM3 (Windows)
- Baud rate: 9600 (bits per second)

### 4. **WHO Classification** (Lines 84-140)
- Analyzes sensor readings
- Compares against WHO standards
- Returns: Safe, Moderate, or Unsafe

### 5. **Real-Time Updates** (Lines 227-239)
- Uses Socket.io for instant data transmission
- Pushes updates to connected frontend clients
- No page refresh needed

### 6. **Email Alerts** (Lines 37-66)
- Sends email when water is Moderate or Unsafe
- Uses Gmail SMTP service
- HTML formatted alert messages

---

## 🔄 Complete Workflow

### Step-by-Step Data Flow

1. **Arduino Sends Data**
   ```
   Every 2 seconds, Arduino sends JSON:
   {"temperature": 25.3, "ntu": 350, "ph": 7.2, ...}
   ```

2. **Serial Port Receives** (Lines 162-219)
   - SerialPort library reads data from COM port
   - ReadlineParser splits data by line breaks
   - Data arrives as string

3. **Parse JSON** (Line 169)
   - Converts string to JavaScript object
   - Validates data format

4. **Normalize Data** (Lines 172-175)
   - Maps `ntu` field to `turbidity` for classification
   - Ensures consistent field names

5. **Add Timestamp** (Line 178)
   - Adds current time in ISO format
   - Example: "2025-02-11T13:45:30.123Z"

6. **WHO Classification** (Line 181)
   - Calls `classifyWaterQuality()` function
   - Checks all three parameters
   - Returns status and reason

7. **Store in Database** (Lines 193-204)
   - Creates WaterQuality document
   - Saves to MongoDB
   - Includes all parameters + classification

8. **Send Email Alert** (Lines 206-209)
   - If status is Moderate or Unsafe
   - Sends formatted email with readings

9. **Broadcast to Frontend** (Line 212)
   - Emits 'sensorData' event via Socket.io
   - All connected dashboard clients receive update
   - Happens in <100ms

---

## 📊 WHO Standards Classification

### Standards Used (Lines 85-89)
```javascript
WHO_STANDARDS = {
  turbidity: { max: 5 },        // Max 5 NTU
  ph: { min: 6.5, max: 8.5 },  // Range 6.5-8.5
  temperature: { min: 10, max: 29 }  // Range 10-29°C
}
```

### Classification Logic (Lines 92-140)

**Safe Water** (Class 0):
- All parameters within WHO limits
- No issues detected

**Moderate Risk** (Class 1):
- One parameter slightly outside safe range
- Example: Turbidity at 6 NTU (just above 5)

**Unsafe/Hazard** (Class 2):
- Parameter significantly outside limits
- Example: pH at 4.0 (very acidic)
- Example: Turbidity > 10 NTU

### How It Works
1. Checks each parameter individually
2. If any parameter fails, `isSafe = false`
3. Determines severity (moderate vs unsafe)
4. Collects reasons for classification
5. Returns final status and explanation

---

## 💾 Database Schema

### WaterQuality Model (models/WaterQuality.js)

```javascript
{
  temperature: Number,      // Required: Temperature in °C
  turbidity: Number,        // Required: Turbidity in NTU
  ph: Number,               // Required: pH level (0-14)
  who_status: String,       // Required: "Safe" | "Moderate" | "Unsafe"
  reason: String,           // Optional: Explanation text
  timestamp: Date           // Auto: When data was recorded
}
```

### Example Document
```json
{
  "temperature": 25.3,
  "turbidity": 3.2,
  "ph": 7.1,
  "who_status": "Safe",
  "reason": "",
  "timestamp": "2025-02-11T13:45:30.123Z"
}
```

---

## 🌐 API Endpoints

### 1. Health Check
```
GET http://localhost:3001/
```
**Response:**
```json
{
  "status": "Water Monitoring Backend Running"
}
```

### 2. Latest Data
```
GET http://localhost:3001/api/data
```
**Response:**
```json
{
  "temperature": 25.3,
  "ntu": 350.2,
  "ph": 7.2,
  "timestamp": "2025-02-11T13:45:30.123Z",
  "who_status": "Safe",
  "reason": "",
  "alarm": false
}
```

---

## 🔌 Socket.io Events

### Server Emits (Sends to Frontend)
- **Event**: `sensorData`
- **Data**: Latest sensor readings with classification
- **Frequency**: Every 2 seconds (when new data arrives)

### Client Connection
- When frontend connects, receives latest data immediately
- Stays connected for continuous updates

---

## ⚙️ Configuration

### Environment Variables (Optional)
Create `.env` file in backend folder:
```env
PORT=3001                          # Server port
SERIAL_PORT=COM3                   # Arduino COM port
MONGO_URI=mongodb://localhost:27017/water_quality
EMAIL_USER=your-email@gmail.com    # Gmail for alerts
EMAIL_PASS=your-app-password       # Gmail app password
ALERT_EMAIL=recipient@example.com  # Alert recipient
```

### Default Values (in code)
- Port: 3001
- Serial Port: COM3
- MongoDB: localhost:27017/water_quality
- Baud Rate: 9600

---

## 🔄 Real-Time Data Flow

```
┌─────────────┐
│   Arduino   │ Reads sensors every 2 seconds
│  (Sensors)  │
└──────┬──────┘
       │ USB/Serial (9600 baud)
       │ JSON: {"temperature": 25.3, "ntu": 350, "ph": 7.2}
       ▼
┌─────────────────┐
│  Node.js Server │
│  server.js      │
├─────────────────┤
│ 1. Parse JSON   │
│ 2. Add timestamp│
│ 3. Classify WHO │
│ 4. Save MongoDB │
│ 5. Send email   │ (if unsafe)
│ 6. Socket.io    │
└──────┬──────────┘
       │
       ├──→ MongoDB (Stores all readings)
       │
       └──→ Socket.io ──→ Frontend Dashboard
            (Real-time updates)
```

---

## 🚨 Alert System

### When Alerts Trigger
- Water status is "Moderate" or "Unsafe"
- NOT triggered for "Safe" status

### Email Alert Contents
- Status (Moderate/Unsafe)
- Reason for classification
- Timestamp
- All sensor readings

### Alert Flow
```
Water Status = Moderate/Unsafe
    ↓
Check if email enabled
    ↓
Create HTML email
    ↓
Send via Gmail SMTP
    ↓
Log success/error
```

---

## 🛠️ Error Handling

### 1. Serial Port Errors
- Catches connection failures
- Logs error message
- Server continues running

### 2. JSON Parse Errors
- Invalid data from Arduino
- Logs raw data for debugging
- Skips corrupt readings

### 3. MongoDB Errors
- Connection failures logged
- Save failures logged
- Doesn't stop server

### 4. Email Errors
- SMTP failures logged
- Doesn't affect data flow
- Server continues normally

---

## 📝 Code Walkthrough

### Starting the Server (Lines 241-245)
```javascript
server.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Listening for serial data on ${SERIAL_PORT}`);
});
```

### Receiving Data (Lines 166-219)
```javascript
parser.on('data', (data) => {
  // 1. Parse JSON string to object
  const sensorData = JSON.parse(data);
  
  // 2. Normalize field names
  const normalizedData = {
    ...sensorData,
    turbidity: sensorData.ntu
  };
  
  // 3. Classify water quality
  const classification = classifyWaterQuality(normalizedData);
  
  // 4. Save to database
  const record = new WaterQuality({...});
  record.save();
  
  // 5. Send to frontend
  io.emit('sensorData', latestData);
});
```

### Classification Function (Lines 92-140)
```javascript
function classifyWaterQuality(data) {
  let isSafe = true;
  let reasons = [];
  
  // Check each parameter
  if (data.turbidity > 5) {
    isSafe = false;
    reasons.push("Turbidity too high");
  }
  
  // Similar checks for pH and temperature...
  
  // Return status
  return {
    who_status: isSafe ? "Safe" : "Unsafe",
    reason: reasons.join("; ")
  };
}
```

---

## 🎯 Key Features

1. **Real-Time**: Updates frontend instantly (<100ms)
2. **WHO Compliant**: Automatic classification based on international standards
3. **Persistent Storage**: All readings saved to MongoDB
4. **Alert System**: Email notifications for issues
5. **Error Resilient**: Continues working even if parts fail
6. **Scalable**: Can handle multiple clients simultaneously

---

## 📊 Performance

- **Latency**: <100ms from Arduino to Dashboard
- **Throughput**: 30 readings/minute (2-second intervals)
- **Concurrent Clients**: Multiple dashboards can connect
- **Database**: Handles thousands of readings efficiently

---

## 🔍 How to Debug

### Check Logs
- Console shows all data received
- Errors are logged with details
- MongoDB save confirmations visible

### Test Serial Connection
- Check COM port is correct
- Verify Arduino is sending data
- Use Arduino Serial Monitor to see raw data

### Test MongoDB
- Check MongoDB is running
- Verify connection string
- Check database for saved records

### Test Socket.io
- Open browser console on dashboard
- Look for connection messages
- Check if `sensorData` events received

---

## 💡 Summary

**What the Backend Does:**
1. Receives sensor data from Arduino
2. Classifies water quality (WHO standards)
3. Saves to database
4. Sends email alerts if needed
5. Pushes real-time updates to dashboard

**Key Technologies:**
- Node.js + Express (web server)
- Socket.io (real-time communication)
- MongoDB (data storage)
- SerialPort (Arduino communication)

**Result:**
A bridge between hardware sensors and web dashboard, with automatic classification and real-time updates.

