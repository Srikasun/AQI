import React, { useState, useEffect } from 'react';
import { Bar } from 'react-chartjs-2';
import { getCurrentAQI, getCities } from '../services/api';
import AQIGauge from '../components/AQIGauge';

const Compare = () => {
  const [cities, setCities] = useState([]);
  const [selectedCities, setSelectedCities] = useState(['Delhi', 'Mumbai']);
  const [citiesData, setCitiesData] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadCities();
  }, []);

  useEffect(() => {
    if (selectedCities.length > 0) {
      loadCitiesData();
    }
  }, [selectedCities]);

  const loadCities = async () => {
    try {
      const data = await getCities();
      if (data.cities) {
        setCities(data.cities);
      }
    } catch (err) {
      console.error('Failed to load cities:', err);
    }
  };

  const loadCitiesData = async () => {
    setLoading(true);
    const data = {};
    for (const city of selectedCities) {
      try {
        const cityData = await getCurrentAQI(city);
        data[city] = cityData;
      } catch (err) {
        console.error(`Failed to load data for ${city}:`, err);
      }
    }
    setCitiesData(data);
    setLoading(false);
  };

  const handleCityToggle = (cityName) => {
    if (selectedCities.includes(cityName)) {
      setSelectedCities(selectedCities.filter(c => c !== cityName));
    } else {
      if (selectedCities.length < 5) {
        setSelectedCities([...selectedCities, cityName]);
      }
    }
  };

  const chartData = {
    labels: Object.keys(citiesData),
    datasets: [
      {
        label: 'AQI',
        data: Object.values(citiesData).map(d => d.aqi || 0),
        backgroundColor: Object.values(citiesData).map(d => getAQIColor(d.aqi || 0)),
      },
    ],
  };

  const pollutantChartData = {
    labels: Object.keys(citiesData),
    datasets: [
      {
        label: 'PM2.5',
        data: Object.values(citiesData).map(d => d.pm25 || 0),
        backgroundColor: 'rgba(255, 99, 132, 0.6)',
      },
      {
        label: 'PM10',
        data: Object.values(citiesData).map(d => d.pm10 || 0),
        backgroundColor: 'rgba(54, 162, 235, 0.6)',
      },
      {
        label: 'NO2',
        data: Object.values(citiesData).map(d => d.no2 || 0),
        backgroundColor: 'rgba(255, 206, 86, 0.6)',
      },
      {
        label: 'SO2',
        data: Object.values(citiesData).map(d => d.so2 || 0),
        backgroundColor: 'rgba(75, 192, 192, 0.6)',
      },
      {
        label: 'O3',
        data: Object.values(citiesData).map(d => d.o3 || 0),
        backgroundColor: 'rgba(153, 102, 255, 0.6)',
      },
    ],
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: 'City AQI Comparison',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };

  const pollutantOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Pollutant Levels Comparison',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Concentration (µg/m³)'
        }
      },
    },
  };

  return (
    <div className="p-4 max-w-7xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Compare Cities</h1>
      
      <div className="bg-white p-6 rounded-lg shadow-lg mb-6">
        <h2 className="text-xl font-semibold mb-4">Select Cities (Max 5)</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
          {cities.map((city) => (
            <button
              key={city.name}
              onClick={() => handleCityToggle(city.name)}
              className={`p-3 rounded-lg border-2 transition-all ${
                selectedCities.includes(city.name)
                  ? 'border-blue-500 bg-blue-50 text-blue-700 font-semibold'
                  : 'border-gray-200 bg-white text-gray-700 hover:border-blue-300'
              }`}
              disabled={!selectedCities.includes(city.name) && selectedCities.length >= 5}
            >
              {city.name}
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        </div>
      )}

      {!loading && Object.keys(citiesData).length > 0 && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <Bar data={chartData} options={options} />
            </div>
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <Bar data={pollutantChartData} options={pollutantOptions} />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {Object.entries(citiesData).map(([city, data]) => (
              <AQIGauge
                key={city}
                aqi={data.aqi}
                city={city}
                category={data.category}
                pm25={data.pm25}
                pm10={data.pm10}
              />
            ))}
          </div>
        </>
      )}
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

export default Compare;
