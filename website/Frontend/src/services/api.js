import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

export const fetchAQI = async (pincode) => {
  const response = await axios.get(pincode === 'all' ? `${API_BASE_URL}/aqi/all` : `${API_BASE_URL}/aqi/${pincode}`);
  return response.data;
};

export const fetchPincode = async (pincode) => {
  const response = await axios.get(`${API_BASE_URL}/pincode/${pincode}`);
  return response.data;
};

export const fetchPredict = async (pincode) => {
  const response = await axios.get(`${API_BASE_URL}/predict/${pincode}`);
  return response.data;
};

export const getCurrentAQI = async (cityName) => {
  const response = await axios.get(`${API_BASE_URL}/aqi/current`, {
    params: { city: cityName }
  });
  return response.data;
};

export const getForecast = async (cityName, days = 7) => {
  const response = await axios.get(`${API_BASE_URL}/aqi/forecast`, {
    params: { city: cityName, days },
    timeout: 60000  // 60 second timeout
  });
  return response.data;
};

export const getHistoricalData = async (cityName, startDate, endDate) => {
  const response = await axios.get(`${API_BASE_URL}/aqi/historical`, {
    params: { city: cityName, start: startDate, end: endDate }
  });
  return response.data;
};

export const getCities = async () => {
  const response = await axios.get(`${API_BASE_URL}/cities`);
  return response.data;
};

export const getRecommendations = async (aqiValue) => {
  const response = await axios.get(`${API_BASE_URL}/recommendations`, {
    params: { aqi: aqiValue }
  });
  return response.data;
};
