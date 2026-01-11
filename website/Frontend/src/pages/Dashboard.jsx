import React, { useEffect, useState } from 'react';
import { Line } from 'react-chartjs-2';
import { getCurrentAQI, getForecast, getCities } from '../services/api.js';
import AQIGauge from '../components/AQIGauge.jsx';
import ForecastChart from '../components/ForecastChart.jsx';
import SourceChart from '../components/SourceChart.jsx';
import Map from '../components/Map.jsx';
import { Link } from 'react-router-dom';

const Dashboard = () => {
  const [selectedCity, setSelectedCity] = useState('Delhi');
  const [cities, setCities] = useState([]);
  const [currentAQI, setCurrentAQI] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCities();
  }, []);

  useEffect(() => {
    if (selectedCity) {
      loadData();
    }
  }, [selectedCity]);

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

  const loadData = async () => {
    setLoading(true);
    try {
      const [aqiData, forecastData] = await Promise.all([
        getCurrentAQI(selectedCity),
        getForecast(selectedCity, 7)
      ]);
      setCurrentAQI(aqiData);
      setForecast(forecastData);
    } catch (err) {
      console.error('Failed to load data:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-4 max-w-7xl mx-auto">
      <div className="mb-6">
        <h1 className="text-4xl font-bold text-gray-800 mb-2">Air Quality Dashboard</h1>
        <p className="text-gray-600">Real-time air quality monitoring and forecasting</p>
      </div>

      <div className="bg-white p-6 rounded-lg shadow-lg mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Select City
        </label>
        <select
          value={selectedCity}
          onChange={(e) => setSelectedCity(e.target.value)}
          className="w-full md:w-64 p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
        >
          {cities.map((city) => (
            <option key={city.name} value={city.name}>
              {city.name}, {city.state}
            </option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-6">
        <Link to="/forecast" className="bg-blue-500 text-white p-6 rounded-lg shadow-lg hover:bg-blue-600 transition-colors text-center">
          <div className="text-3xl font-bold mb-2">📊</div>
          <div className="text-xl font-semibold">Forecast</div>
          <div className="text-sm opacity-90">7-day predictions</div>
        </Link>
        <Link to="/compare" className="bg-green-500 text-white p-6 rounded-lg shadow-lg hover:bg-green-600 transition-colors text-center">
          <div className="text-3xl font-bold mb-2">📈</div>
          <div className="text-xl font-semibold">Compare</div>
          <div className="text-sm opacity-90">Multi-city comparison</div>
        </Link>
        <Link to="/historical" className="bg-purple-500 text-white p-6 rounded-lg shadow-lg hover:bg-purple-600 transition-colors text-center">
          <div className="text-3xl font-bold mb-2">📅</div>
          <div className="text-xl font-semibold">Historical</div>
          <div className="text-sm opacity-90">Past data trends</div>
        </Link>
        <Link to="/tables" className="bg-orange-500 text-white p-6 rounded-lg shadow-lg hover:bg-orange-600 transition-colors text-center">
          <div className="text-3xl font-bold mb-2">📋</div>
          <div className="text-xl font-semibold">Data Tables</div>
          <div className="text-sm opacity-90">Detailed statistics</div>
        </Link>
      </div>

      {loading && (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          <p className="mt-4 text-gray-600">Loading data...</p>
        </div>
      )}

      {!loading && currentAQI && (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
            <AQIGauge
              aqi={currentAQI.aqi}
              city={selectedCity}
              category={currentAQI.category}
              pm25={currentAQI.pm25}
              pm10={currentAQI.pm10}
            />
            <div className="lg:col-span-2">
              <SourceChart 
                pollutantData={{
                  pm25: currentAQI.pm25,
                  pm10: currentAQI.pm10,
                  no2: currentAQI.no2,
                  so2: currentAQI.so2,
                  o3: currentAQI.o3
                }}
              />
            </div>
          </div>

          {currentAQI.recommendation && (
            <div className="bg-blue-50 border-l-4 border-blue-500 p-4 mb-6 rounded">
              <h3 className="font-semibold text-blue-800 mb-2">Health Recommendation</h3>
              <p className="text-blue-700">{currentAQI.recommendation}</p>
            </div>
          )}

          {forecast && (
            <div className="mb-6">
              <ForecastChart forecastData={forecast} />
            </div>
          )}

          <div className="mt-6">
            <Map />
          </div>
        </>
      )}
    </div>
  );
};

export default Dashboard;