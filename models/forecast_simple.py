"""
Simple Fast Forecasting - No TensorFlow
Uses statistical methods for quick predictions
"""

import sys
import json
import numpy as np
from datetime import datetime, timedelta

def calculate_aqi(pm25, pm10):
    """Calculate AQI based on PM2.5 and PM10 values"""
    aqi_pm25 = pm25_to_aqi(pm25)
    aqi_pm10 = pm10_to_aqi(pm10)
    return max(aqi_pm25, aqi_pm10)

def pm25_to_aqi(pm25):
    """Convert PM2.5 to AQI"""
    if pm25 <= 12.0:
        return linear_interpolation(pm25, 0, 12.0, 0, 50)
    elif pm25 <= 35.4:
        return linear_interpolation(pm25, 12.1, 35.4, 51, 100)
    elif pm25 <= 55.4:
        return linear_interpolation(pm25, 35.5, 55.4, 101, 150)
    elif pm25 <= 150.4:
        return linear_interpolation(pm25, 55.5, 150.4, 151, 200)
    elif pm25 <= 250.4:
        return linear_interpolation(pm25, 150.5, 250.4, 201, 300)
    else:
        return linear_interpolation(pm25, 250.5, 500.4, 301, 500)

def pm10_to_aqi(pm10):
    """Convert PM10 to AQI"""
    if pm10 <= 54:
        return linear_interpolation(pm10, 0, 54, 0, 50)
    elif pm10 <= 154:
        return linear_interpolation(pm10, 55, 154, 51, 100)
    elif pm10 <= 254:
        return linear_interpolation(pm10, 155, 254, 101, 150)
    elif pm10 <= 354:
        return linear_interpolation(pm10, 255, 354, 151, 200)
    elif pm10 <= 424:
        return linear_interpolation(pm10, 355, 424, 201, 300)
    else:
        return linear_interpolation(pm10, 425, 604, 301, 500)

def linear_interpolation(value, low_range, high_range, low_aqi, high_aqi):
    """Linear interpolation for AQI calculation"""
    return ((high_aqi - low_aqi) / (high_range - low_range)) * (value - low_range) + low_aqi

def get_aqi_category(aqi):
    """Get AQI category based on value"""
    if aqi <= 50:
        return 'Good'
    elif aqi <= 100:
        return 'Moderate'
    elif aqi <= 150:
        return 'Unhealthy for Sensitive Groups'
    elif aqi <= 200:
        return 'Unhealthy'
    elif aqi <= 300:
        return 'Very Unhealthy'
    else:
        return 'Hazardous'

def generate_forecast(city_data, days=7):
    """Generate forecast using statistical method"""
    
    forecast_results = []
    
    # Base values
    base_pm25 = city_data.get('PM2_5', 75)
    base_pm10 = city_data.get('PM10', 140)
    base_no2 = city_data.get('NO2', 45)
    base_so2 = city_data.get('SO2', 15)
    base_o3 = city_data.get('Ozone', 50)
    
    for day in range(days):
        # Gradual improvement trend with some variation
        trend_factor = 1 - (day * 0.03)  # 3% improvement per day
        noise = np.random.normal(0, 0.08)  # 8% random variation
        
        pm25_forecast = max(10, base_pm25 * trend_factor * (1 + noise))
        pm10_forecast = max(20, base_pm10 * trend_factor * (1 + noise))
        no2_forecast = max(5, base_no2 * trend_factor * (1 + noise))
        so2_forecast = max(2, base_so2 * trend_factor * (1 + noise))
        o3_forecast = max(10, base_o3 * trend_factor * (1 + noise))
        
        aqi = calculate_aqi(pm25_forecast, pm10_forecast)
        
        date_forecast = (datetime.now() + timedelta(days=day+1)).strftime('%Y-%m-%d')
        confidence = max(0.95 - (day * 0.05), 0.70)
        
        forecast_results.append({
            'date': date_forecast,
            'aqi': round(float(aqi), 2),
            'pm25': round(float(pm25_forecast), 2),
            'pm10': round(float(pm10_forecast), 2),
            'no2': round(float(no2_forecast), 2),
            'so2': round(float(so2_forecast), 2),
            'o3': round(float(o3_forecast), 2),
            'confidence': round(confidence, 2),
            'category': get_aqi_category(aqi)
        })
    
    return {
        'city': city_data.get('city', 'Unknown'),
        'forecast': forecast_results,
        'generated_at': datetime.now().isoformat(),
        'method': 'statistical'
    }

if __name__ == '__main__':
    if len(sys.argv) > 1:
        try:
            input_data = json.loads(sys.argv[1])
            days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
            
            result = generate_forecast(input_data, days)
            print(json.dumps(result))
        except Exception as e:
            print(json.dumps({'error': str(e)}), file=sys.stderr)
    else:
        # Test data
        sample_data = {
            'city': 'Delhi',
            'PM2_5': 156.3,
            'PM10': 287.5,
            'NO2': 89.3,
            'SO2': 23.1,
            'Ozone': 67.8
        }
        result = generate_forecast(sample_data, 7)
        print(json.dumps(result, indent=2))
