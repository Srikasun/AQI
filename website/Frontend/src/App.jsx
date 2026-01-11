import React from 'react';
import { BrowserRouter as Router, Route, Routes } from 'react-router-dom';
import Navbar from './components/navbar.jsx';
import Dashboard from './pages/Dashboard.jsx';
import Forecast from './pages/Forecast.jsx';
import Compare from './pages/Compare.jsx';
import Historical from './pages/Historical.jsx';
import CityDetail from './pages/CityDetail.jsx';
import AQITables from './pages/AQITables.jsx';
import AQITables2 from './pages/AQITables2.jsx';
import AQIBot from './components/AQIBot.jsx';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/forecast" element={<Forecast />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/historical" element={<Historical />} />
          <Route path="/city/:pincode" element={<CityDetail />} />
          <Route path="/tables" element={<AQITables />} />
          <Route path="/tables2" element={<AQITables2 />} />
        </Routes>
        <AQIBot />
      </div>
    </Router>
  );
}

export default App;