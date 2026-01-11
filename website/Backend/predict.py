import sys
import json
import joblib
import numpy as np
import os
from datetime import datetime

MODELS_PATH = '../../models/'

try:
    rf_pm25 = joblib.load(os.path.join(MODELS_PATH, 'rf_pm25_model.joblib'))
    rf_pm10 = joblib.load(os.path.join(MODELS_PATH, 'rf_pm10_model.joblib'))
    kmeans = joblib.load(os.path.join(MODELS_PATH, 'kmeans_model.joblib'))
    MODELS_LOADED = True
except Exception as e:
    print(json.dumps({'error': f'Failed to load models: {str(e)}'}), file=sys.stderr)
    MODELS_LOADED = False

if MODELS_LOADED and len(sys.argv) > 1:
    try:
        input_data = json.loads(sys.argv[1])
        
        features = ['AOD', 'RH', 'WS', 'T_MERRA', 'RH_MERRA', 'WS_MERRA', 'BP', 'Month', 'Weekday']
        
        current_month = datetime.now().month
        current_weekday = datetime.now().weekday()
        
        feature_values = [
            input_data.get('AOD', 0.35),
            input_data.get('RH', 65),
            input_data.get('WS', 2.5),
            input_data.get('T_MERRA', 290),
            input_data.get('RH_MERRA', 65),
            input_data.get('WS_MERRA', 2.5),
            input_data.get('BP', 1010),
            input_data.get('Month', current_month),
            input_data.get('Weekday', current_weekday)
        ]
        
        X = np.array([feature_values])
        
        pm25_pred = float(rf_pm25.predict(X)[0])
        pm10_pred = float(rf_pm10.predict(X)[0])
        
        cluster_features = np.array([[
            pm25_pred,
            pm10_pred,
            input_data.get('NO2', 50),
            input_data.get('SO2', 15),
            input_data.get('CO', 1.5),
            input_data.get('Ozone', 50)
        ]])
        
        cluster_id = int(kmeans.predict(cluster_features)[0])
        
        cluster_labels = [
            'Very High Pollution',
            'Low Pollution',
            'Moderate-High Pollution',
            'High Pollution',
            'Extremely High Pollution'
        ]
        
        pollution_source = cluster_labels[cluster_id] if cluster_id < len(cluster_labels) else 'Unknown'
        
        result = {
            'PM2_5': round(pm25_pred, 2),
            'PM10': round(pm10_pred, 2),
            'cluster': cluster_id,
            'pollution_source': pollution_source,
            'timestamp': datetime.now().isoformat()
        }
        
        print(json.dumps(result))
        
    except Exception as e:
        print(json.dumps({'error': str(e)}), file=sys.stderr)
else:
    if not MODELS_LOADED:
        sys.exit(1)
    else:
        print(json.dumps({'error': 'No input data provided'}), file=sys.stderr)
        sys.exit(1)