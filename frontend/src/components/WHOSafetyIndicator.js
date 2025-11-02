import React from 'react';
import './WHOSafetyIndicator.css';

const WHOSafetyIndicator = ({ whoStatus, reason, thresholds, useCase }) => {
  const getStatusColor = () => {
    switch (whoStatus?.toLowerCase()) {
      case 'safe':
        return 'green';
      case 'moderate':
        return 'yellow';
      case 'unsafe':
        return 'red';
      default:
        return 'gray';
    }
  };

  const getStatusIcon = () => {
    switch (whoStatus?.toLowerCase()) {
      case 'safe':
        return '✅';
      case 'moderate':
        return '⚠️';
      case 'unsafe':
        return '❌';
      default:
        return '❓';
    }
  };

  const getUseCaseTitle = () => {
    switch (useCase) {
      case 'human':
        return 'Human Consumption Standards';
      case 'agriculture':
        return 'Agricultural Use Standards';
      case 'industrial':
        return 'Industrial Use Standards';
      default:
        return 'Water Quality Standards';
    }
  };

  const formatThresholds = () => {
    if (!thresholds) {
      // Default WHO standards if thresholds not provided
      return [
        'Temperature: 10°C - 30°C',
        'Turbidity: < 5 NTU',
        'pH: 6.5 - 8.5'
      ];
    }

    const standards = [];
    
    // Temperature
    if (thresholds.temperature?.max !== undefined) {
      standards.push(`Temperature: ≤ ${thresholds.temperature.max}${thresholds.temperature.unit || '°C'}`);
    }
    
    // Turbidity
    if (thresholds.turbidity?.max !== undefined) {
      standards.push(`Turbidity: ≤ ${thresholds.turbidity.max} ${thresholds.turbidity.unit || 'NTU'}`);
    }
    
    // pH
    if (thresholds.ph?.min !== undefined && thresholds.ph?.max !== undefined) {
      standards.push(`pH: ${thresholds.ph.min} - ${thresholds.ph.max}`);
    } else if (thresholds.ph?.min !== undefined) {
      standards.push(`pH: ≥ ${thresholds.ph.min}`);
    } else if (thresholds.ph?.max !== undefined) {
      standards.push(`pH: ≤ ${thresholds.ph.max}`);
    }
    
    return standards;
  };

  const statusColor = getStatusColor();
  const statusIcon = getStatusIcon();

  return (
    <div className="who-safety-container">
      <h3>Water Quality Status</h3>
      <div className="who-status-bar-container">
        <div className="who-status-bar">
          <div 
            className={`who-status-indicator ${statusColor}`}
            style={{ width: '100%' }}
          >
            <span className="status-text">
              {statusIcon} {whoStatus || 'Unknown'}
            </span>
          </div>
        </div>
      </div>
      {reason && (
        <div className="who-status-reason">
          <p>{reason}</p>
        </div>
      )}
      <div className="who-standards-info">
        <h4>{getUseCaseTitle()}:</h4>
        <ul>
          {formatThresholds().map((standard, index) => (
            <li key={index}>{standard}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default WHOSafetyIndicator;