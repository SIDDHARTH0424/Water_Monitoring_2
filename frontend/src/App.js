import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';
import './App.css';
import WaterQualityDashboard from './components/WaterQualityDashboard';

function App() {
  const [sensorData, setSensorData] = useState(null);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Connect to the backend server
    const socket = io('http://localhost:3001');

    // Handle connection events
    socket.on('connect', () => {
      console.log('Connected to server');
      setConnected(true);
      setError(null);
    });

    socket.on('disconnect', () => {
      console.log('Disconnected from server');
      setConnected(false);
    });

    socket.on('connect_error', (err) => {
      console.error('Connection error:', err);
      setError('Failed to connect to the server. Make sure the backend is running.');
      setConnected(false);
    });

    // Listen for sensor data updates
    socket.on('sensorData', (data) => {
      console.log('Received sensor data:', data);
      setSensorData(data);
    });

    // Clean up on unmount
    return () => {
      socket.disconnect();
    };
  }, []);

  return (
    <div className="App">
      <header className="App-header">
        <h1>Water Quality Monitoring System</h1>
        <div className="connection-status">
          Status: {connected ? (
            <span className="connected">Connected</span>
          ) : (
            <span className="disconnected">Disconnected</span>
          )}
        </div>
      </header>

      <main>
        {error && (
          <div className="error-message">
            <p>{error}</p>
            <p>Please check that:</p>
            <ol>
              <li>The backend server is running</li>
              <li>The Arduino is connected and uploading data</li>
              <li>The correct serial port is configured</li>
            </ol>
          </div>
        )}

        {sensorData ? (
          <WaterQualityDashboard data={sensorData} />
        ) : (
          <div className="loading">
            <p>Waiting for sensor data...</p>
            <p>Make sure the Arduino is connected and running the water monitoring sketch.</p>
          </div>
        )}
      </main>

      <footer>
        <p>&copy; {new Date().getFullYear()} Water Quality Monitoring System</p>
      </footer>
    </div>
  );
}

export default App;