import { useParams } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { getCurrentAQI } from '../services/api';
import { Line } from 'react-chartjs-2';

const CityDetail = () => {
  const { cityName } = useParams();
  const [aqi, setAqi] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      const res = await getCurrentAQI(cityName);
      setAqi(res);
    };
    fetchData();
  }, [cityName]);

  if (!aqi) return <p>Loading...</p>;

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">{cityName} - AQI Details</h1>
      <div className="bg-white rounded p-4 shadow-md">
        <p>AQI: {aqi.aqi}</p>
        <p>Category: {aqi.category}</p>
        <p>PM2.5: {aqi.pm25}</p>
        <p>PM10: {aqi.pm10}</p>
        <p>Time: {new Date(aqi.timestamp).toLocaleString()}</p>
      </div>
    </div>
  );
};

export default CityDetail;
