const express = require('express');
const http = require('http');
const { SerialPort } = require('serialport');
const { ReadlineParser } = require('@serialport/parser-readline');
const cors = require('cors');
const socketIo = require('socket.io');
const mongoose = require('mongoose');
const nodemailer = require('nodemailer');

// Import models
const WaterQuality = require('./models/WaterQuality');

const app = express();
const server = http.createServer(app);

// Enable CORS
app.use(cors());

// Connect to MongoDB
const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/water_quality';
mongoose.connect(MONGO_URI, {
  useNewUrlParser: true,
  useUnifiedTopology: true
})
.then(() => console.log('Connected to MongoDB'))
.catch(err => console.error('MongoDB connection error:', err));

// Configure email transporter for alerts
const transporter = nodemailer.createTransport({
  service: 'gmail',
  auth: {
    user: process.env.EMAIL_USER || 'your-email@gmail.com',
    pass: process.env.EMAIL_PASS || 'your-app-password'
  }
});

// Function to send email alerts
async function sendAlert(data) {
  // Only send alerts for Moderate or Unsafe water
  if (data.who_status === 'Safe') return;
  
  const mailOptions = {
    from: process.env.EMAIL_USER || 'your-email@gmail.com',
    to: process.env.ALERT_EMAIL || 'recipient@example.com',
    subject: `Water Quality Alert: ${data.who_status}`,
    html: `
      <h2>Water Quality Alert</h2>
      <p><strong>Status:</strong> ${data.who_status}</p>
      <p><strong>Reason:</strong> ${data.reason}</p>
      <p><strong>Timestamp:</strong> ${new Date(data.timestamp).toLocaleString()}</p>
      <h3>Readings:</h3>
      <ul>
        <li>Temperature: ${data.temperature}°C</li>
        <li>Turbidity: ${data.ntu || data.turbidity} NTU</li>
        <li>pH: ${data.ph}</li>
      </ul>
    `
  };
  
  try {
    await transporter.sendMail(mailOptions);
    console.log('Alert email sent successfully');
  } catch (error) {
    console.error('Error sending alert email:', error);
  }
}

// Create socket.io server with CORS configuration
const io = socketIo(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"]
  }
});

// Default port settings
const PORT = process.env.PORT || 3001;
const SERIAL_PORT = process.env.SERIAL_PORT || 'COM3';
const BAUD_RATE = 9600;

// Store the latest sensor data
let latestData = {};

// WHO water quality standards
const WHO_STANDARDS = {
  turbidity: { max: 5 }, // NTU
  ph: { min: 6.5, max: 8.5 },
  temperature: { min: 10, max: 29 } // °C (acceptable range for human consumption)
};

// Function to classify water quality based on WHO standards
function classifyWaterQuality(data) {
  let isSafe = true;
  let isModerate = false;
  let reasons = [];
  
  // Check turbidity
  if (data.turbidity > WHO_STANDARDS.turbidity.max) {
    isSafe = false;
    if (data.turbidity > WHO_STANDARDS.turbidity.max * 2) {
      reasons.push(`Turbidity (${data.turbidity} NTU) exceeds WHO safe limit of ${WHO_STANDARDS.turbidity.max} NTU`);
    } else {
      isModerate = true;
      reasons.push(`Turbidity (${data.turbidity} NTU) slightly exceeds WHO safe limit of ${WHO_STANDARDS.turbidity.max} NTU`);
    }
  }
  
  // Check pH
  if (data.ph < WHO_STANDARDS.ph.min || data.ph > WHO_STANDARDS.ph.max) {
    isSafe = false;
    if (data.ph < WHO_STANDARDS.ph.min - 1 || data.ph > WHO_STANDARDS.ph.max + 1) {
      reasons.push(`pH (${data.ph}) outside WHO safe range of ${WHO_STANDARDS.ph.min}-${WHO_STANDARDS.ph.max}`);
    } else {
      isModerate = true;
      reasons.push(`pH (${data.ph}) slightly outside WHO safe range of ${WHO_STANDARDS.ph.min}-${WHO_STANDARDS.ph.max}`);
    }
  }
  
  // Check temperature
  if (data.temperature < WHO_STANDARDS.temperature.min || data.temperature > WHO_STANDARDS.temperature.max) {
    isSafe = false;
    if (data.temperature < WHO_STANDARDS.temperature.min - 5 || data.temperature > WHO_STANDARDS.temperature.max + 5) {
      reasons.push(`Temperature (${data.temperature}°C) outside WHO acceptable range of ${WHO_STANDARDS.temperature.min}-${WHO_STANDARDS.temperature.max}°C`);
    } else {
      isModerate = true;
      reasons.push(`Temperature (${data.temperature}°C) slightly outside WHO acceptable range of ${WHO_STANDARDS.temperature.min}-${WHO_STANDARDS.temperature.max}°C`);
    }
  }
  
  // Determine status
  let status = "Safe";
  if (!isSafe) {
    status = isModerate ? "Moderate" : "Unsafe";
  }
  
  return {
    who_status: status,
    reason: reasons.join("; ")
  };
}

// Basic route for API health check
app.get('/', (req, res) => {
  res.json({ status: 'Water Monitoring Backend Running' });
});

// Route to get the latest sensor data
app.get('/api/data', (req, res) => {
  res.json(latestData);
});

// Initialize serial port connection
let serialPort;
try {
  serialPort = new SerialPort({ path: SERIAL_PORT, baudRate: BAUD_RATE });
  console.log(`Connected to serial port ${SERIAL_PORT}`);
} catch (error) {
  console.error(`Error connecting to serial port: ${error.message}`);
}

// Set up parser for incoming data
if (serialPort) {
  const parser = serialPort.pipe(new ReadlineParser({ delimiter: '\r\n' }));
  
  // Handle incoming data
  parser.on('data', (data) => {
    try {
      // Parse JSON data from Arduino
      const sensorData = JSON.parse(data);
      
      // Normalize field names: Arduino sends 'ntu' but classifyWaterQuality expects 'turbidity'
      const normalizedData = {
        ...sensorData,
        turbidity: sensorData.ntu !== undefined ? sensorData.ntu : sensorData.turbidity
      };
      
      // Add timestamp to the data
      const timestamp = new Date().toISOString();
      
      // Classify water quality based on WHO standards
      const whoClassification = classifyWaterQuality(normalizedData);
      
      latestData = {
        ...sensorData,
        timestamp: timestamp,
        who_status: whoClassification.who_status,
        reason: whoClassification.reason,
        // The alarm flag will be evaluated on the frontend based on the selected use case
        alarm: whoClassification.who_status !== "Safe"
      };
      
      // Save data to MongoDB (use ntu from sensorData, fallback to turbidity if ntu doesn't exist)
      const waterQualityRecord = new WaterQuality({
        temperature: sensorData.temperature,
        turbidity: sensorData.ntu !== undefined ? sensorData.ntu : sensorData.turbidity,
        ph: sensorData.ph,
        who_status: whoClassification.who_status,
        reason: whoClassification.reason,
        timestamp: timestamp
      });
      
      waterQualityRecord.save()
        .then(() => console.log('Data saved to MongoDB'))
        .catch(err => console.error('Error saving to MongoDB:', err));
      
      // Send email alert if water quality is not safe
      if (whoClassification.who_status !== 'Safe') {
        sendAlert(latestData);
      }
      
      // Emit data to all connected clients
      io.emit('sensorData', latestData);
      
      console.log('Data received:', latestData);
    } catch (error) {
      console.error('Error parsing data:', error.message);
      console.error('Raw data:', data);
    }
  });
  
  // Handle errors
  serialPort.on('error', (error) => {
    console.error(`Serial port error: ${error.message}`);
  });
}

// Socket.io connection handling
io.on('connection', (socket) => {
  console.log('New client connected');
  
  // Send the latest data to newly connected client
  if (Object.keys(latestData).length > 0) {
    socket.emit('sensorData', latestData);
  }
  
  socket.on('disconnect', () => {
    console.log('Client disconnected');
  });
});

// Start the server
server.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Listening for serial data on ${SERIAL_PORT} at ${BAUD_RATE} baud`);
});