import React from 'react';

const AQIGauge = ({ aqi, city, category, pm25, pm10 }) => {
  const getAQIColor = (value) => {
    if (value <= 50) return '#00E400';
    if (value <= 100) return '#FFFF00';
    if (value <= 150) return '#FF7E00';
    if (value <= 200) return '#FF0000';
    if (value <= 300) return '#8F3F97';
    return '#7E0023';
  };

  const getAQICategory = (value) => {
    if (value <= 50) return 'Good';
    if (value <= 100) return 'Moderate';
    if (value <= 150) return 'Unhealthy for Sensitive Groups';
    if (value <= 200) return 'Unhealthy';
    if (value <= 300) return 'Very Unhealthy';
    return 'Hazardous';
  };

  const displayAQI = aqi || 0;
  const displayCategory = category || getAQICategory(displayAQI);
  const color = getAQIColor(displayAQI);
  const percentage = Math.min((displayAQI / 500) * 100, 100);

  return (
    <div className="bg-white p-6 rounded-lg shadow-lg">
      <h3 className="text-xl font-bold text-gray-800 mb-4 text-center">
        {city ? `${city} Air Quality` : 'Air Quality Index'}
      </h3>
      
      <div className="relative w-48 h-48 mx-auto mb-4">
        <svg viewBox="0 0 200 200" className="transform -rotate-90">
          <circle
            cx="100"
            cy="100"
            r="80"
            fill="none"
            stroke="#e0e0e0"
            strokeWidth="20"
          />
          <circle
            cx="100"
            cy="100"
            r="80"
            fill="none"
            stroke={color}
            strokeWidth="20"
            strokeDasharray={`${percentage * 5.027} ${502.7 - percentage * 5.027}`}
            strokeLinecap="round"
            className="transition-all duration-1000"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <div className="text-5xl font-bold" style={{ color }}>{displayAQI}</div>
          <div className="text-sm text-gray-600 mt-1">AQI</div>
        </div>
      </div>

      <div className="text-center mb-4">
        <div 
          className="inline-block px-4 py-2 rounded-full text-white font-semibold"
          style={{ backgroundColor: color }}
        >
          {displayCategory}
        </div>
      </div>

      {(pm25 || pm10) && (
        <div className="grid grid-cols-2 gap-4 mt-4">
          {pm25 && (
            <div className="text-center p-3 bg-blue-50 rounded">
              <div className="text-xs text-gray-600">PM2.5</div>
              <div className="text-2xl font-bold text-blue-600">{pm25.toFixed(1)}</div>
              <div className="text-xs text-gray-500">µg/m³</div>
            </div>
          )}
          {pm10 && (
            <div className="text-center p-3 bg-green-50 rounded">
              <div className="text-xs text-gray-600">PM10</div>
              <div className="text-2xl font-bold text-green-600">{pm10.toFixed(1)}</div>
              <div className="text-xs text-gray-500">µg/m³</div>
            </div>
          )}
        </div>
      )}

      <div className="mt-4 text-xs text-gray-600">
        <div className="flex justify-between mb-1">
          <span>Good (0-50)</span>
          <span className="w-4 h-4 rounded" style={{ backgroundColor: '#00E400' }}></span>
        </div>
        <div className="flex justify-between mb-1">
          <span>Moderate (51-100)</span>
          <span className="w-4 h-4 rounded" style={{ backgroundColor: '#FFFF00' }}></span>
        </div>
        <div className="flex justify-between mb-1">
          <span>Unhealthy (101-150)</span>
          <span className="w-4 h-4 rounded" style={{ backgroundColor: '#FF7E00' }}></span>
        </div>
        <div className="flex justify-between mb-1">
          <span>Unhealthy (151-200)</span>
          <span className="w-4 h-4 rounded" style={{ backgroundColor: '#FF0000' }}></span>
        </div>
        <div className="flex justify-between mb-1">
          <span>Very Unhealthy (201-300)</span>
          <span className="w-4 h-4 rounded" style={{ backgroundColor: '#8F3F97' }}></span>
        </div>
        <div className="flex justify-between">
          <span>Hazardous (300+)</span>
          <span className="w-4 h-4 rounded" style={{ backgroundColor: '#7E0023' }}></span>
        </div>
      </div>
    </div>
  );
};

export default AQIGauge;
