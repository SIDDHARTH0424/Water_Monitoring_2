import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './PredictionChart.css';

const PredictionChart = ({ forecastData }) => {
  const [loading, setLoading] = useState(false);
  
  // Format data for the chart if available
  const formatChartData = () => {
    if (!forecastData || !forecastData.steps) return [];
    
    return forecastData.steps.map((step, index) => ({
      step: step,
      temperature: forecastData.temperature[index],
      turbidity: forecastData.turbidity[index],
      ph: forecastData.ph[index]
    }));
  };
  
  const chartData = formatChartData();
  
  return (
    <div className="prediction-chart-container">
      <h3>Water Quality Forecast</h3>
      
      {loading ? (
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Generating forecast...</p>
        </div>
      ) : chartData.length > 0 ? (
        <div className="forecast-chart-container" style={{ width: '100%', height: 300 }}>
          <ResponsiveContainer>
            <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="step" label={{ value: 'Time Step', position: 'insideBottomRight', offset: -10 }} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="temperature" stroke="#ff5252" name="Temperature (°C)" dot={false} />
              <Line type="monotone" dataKey="turbidity" stroke="#2196f3" name="Turbidity (NTU)" dot={false} />
              <Line type="monotone" dataKey="ph" stroke="#4caf50" name="pH Level" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <div className="no-forecast-message">
          <p>No forecast data available. The AI model will generate predictions based on recent water quality trends.</p>
        </div>
      )}
      
      <div className="forecast-info">
        <h4>About This Forecast</h4>
        <p>This chart shows the predicted trends for temperature, turbidity, and pH over the next 24 time periods based on LSTM deep learning model analysis.</p>
        <div className="forecast-legend">
          <div className="legend-item">
            <div className="legend-color temperature"></div>
            <span>Temperature (°C)</span>
          </div>
          <div className="legend-item">
            <div className="legend-color turbidity"></div>
            <span>Turbidity (NTU)</span>
          </div>
          <div className="legend-item">
            <div className="legend-color ph"></div>
            <span>pH Level</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PredictionChart;