require('dotenv').config();
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const multer = require('multer');
const fs = require('fs');
const csv = require('csv-parser');
const { PythonShell } = require('python-shell');
const path = require('path');

const app = express();
app.use(cors());
app.use(express.json());

mongoose.connect(process.env.MONGODB_URI, { useNewUrlParser: true, useUnifiedTopology: true })
  .then(() => console.log('[OK] Connected to MongoDB'))
  .catch(err => console.error('[ERROR] MongoDB connection error:', err));

const aqiSchema = new mongoose.Schema({
  State: String,
  Station: String,
  Latitude: Number,
  Longitude: Number,
  Pincode: Number,
  'From Date': Date,
  'To Date': Date,
  PM2_5: Number,
  PM10: Number,
  NO: Number,
  NO2: Number,
  NOx: Number,
  NH3: Number,
  SO2: Number,
  CO: Number,
  Ozone: Number,
  Benzene: Number,
  Toluene: Number,
  'Eth-Benzene': Number,
  'MP-Xylene': Number,
  'O-Xylene': Number,
  RH: Number,
  WS: Number,
  WD: Number,
  SR: Number,
  BP: Number,
  VWS: Number,
  AOD: Number,
  RH_MERRA: Number,
  WS_MERRA: Number,
  T_MERRA: Number,
  Year: Number,
  Month: Number,
  Day: Number,
  Weekday: Number,
});
const AQI = mongoose.model('AQI', aqiSchema);

const pincodeSchema = new mongoose.Schema({
  Pincode: Number,
  PostOffice: String,
  State: String,
});
const Pincode = mongoose.model('Pincode', pincodeSchema);

const citySchema = new mongoose.Schema({
  name: String,
  state: String,
  coordinates: {
    lat: Number,
    lng: Number
  },
  timezone: String,
  population: Number
});
const City = mongoose.model('City', citySchema);

const upload = multer({ dest: 'uploads/' });

const seedData = async () => {
  await AQI.deleteMany({});
  if ((await AQI.countDocuments()) === 0) {
    const dataPath = '../../data/processed_data/final_ml_dataset.csv';
    if (fs.existsSync(dataPath)) {
      fs.createReadStream(dataPath)
        .pipe(csv())
        .on('data', (data) => AQI.create({
          ...data,
          'From Date': new Date(data['From Date']),
          'To Date': new Date(data['To Date']),
          Pincode: Number(data.Pincode),
          Latitude: Number(data.Latitude),
          Longitude: Number(data.Longitude),
        }))
        .on('end', () => console.log('[OK] Seeded AQI data'));
    } else {
      console.log('[WARNING] AQI data file not found at:', dataPath);
    }
  }
  if ((await Pincode.countDocuments()) === 0) {
    const pincodeDataPath = '../../data/processed_data/States_pincode.csv';
    if (fs.existsSync(pincodeDataPath)) {
      fs.createReadStream(pincodeDataPath)
        .pipe(csv())
        .on('data', (data) => Pincode.create(data))
        .on('end', () => console.log('[OK] Seeded Pincode data'));
    } else {
      console.log('[WARNING] Pincode data file not found at:', pincodeDataPath);
    }
  }
  if ((await City.countDocuments()) === 0) {
    const citiesPath = '../Frontend/public/cities.json';
    if (fs.existsSync(citiesPath)) {
      const citiesData = JSON.parse(fs.readFileSync(citiesPath, 'utf8'));
      await City.insertMany(citiesData);
      console.log('[OK] Seeded City data');
    }
  }
};
seedData();

app.get('/api/aqi/all', async (req, res) => {
  try {
    const data = await AQI.find().lean();
    res.json(data);
  } catch (err) {
    console.error('AQI fetch error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.get('/api/aqi/pincode/:pincode', async (req, res) => {
  console.log('AQI by pincode requested –', req.params.pincode);
  try {
    const data = await AQI.findOne({ Pincode: Number(req.params.pincode) }).lean();
    res.json(data || { error: 'No data found' });
  } catch (err) {
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.get('/api/pincode/:pincode', async (req, res) => {
  try {
    const data = await Pincode.findOne({ Pincode: Number(req.params.pincode) }).lean();
    res.json(data || { error: 'Pincode not found' });
  } catch (err) {
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.post('/api/upload', upload.single('file'), (req, res) => {
  const results = [];
  fs.createReadStream(req.file.path)
    .pipe(csv())
    .on('data', (data) => results.push({
      ...data,
      'From Date': new Date(data['From Date']),
      'To Date': new Date(data['To Date']),
      Pincode: Number(data.Pincode),
      Latitude: Number(data.Latitude),
      Longitude: Number(data.Longitude),
    }))
    .on('end', async () => {
      try {
        await AQI.insertMany(results);
        fs.unlinkSync(req.file.path);
        res.json({ message: 'Data uploaded and saved!' });
      } catch (err) {
        res.status(500).json({ error: 'Upload failed' });
      }
    });
});

app.get('/api/predict/:pincode', async (req, res) => {
  try {
    const pincode = req.params.pincode;
    const aqiData = await AQI.findOne({ Pincode: Number(pincode) }).lean();
    if (!aqiData) return res.json({ error: 'No data for pincode' });

    const options = {
      scriptPath: __dirname,
      args: [JSON.stringify({ AOD: aqiData.AOD, RH: aqiData.RH, WS: aqiData.WS, T_MERRA: aqiData.T_MERRA })],
    };

    PythonShell.run('predict.py', options, (err, results) => {
      if (err) return res.status(500).json({ error: err.message });
      res.json(JSON.parse(results[0]));
    });
  } catch (err) {
    res.status(500).json({ error: 'Prediction failed' });
  }
});

app.get('/api/aqi/current', async (req, res) => {
  console.log('Current AQI requested – city:', req.query.city);
  try {
    const cityName = req.query.city;
    if (!cityName) {
      return res.status(400).json({ error: 'City name is required' });
    }

    const city = await City.findOne({ name: new RegExp('^' + cityName + '$', 'i') }).lean();
    if (!city) {
      return res.status(404).json({ error: 'City not found' });
    }

    const aqiData = await AQI.findOne({ State: new RegExp(city.state, 'i') })
      .sort({ 'From Date': -1 })
      .lean();

    if (!aqiData) {
      return res.status(404).json({ error: 'No AQI data available for this city' });
    }

    const aqi = calculateAQI(aqiData.PM2_5, aqiData.PM10);
    const category = getAQICategory(aqi);
    const recommendation = getHealthRecommendation(aqi);

    res.json({
      city: cityName,
      timestamp: aqiData['From Date'],
      aqi: Math.round(aqi),
      pm25: aqiData.PM2_5,
      pm10: aqiData.PM10,
      no2: aqiData.NO2,
      so2: aqiData.SO2,
      o3: aqiData.Ozone,
      category,
      recommendation,
      coordinates: city.coordinates
    });
  } catch (err) {
    console.error('Current AQI error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.get('/api/aqi/forecast', async (req, res) => {
  console.log('Forecast requested – city:', req.query.city, 'days:', req.query.days);
  try {
    const cityName = req.query.city;
    const days = parseInt(req.query.days) || 3;

    if (!cityName) {
      return res.status(400).json({ error: 'City name is required' });
    }

    if (days < 1 || days > 7) {
      return res.status(400).json({ error: 'Days must be between 1 and 7' });
    }

    const city = await City.findOne({ name: new RegExp('^' + cityName + '$', 'i') }).lean();
    if (!city) {
      return res.status(404).json({ error: 'City not found' });
    }

    const aqiData = await AQI.findOne({ State: new RegExp(city.state, 'i') })
      .sort({ 'From Date': -1 })
      .lean();

    if (!aqiData) {
      return res.status(404).json({ error: 'No AQI data available for this city' });
    }

    const forecastInput = {
      city: cityName,
      PM2_5: aqiData.PM2_5,
      PM10: aqiData.PM10,
      NO2: aqiData.NO2,
      SO2: aqiData.SO2,
      Ozone: aqiData.Ozone
    };

    // Use stdin mode to avoid Windows command-line escaping issues
    const options = {
      mode: 'json',
      scriptPath: path.join(__dirname, '../../models'),
      pythonPath: 'python',
    };

    console.log('Running forecast script with stdin mode');
    console.log('Forecast input:', forecastInput);
    
    const pyshell = new PythonShell('forecast_api.py', options);
    
    let output = '';
    
    pyshell.on('message', (message) => {
      console.log('Python output:', message);
      output = message;
    });
    
    pyshell.on('error', (err) => {
      console.error('Python error:', err);
    });
    
    // Send input data BEFORE ending
    pyshell.send({
      city_data: forecastInput,
      days: days
    });
    
    pyshell.end((err) => {
      if (err) {
        console.error('Forecast error:', err);
        return res.status(500).json({ error: 'Forecast generation failed', details: err.message });
      }
      
      if (!output) {
        console.error('No output from forecast script');
        return res.status(500).json({ error: 'No output from forecast script' });
      }
      
      try {
        console.log('Forecast completed successfully');
        return res.json(output);
      } catch (parseErr) {
        console.error('Invalid response:', parseErr);
        return res.status(500).json({ error: 'Invalid response from forecast script' });
      }
    });
  } catch (err) {
    console.error('Forecast error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.get('/api/aqi/historical', async (req, res) => {
  try {
    const cityName = req.query.city;
    const startDate = req.query.start;
    const endDate = req.query.end;

    if (!cityName || !startDate || !endDate) {
      return res.status(400).json({ error: 'City, start date, and end date are required' });
    }

    const city = await City.findOne({ name: new RegExp('^' + cityName + '$', 'i') }).lean();
    if (!city) {
      return res.status(404).json({ error: 'City not found' });
    }

    const data = await AQI.find({
      State: new RegExp(city.state, 'i'),
      'From Date': {
        $gte: new Date(startDate),
        $lte: new Date(endDate)
      }
    })
      .sort({ 'From Date': 1 })
      .lean();

    const formattedData = data.map(d => ({
      date: d['From Date'],
      aqi: Math.round(calculateAQI(d.PM2_5, d.PM10)),
      pm25: d.PM2_5,
      pm10: d.PM10,
      no2: d.NO2,
      so2: d.SO2,
      o3: d.Ozone
    }));

    res.json({
      city: cityName,
      data: formattedData
    });
  } catch (err) {
    console.error('Historical data error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.get('/api/cities', async (req, res) => {
  try {
    const cities = await City.find().lean();
    res.json({ cities });
  } catch (err) {
    console.error('Cities fetch error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

app.get('/api/recommendations', async (req, res) => {
  try {
    const aqi = parseFloat(req.query.aqi);
    
    if (isNaN(aqi)) {
      return res.status(400).json({ error: 'Valid AQI value is required' });
    }

    const category = getAQICategory(aqi);
    const recommendations = getHealthRecommendations(aqi);

    res.json({
      aqi,
      category,
      recommendations
    });
  } catch (err) {
    console.error('Recommendations error:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

function calculateAQI(pm25, pm10) {
  const aqiPM25 = pm25ToAQI(pm25 || 0);
  const aqiPM10 = pm10ToAQI(pm10 || 0);
  return Math.max(aqiPM25, aqiPM10);
}

function pm25ToAQI(pm25) {
  if (pm25 <= 12.0) return linearInterpolation(pm25, 0, 12.0, 0, 50);
  if (pm25 <= 35.4) return linearInterpolation(pm25, 12.1, 35.4, 51, 100);
  if (pm25 <= 55.4) return linearInterpolation(pm25, 35.5, 55.4, 101, 150);
  if (pm25 <= 150.4) return linearInterpolation(pm25, 55.5, 150.4, 151, 200);
  if (pm25 <= 250.4) return linearInterpolation(pm25, 150.5, 250.4, 201, 300);
  return linearInterpolation(pm25, 250.5, 500.4, 301, 500);
}

function pm10ToAQI(pm10) {
  if (pm10 <= 54) return linearInterpolation(pm10, 0, 54, 0, 50);
  if (pm10 <= 154) return linearInterpolation(pm10, 55, 154, 51, 100);
  if (pm10 <= 254) return linearInterpolation(pm10, 155, 254, 101, 150);
  if (pm10 <= 354) return linearInterpolation(pm10, 255, 354, 151, 200);
  if (pm10 <= 424) return linearInterpolation(pm10, 355, 424, 201, 300);
  return linearInterpolation(pm10, 425, 604, 301, 500);
}

function linearInterpolation(value, lowRange, highRange, lowAQI, highAQI) {
  return ((highAQI - lowAQI) / (highRange - lowRange)) * (value - lowRange) + lowAQI;
}

function getAQICategory(aqi) {
  if (aqi <= 50) return 'Good';
  if (aqi <= 100) return 'Moderate';
  if (aqi <= 150) return 'Unhealthy for Sensitive Groups';
  if (aqi <= 200) return 'Unhealthy';
  if (aqi <= 300) return 'Very Unhealthy';
  return 'Hazardous';
}

function getHealthRecommendation(aqi) {
  if (aqi <= 50) return 'Air quality is good - Enjoy outdoor activities';
  if (aqi <= 100) return 'Moderate - Unusually sensitive people should consider limiting prolonged outdoor exertion';
  if (aqi <= 150) return 'Unhealthy for Sensitive Groups - Limit prolonged outdoor exertion';
  if (aqi <= 200) return 'Unhealthy - Avoid prolonged outdoor activities';
  if (aqi <= 300) return 'Very Unhealthy - Avoid all outdoor activities';
  return 'Hazardous - Remain indoors and keep activity levels low';
}

function getHealthRecommendations(aqi) {
  if (aqi <= 50) {
    return [
      'Air quality is good',
      'Ideal for outdoor activities',
      'No precautions needed'
    ];
  }
  if (aqi <= 100) {
    return [
      'Air quality is acceptable',
      'Unusually sensitive people should limit prolonged outdoor exertion',
      'Consider wearing a mask if sensitive'
    ];
  }
  if (aqi <= 150) {
    return [
      'Sensitive groups should reduce prolonged outdoor exertion',
      'Close windows to avoid dirty outdoor air',
      'Wear a mask when going outside'
    ];
  }
  if (aqi <= 200) {
    return [
      'Avoid prolonged outdoor activities',
      'Keep windows closed',
      'Use air purifiers indoors',
      'Wear N95 masks when going outside'
    ];
  }
  if (aqi <= 300) {
    return [
      'Avoid all outdoor activities',
      'Keep windows and doors closed',
      'Run air purifiers',
      'Wear N95 or N99 masks if you must go outside'
    ];
  }
  return [
    'Health warning: everyone may experience serious health effects',
    'Remain indoors and keep activity levels low',
    'Run air purifiers on high',
    'Avoid going outside at all costs'
  ];
}

app.listen(process.env.PORT || 5000, () => console.log(`[OK] Backend running on port ${process.env.PORT || 5000}`));