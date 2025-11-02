import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Label } from 'recharts';
import './AIRiskGauge.css';

const AIRiskGauge = ({ riskScore, qualityLabel }) => {
  // Ensure risk score is between 0 and 1
  const normalizedScore = Math.min(Math.max(riskScore || 0, 0), 1);
  
  // Calculate the angle for the gauge (0 to 180 degrees)
  const angle = normalizedScore * 180;
  
  // Create data for the semi-circle gauge
  const data = [
    { name: 'Risk', value: normalizedScore },
    { name: 'Remaining', value: 1 - normalizedScore }
  ];
  
  // Define colors based on risk score
  const getColor = (score) => {
    if (score < 0.3) return '#28a745'; // Green for low risk
    if (score < 0.7) return '#ffc107'; // Yellow for medium risk
    return '#dc3545'; // Red for high risk
  };
  
  const color = getColor(normalizedScore);
  
  // Format risk score as percentage
  const formattedScore = `${Math.round(normalizedScore * 100)}%`;
  
  return (
    <div className="ai-risk-container">
      <h3>AI Risk Assessment</h3>
      <div className="risk-gauge-container">
        <ResponsiveContainer width="100%" height={200}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="100%"
              startAngle={180}
              endAngle={0}
              innerRadius={60}
              outerRadius={80}
              paddingAngle={0}
              dataKey="value"
            >
              <Cell key="risk" fill={color} />
              <Cell key="remaining" fill="#e9ecef" />
              <Label
                content={({ viewBox }) => {
                  const { cx, cy } = viewBox;
                  return (
                    <g>
                      <text
                        x={cx}
                        y={cy - 20}
                        textAnchor="middle"
                        dominantBaseline="middle"
                        className="risk-score-value"
                        fill={color}
                      >
                        {formattedScore}
                      </text>
                      <text
                        x={cx}
                        y={cy + 5}
                        textAnchor="middle"
                        dominantBaseline="middle"
                        className="risk-score-label"
                      >
                        Risk Score
                      </text>
                    </g>
                  );
                }}
              />
            </Pie>
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="quality-label-container" style={{ backgroundColor: color }}>
        <span className="quality-label">{qualityLabel || 'Unknown'}</span>
      </div>
      <div className="risk-scale">
        <span className="low-risk">Low Risk</span>
        <span className="high-risk">High Risk</span>
      </div>
    </div>
  );
};

export default AIRiskGauge;