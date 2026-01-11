import React from 'react';
import { Doughnut, Bar } from 'react-chartjs-2';
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js';

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement);

const SourceChart = ({ pollutantData }) => {
  if (!pollutantData) {
    return <div className="p-4 text-center">No pollutant data available</div>;
  }

  const doughnutData = {
    labels: ['PM2.5', 'PM10', 'NO2', 'SO2', 'Ozone'],
    datasets: [
      {
        label: 'Pollutant Concentration',
        data: [
          pollutantData.pm25 || 0,
          pollutantData.pm10 || 0,
          pollutantData.no2 || 0,
          pollutantData.so2 || 0,
          pollutantData.o3 || 0,
        ],
        backgroundColor: [
          'rgba(255, 99, 132, 0.6)',
          'rgba(54, 162, 235, 0.6)',
          'rgba(255, 206, 86, 0.6)',
          'rgba(75, 192, 192, 0.6)',
          'rgba(153, 102, 255, 0.6)',
        ],
        borderColor: [
          'rgba(255, 99, 132, 1)',
          'rgba(54, 162, 235, 1)',
          'rgba(255, 206, 86, 1)',
          'rgba(75, 192, 192, 1)',
          'rgba(153, 102, 255, 1)',
        ],
        borderWidth: 2,
      },
    ],
  };

  const barData = {
    labels: ['PM2.5', 'PM10', 'NO2', 'SO2', 'Ozone'],
    datasets: [
      {
        label: 'Concentration (µg/m³)',
        data: [
          pollutantData.pm25 || 0,
          pollutantData.pm10 || 0,
          pollutantData.no2 || 0,
          pollutantData.so2 || 0,
          pollutantData.o3 || 0,
        ],
        backgroundColor: [
          'rgba(255, 99, 132, 0.6)',
          'rgba(54, 162, 235, 0.6)',
          'rgba(255, 206, 86, 0.6)',
          'rgba(75, 192, 192, 0.6)',
          'rgba(153, 102, 255, 0.6)',
        ],
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'bottom',
      },
      title: {
        display: true,
        text: 'Pollution Source Breakdown',
      },
    },
  };

  const barOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: 'Pollutant Levels',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Concentration (µg/m³)'
        }
      }
    }
  };

  return (
    <div className="bg-white p-6 rounded-lg shadow-lg">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <Doughnut data={doughnutData} options={options} />
        </div>
        <div>
          <Bar data={barData} options={barOptions} />
        </div>
      </div>
      
      <div className="mt-6 grid grid-cols-2 md:grid-cols-5 gap-4">
        <div className="text-center p-3 bg-red-50 rounded">
          <div className="text-xs text-gray-600">PM2.5</div>
          <div className="text-xl font-bold text-red-600">{(pollutantData.pm25 || 0).toFixed(1)}</div>
          <div className="text-xs text-gray-500">µg/m³</div>
        </div>
        <div className="text-center p-3 bg-blue-50 rounded">
          <div className="text-xs text-gray-600">PM10</div>
          <div className="text-xl font-bold text-blue-600">{(pollutantData.pm10 || 0).toFixed(1)}</div>
          <div className="text-xs text-gray-500">µg/m³</div>
        </div>
        <div className="text-center p-3 bg-yellow-50 rounded">
          <div className="text-xs text-gray-600">NO2</div>
          <div className="text-xl font-bold text-yellow-600">{(pollutantData.no2 || 0).toFixed(1)}</div>
          <div className="text-xs text-gray-500">µg/m³</div>
        </div>
        <div className="text-center p-3 bg-teal-50 rounded">
          <div className="text-xs text-gray-600">SO2</div>
          <div className="text-xl font-bold text-teal-600">{(pollutantData.so2 || 0).toFixed(1)}</div>
          <div className="text-xs text-gray-500">µg/m³</div>
        </div>
        <div className="text-center p-3 bg-purple-50 rounded">
          <div className="text-xs text-gray-600">O3</div>
          <div className="text-xl font-bold text-purple-600">{(pollutantData.o3 || 0).toFixed(1)}</div>
          <div className="text-xs text-gray-500">µg/m³</div>
        </div>
      </div>
    </div>
  );
};

export default SourceChart;
