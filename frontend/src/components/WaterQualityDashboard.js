import React, { useState, useEffect } from 'react';
import { Line } from 'react-chartjs-2';
import axios from 'axios';
import WHOSafetyIndicator from './WHOSafetyIndicator';
import AIRiskGauge from './AIRiskGauge';
import PredictionChart from './PredictionChart';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import './WaterQualityDashboard.css';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

function WaterQualityDashboard({ data }) {
  // State for AI prediction data
  const [aiPrediction, setAiPrediction] = useState(null);
  const [forecastData, setForecastData] = useState(null);
  // State for historical data
  const [historyData, setHistoryData] = useState({
    timestamps: [],
    temperature: [],
    turbidity: [],
    ph: []
  });
  
  // State for selected use case
  const [useCase, setUseCase] = useState('human');
  
  // Define thresholds for different use cases
  const thresholds = {
    human: {
      temperature: { max: 29, unit: '°C', label: 'Safe for drinking: ≤ 29°C' },
      turbidity: { max: 5, unit: 'NTU', label: 'Safe for drinking: ≤ 5 NTU' },
      ph: { min: 6.5, max: 8.5, label: 'Safe for drinking: 6.5 - 8.5' }
    },
    agriculture: {
      temperature: { max: 35, unit: '°C', label: 'Safe for irrigation: ≤ 35°C' },
      turbidity: { max: 50, unit: 'NTU', label: 'Safe for irrigation: ≤ 50 NTU' },
      ph: { min: 5.5, max: 8.5, label: 'Safe for irrigation: 5.5 - 8.5' }
    },
    industrial: {
      temperature: { max: 45, unit: '°C', label: 'Safe for industrial: ≤ 45°C' },
      turbidity: { max: 100, unit: 'NTU', label: 'Safe for industrial: ≤ 100 NTU' },
      ph: { min: 6.0, max: 9.0, label: 'Safe for industrial: 6.0 - 9.0' }
    }
  };
  
  // ML model insights for abnormal readings by use case
  const mlInsights = {
    human: {
      temperature: {
        causes: [
          'Industrial discharge near water source',
          'Seasonal temperature variations',
          'Climate change effects on water bodies',
          'Shallow water source with high sun exposure'
        ],
        solutions: [
          'Install cooling systems before distribution',
          'Source water from deeper levels',
          'Implement thermal pollution controls',
          'Schedule collection during cooler periods'
        ]
      },
      turbidity: {
        causes: [
          'Recent rainfall causing soil erosion',
          'Construction activities near water source',
          'Algal blooms due to nutrient pollution',
          'Inadequate filtration systems'
        ],
        solutions: [
          'Enhance filtration and sedimentation processes',
          'Install multi-stage water treatment',
          'Implement coagulation and flocculation',
          'Regular maintenance of filtration systems'
        ]
      },
      ph: {
        causes: [
          'Acid rain affecting water source',
          'Mineral dissolution from surrounding rocks',
          'Chemical contamination from nearby facilities',
          'Biological activity altering water chemistry'
        ],
        solutions: [
          'Add pH adjustment chemicals (lime for acidity)',
          'Install pH neutralization systems',
          'Implement buffer solutions in treatment',
          'Regular monitoring and automated adjustment'
        ]
      }
    },
    agriculture: {
      temperature: {
        causes: [
          'Seasonal variations affecting water bodies',
          'Shallow water sources with high sun exposure',
          'Thermal pollution from nearby industries',
          'Climate change impacts on water temperature'
        ],
        solutions: [
          'Create shaded storage reservoirs',
          'Schedule irrigation during cooler periods',
          'Use drip irrigation to minimize heat impact',
          'Mix with cooler groundwater when available'
        ]
      },
      turbidity: {
        causes: [
          'Soil erosion from agricultural runoff',
          'Livestock access to water sources',
          'Algal growth due to fertilizer runoff',
          'Sediment disturbance in storage tanks'
        ],
        solutions: [
          'Implement settling ponds before irrigation',
          'Install basic filtration systems',
          'Use buffer strips to reduce runoff',
          'Practice contour farming to reduce erosion'
        ]
      },
      ph: {
        causes: [
          'Fertilizer runoff affecting water chemistry',
          'Natural soil composition in the watershed',
          'Decomposition of organic matter in water',
          'Mineral leaching from surrounding areas'
        ],
        solutions: [
          'Add soil amendments to irrigation water',
          'Select crops suitable for water pH',
          'Implement pH adjustment systems',
          'Use organic farming practices to reduce chemical runoff'
        ]
      }
    },
    industrial: {
      temperature: {
        causes: [
          'Heat exchange processes affecting water',
          'Inadequate cooling before discharge',
          'Machinery generating excess heat',
          'Recirculation of already used water'
        ],
        solutions: [
          'Implement industrial cooling towers',
          'Heat recovery systems to capture excess heat',
          'Scheduled maintenance of cooling systems',
          'Separate high-temperature process water'
        ]
      },
      turbidity: {
        causes: [
          'Inadequate settling in treatment systems',
          'Process residues contaminating water',
          'Corrosion in distribution systems',
          'Chemical reactions creating precipitates'
        ],
        solutions: [
          'Enhanced industrial filtration systems',
          'Chemical coagulation treatments',
          'Regular cleaning of distribution systems',
          'Process modification to reduce particulate generation'
        ]
      },
      ph: {
        causes: [
          'Chemical processes affecting water acidity',
          'Cleaning agents in wastewater',
          'Industrial byproducts altering pH',
          'Inadequate neutralization treatments'
        ],
        solutions: [
          'Automated pH adjustment systems',
          'Separate treatment for highly acidic/alkaline streams',
          'Buffer tanks to stabilize pH variations',
          'Process modifications to minimize pH-altering chemicals'
        ]
      }
    }
  };

  // Format timestamp for display
  const timestamp = data.timestamp ? new Date(data.timestamp).toLocaleString() : 'N/A';
  
  // Use actual pH reading from Arduino sensor only
  const phValue = data.ph;

  // Determine status classes based on selected use case thresholds
  const currentThresholds = thresholds[useCase];
  const temperatureAlarm = data.temperature > currentThresholds.temperature.max;
  const turbidityAlarm = data.ntu > currentThresholds.turbidity.max;
  const phAlarm = phValue !== undefined && phValue !== null && (phValue < currentThresholds.ph.min || phValue > currentThresholds.ph.max);
  
  // Set alarm classes
  const temperatureClass = temperatureAlarm ? 'parameter-alarm' : 'parameter-normal';
  const turbidityClass = turbidityAlarm ? 'parameter-alarm' : 'parameter-normal';
  const phClass = phAlarm ? 'parameter-alarm' : 'parameter-normal';
  
  // Calculate overall alarm state based on any parameter exceeding its threshold
  const alarmActive = temperatureAlarm || turbidityAlarm || phAlarm;
  
  // Function to get AI prediction from Python API
  const getAIPrediction = async (sensorData) => {
    try {
      // Only use actual pH reading from Arduino sensor
      if (sensorData.ph === undefined || sensorData.ph === null) {
        console.warn('pH reading not available from sensor');
        return;
      }
      
      const response = await axios.post('http://localhost:5000/predict', {
        temperature: sensorData.temperature,
        turbidity: sensorData.ntu,
        ph: sensorData.ph,
        generate_forecast: true
      });
      
      setAiPrediction(response.data);
      if (response.data.forecast_data) {
        setForecastData(response.data.forecast_data);
      }
    } catch (error) {
      console.error('Error getting AI prediction:', error);
    }
  };
  
  // Function to generate alert message for display (for use in button tooltip/display)
  const getAlertMessage = (sensorData) => {
    const currentPh = sensorData.ph;
    const messages = [];
    
    const currentThresholds = thresholds[useCase];
    const tempAlarm = sensorData.temperature > currentThresholds.temperature.max;
    const turbAlarm = sensorData.ntu > currentThresholds.turbidity.max;
    const phAlarm = currentPh !== undefined && currentPh !== null && 
                    (currentPh < currentThresholds.ph.min || currentPh > currentThresholds.ph.max);
    
    if (tempAlarm) {
      messages.push(`Temperature exceeds ${currentThresholds.temperature.max}°C`);
    }
    if (turbAlarm) {
      messages.push(`Turbidity exceeds ${currentThresholds.turbidity.max} NTU`);
    }
    if (phAlarm) {
      messages.push(`pH outside range ${currentThresholds.ph.min}-${currentThresholds.ph.max}`);
    }
    
    return messages.join(', ');
  };
  
  // Update history data when new data arrives
  useEffect(() => {
    if (data.timestamp) {
      setHistoryData(prev => {
        // Keep only the last 20 data points
        const timestamps = [...prev.timestamps, new Date(data.timestamp).toLocaleTimeString()].slice(-20);
        const temperature = [...prev.temperature, data.temperature].slice(-20);
        const turbidity = [...prev.turbidity, data.ntu].slice(-20);
        // Use actual pH reading from Arduino sensor only
        const ph = [...prev.ph, data.ph !== undefined && data.ph !== null ? data.ph : null].slice(-20);
        
        return { timestamps, temperature, turbidity, ph };
      });
      
      // Get AI prediction for the new data (only if pH reading is available)
      if (data.ph !== undefined && data.ph !== null) {
        getAIPrediction(data);
      }
    }
  }, [data]);
  
  // Chart options
  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
      duration: 500
    },
    scales: {
      y: {
        beginAtZero: false
      }
    },
    plugins: {
      legend: {
        position: 'top',
      },
    },
  };
  
  // Chart data
  const temperatureChartData = {
    labels: historyData.timestamps,
    datasets: [
      {
        label: 'Temperature (°C)',
        data: historyData.temperature,
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.5)',
        tension: 0.2
      },
    ],
  };
  
  const turbidityChartData = {
    labels: historyData.timestamps,
    datasets: [
      {
        label: 'Turbidity (NTU)',
        data: historyData.turbidity,
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.5)',
        tension: 0.2
      },
    ],
  };
  
  const phChartData = {
    labels: historyData.timestamps,
    datasets: [
      {
        label: 'pH Level',
        data: historyData.ph,
        borderColor: 'rgb(53, 162, 235)',
        backgroundColor: 'rgba(53, 162, 235, 0.5)',
        tension: 0.2
      },
    ],
  };
  
  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>Current Water Quality Parameters</h2>
        <div className="use-case-selector">
          <label htmlFor="use-case">Select Use Case:</label>
          <select 
            id="use-case" 
            value={useCase} 
            onChange={(e) => setUseCase(e.target.value)}
            className="use-case-dropdown"
          >
            <option value="human">Human Consumption</option>
            <option value="agriculture">Agricultural Use</option>
            <option value="industrial">Industrial Use</option>
          </select>
        </div>
        
        <button 
          className={`alarm-button ${alarmActive ? 'alarm-active-glow' : 'alarm-inactive'}`}
          title={alarmActive ? getAlertMessage(data) : 'All parameters within safe ranges'}
          onClick={() => {
            if (alarmActive) {
              // Optional: Show details or scroll to parameters when clicked
              console.log('Alert details:', getAlertMessage(data));
            }
          }}
        >
          {alarmActive ? '⚠️ ALERT' : '✓ Normal'}
        </button>
      </div>
      
      <div className="timestamp">Last updated: {timestamp}</div>
      
      <div className="parameters-grid">
        <div className={`parameter-card ${temperatureClass}`}>
          <h3>Temperature</h3>
          <div className="parameter-value">{data.temperature}°C</div>
          <div className="parameter-threshold">{currentThresholds.temperature.label}</div>
        </div>
        
        <div className={`parameter-card ${turbidityClass}`}>
          <h3>Turbidity</h3>
          <div className="parameter-value">{data.ntu} NTU</div>
          <div className="parameter-info">Raw: {data.turbidity_raw}</div>
          <div className="parameter-threshold">{currentThresholds.turbidity.label}</div>
        </div>
        
        <div className={`parameter-card ${phClass}`}>
          <h3>pH Level</h3>
          <div className="parameter-value">
            {phValue !== undefined && phValue !== null ? phValue.toFixed(2) : 'N/A'}
          </div>
          {phValue === undefined || phValue === null ? (
            <div className="parameter-info" style={{ color: '#f44336', marginTop: '10px' }}>
              Waiting for sensor reading...
            </div>
          ) : (
            <div className="parameter-threshold">{currentThresholds.ph.label}</div>
          )}
        </div>
      </div>
      
      <div className="charts-container">
        <div className="chart-wrapper">
          <h3>Temperature History</h3>
          <div className="chart">
            <Line options={chartOptions} data={temperatureChartData} />
          </div>
        </div>
        
        <div className="chart-wrapper">
          <h3>Turbidity History</h3>
          <div className="chart">
            <Line options={chartOptions} data={turbidityChartData} />
          </div>
        </div>
        
        <div className="chart-wrapper">
          <h3>pH Level History</h3>
          <div className="chart">
            <Line options={chartOptions} data={phChartData} />
          </div>
        </div>
      </div>
      
      {/* WHO Safety Indicator */}
      <div className="who-safety-section">
        <WHOSafetyIndicator 
          whoStatus={alarmActive ? 'Unsafe' : 'Safe'} 
          reason={alarmActive ? getAlertMessage(data) : `All parameters are within safe ranges for ${useCase === 'human' ? 'human consumption' : useCase === 'agriculture' ? 'agricultural use' : 'industrial use'}.`}
          thresholds={currentThresholds}
          useCase={useCase}
        />
      </div>
      
      {/* AI Risk Assessment */}
      <div className="ai-risk-section">
        {aiPrediction && (
          <AIRiskGauge 
            riskScore={aiPrediction.risk_score} 
            qualityLabel={aiPrediction.quality_label}
          />
        )}
      </div>
      
      {/* Prediction Chart */}
      <div className="prediction-chart-section">
        <PredictionChart forecastData={forecastData} />
      </div>
      
      <div className="additional-info">
        <h3>About the Parameters</h3>
        <div className="info-grid">
          <div className="info-card">
            <h4>Temperature</h4>
            <p>Water temperature affects dissolved oxygen levels, chemical processes, and aquatic life.</p>
          </div>
          
          <div className="info-card">
            <h4>Turbidity</h4>
            <p>Turbidity measures water clarity. High turbidity can indicate pollution, erosion, or high sediment levels.</p>
          </div>
          
          <div className="info-card">
            <h4>pH Level</h4>
            <p>pH indicates water acidity/alkalinity. Most aquatic organisms prefer pH between 6.5-8.5.</p>
          </div>
        </div>
      </div>
      
      <div className="ml-insights-section">
        <h3>ML Model Insights</h3>
        <p className="ml-description">Our machine learning model analyzes water quality parameters to identify potential causes of abnormalities and suggest solutions.</p>
        
        {(temperatureAlarm || turbidityAlarm || phAlarm) && (
          <div className="insights-grid">
            {temperatureAlarm && (
              <div className="insight-card">
                <h4>Temperature Abnormality</h4>
                <div className="insight-content">
                  <div className="causes">
                    <h5>Possible Causes:</h5>
                    <ul>
                      {mlInsights[useCase].temperature.causes.map((cause, index) => (
                        <li key={`temp-cause-${index}`}>{cause}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="solutions">
                    <h5>Recommended Solutions:</h5>
                    <ul>
                      {mlInsights[useCase].temperature.solutions.map((solution, index) => (
                        <li key={`temp-solution-${index}`}>{solution}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}
            
            {turbidityAlarm && (
              <div className="insight-card">
                <h4>Turbidity Abnormality</h4>
                <div className="insight-content">
                  <div className="causes">
                    <h5>Possible Causes:</h5>
                    <ul>
                      {mlInsights[useCase].turbidity.causes.map((cause, index) => (
                        <li key={`turb-cause-${index}`}>{cause}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="solutions">
                    <h5>Recommended Solutions:</h5>
                    <ul>
                      {mlInsights[useCase].turbidity.solutions.map((solution, index) => (
                        <li key={`turb-solution-${index}`}>{solution}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}
            
            {phAlarm && (
              <div className="insight-card">
                <h4>pH Level Abnormality</h4>
                <div className="insight-content">
                  <div className="causes">
                    <h5>Possible Causes:</h5>
                    <ul>
                      {mlInsights[useCase].ph.causes.map((cause, index) => (
                        <li key={`ph-cause-${index}`}>{cause}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="solutions">
                    <h5>Recommended Solutions:</h5>
                    <ul>
                      {mlInsights[useCase].ph.solutions.map((solution, index) => (
                        <li key={`ph-solution-${index}`}>{solution}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
        
        {!temperatureAlarm && !turbidityAlarm && !phAlarm && (
          <div className="no-abnormalities">
            <p>All parameters are within normal ranges for {useCase === 'human' ? 'human consumption' : useCase === 'agriculture' ? 'agricultural use' : 'industrial use'}.</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default WaterQualityDashboard;