import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FaSun, FaMoon, FaFlag } from 'react-icons/fa';

const Navbar = () => {
  const [theme, setTheme] = useState('light');
  const [language, setLanguage] = useState('en');

  const toggleTheme = () => setTheme(theme === 'light' ? 'dark' : 'light');
  const languages = { en: 'English', hi: 'हिंदी', ta: 'தமிழ்' };

  return (
    <nav className={`p-4 ${theme === 'dark' ? 'bg-gray-800 text-white' : 'bg-blue-600 text-white'}`}>
      <div className="container mx-auto flex justify-between items-center">
        <Link to="/" className="text-2xl font-bold hover:text-gray-200">
          AQI INDIA
        </Link>
        
        <div className="hidden md:flex space-x-6">
          <Link to="/" className="hover:text-gray-200 transition-colors">
            Dashboard
          </Link>
          <Link to="/forecast" className="hover:text-gray-200 transition-colors">
            Forecast
          </Link>
          <Link to="/compare" className="hover:text-gray-200 transition-colors">
            Compare
          </Link>
          <Link to="/historical" className="hover:text-gray-200 transition-colors">
            Historical
          </Link>
          <Link to="/tables" className="hover:text-gray-200 transition-colors">
            Tables
          </Link>
        </div>

        <div className="flex items-center space-x-4">
          <button onClick={toggleTheme} className="p-2 hover:bg-white hover:bg-opacity-20 rounded">
            {theme === 'light' ? <FaMoon /> : <FaSun />}
          </button>
          <button className="p-2 hover:bg-white hover:bg-opacity-20 rounded hidden md:block">
            <FaFlag /> Indian Standard
          </button>
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="p-2 bg-white bg-opacity-20 border border-white border-opacity-30 rounded"
          >
            {Object.entries(languages).map(([code, name]) => (
              <option key={code} value={code} className="text-gray-800">{name}</option>
            ))}
          </select>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;