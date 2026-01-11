import React from 'react';
import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler } from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler);

const ForecastChart = ({ forecastData }) => {
  if (!forecastData || !forecastData.forecast) {
    return <div className="p-4 text-center">No forecast data available</div>;
  }

  const labels = forecastData.forecast.map(f => f.date);
  const aqiValues = forecastData.forecast.map(f => f.aqi);
  const pm25Values = forecastData.forecast.map(f => f.pm25);
  const pm10Values = forecastData.forecast.map(f => f.pm10);
  const confidence = forecastData.forecast.map(f => f.confidence * 100);

  const data = {
    labels,
    datasets: [
      {
        label: 'AQI Forecast',
        data: aqiValues,
        borderColor: 'rgb(255, 99, 132)',
        backgroundColor: 'rgba(255, 99, 132, 0.1)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'PM2.5',
        data: pm25Values,
        borderColor: 'rgb(54, 162, 235)',
        backgroundColor: 'rgba(54, 162, 235, 0.1)',
        fill: false,
        tension: 0.4,
      },
      {
        label: 'PM10',
        data: pm10Values,
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.1)',
        fill: false,
        tension: 0.4,
      }
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: `7-Day AQI Forecast for ${forecastData.city}`,
      },
      tooltip: {
        callbacks: {
          afterLabel: function(context) {
            const index = context.dataIndex;
            const category = forecastData.forecast[index].category;
            const conf = confidence[index];
            return `Category: ${category}\nConfidence: ${conf.toFixed(0)}%`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'AQI / Pollutant Level'
        }
      },
      x: {
        title: {
          display: true,
          text: 'Date'
        }
      }
    },
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-lg">
      <Line data={data} options={options} />
      <div className="mt-4 grid grid-cols-7 gap-2">
        {forecastData.forecast.map((day, idx) => (
          <div key={idx} className="text-center p-2 rounded" style={{
            backgroundColor: getAQIColor(day.aqi)
          }}>
            <div className="text-xs font-semibold text-white">{new Date(day.date).toLocaleDateString('en-US', { weekday: 'short' })}</div>
            <div className="text-lg font-bold text-white">{day.aqi}</div>
            <div className="text-xs text-white">{day.category}</div>
            <div className="text-xs text-white opacity-75">{(day.confidence * 100).toFixed(0)}% conf</div>
          </div>
        ))}
      </div>
    </div>
  );
};

function getAQIColor(aqi) {
  if (aqi <= 50) return '#00E400';
  if (aqi <= 100) return '#FFFF00';
  if (aqi <= 150) return '#FF7E00';
  if (aqi <= 200) return '#FF0000';
  if (aqi <= 300) return '#8F3F97';
  return '#7E0023';
}

export default ForecastChart;
