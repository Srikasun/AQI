// Test forecast API
const { PythonShell } = require('python-shell');
const path = require('path');

const forecastInput = {
  city: 'Delhi',
  PM2_5: 156.3,
  PM10: 287.5,
  NO2: 89.3,
  SO2: 23.1,
  Ozone: 67.8
};

const days = 7;

const options = {
  scriptPath: path.join(__dirname, 'models'),
  pythonPath: 'python',
  pythonOptions: ['-u'],
  args: [JSON.stringify(forecastInput), days.toString()],
};

console.log('Testing forecast with options:', options);
console.log('Input:', JSON.stringify(forecastInput));

PythonShell.run('forecast.py', options, (err, results) => {
  console.log('\n=== Callback Results ===');
  console.log('Error:', err);
  console.log('Results:', results);
  
  if (err) {
    console.error('\nForecast failed:', err.message);
    if (err.traceback) {
      console.error('Traceback:', err.traceback);
    }
  } else if (results && results.length > 0) {
    try {
      const forecast = JSON.parse(results[0]);
      console.log('\n=== Parsed Forecast ===');
      console.log(JSON.stringify(forecast, null, 2));
    } catch (e) {
      console.error('\nFailed to parse JSON:', e.message);
      console.log('Raw output:', results[0]);
    }
  } else {
    console.error('\nNo results returned');
  }
});
