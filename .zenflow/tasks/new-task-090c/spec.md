# Technical Specification: Complete AQI Prediction System

## Task Complexity: **HARD**

This task involves implementing a comprehensive AI-powered air quality prediction system with multiple ML models, real-time data processing, advanced API features, and PWA capabilities.

---

## Technical Context

### Technology Stack
- **Backend**: Node.js (Express), Python
- **Frontend**: React 19, Vite
- **Database**: MongoDB
- **ML Libraries**: scikit-learn, TensorFlow/Keras, Prophet, joblib
- **Visualization**: Chart.js, D3.js, Leaflet, React-Leaflet
- **Real-time**: WebSocket (ws/socket.io)
- **PWA**: Workbox, service workers

### Current Dependencies
**Backend:**
- express, mongoose, cors, axios
- python-shell, multer, csv-parser, dotenv

**Frontend:**
- react, react-dom, react-router-dom
- chart.js, react-chartjs-2
- leaflet, react-leaflet, d3
- axios, react-icons

---

## Current Implementation Status

### ✅ Implemented
1. **Backend Foundation**
   - MongoDB schemas (AQI, Pincode)
   - Basic API endpoints: `/api/aqi/all`, `/api/aqi/:pincode`, `/api/pincode/:pincode`, `/api/predict/:pincode`, `/api/upload`
   - Basic Python prediction script (Random Forest for PM2.5 and PM10)
   
2. **Frontend Foundation**
   - Dashboard with basic PM2.5 line chart
   - Map visualization with markers and clusters
   - AQI Chatbot (State/Station/FAQ search)
   - AQI Tables (2 versions)
   - Navbar and routing
   - Basic policy simulation slider

### ❌ Missing (Per README Requirements)

#### 1. Machine Learning Models & Scripts
- LSTM model for 7-day time-series forecasting
- Q-Learning model for policy optimization
- K-Means clustering for pollution source identification
- Prophet model for seasonal trend analysis
- Model training scripts (`train_models.py`)
- Pre-trained model files (`.joblib` or `.h5`)
- Feature engineering scripts

#### 2. Advanced API Endpoints
- `/aqi/current?city={city_name}` - Current AQI by city name
- `/aqi/forecast?city={city_name}&days={1-7}` - 7-day forecast with confidence intervals
- `/aqi/historical?city={city_name}&start={date}&end={date}` - Historical data query
- `/cities` - List all supported cities
- `/recommendations?aqi={aqi_value}` - Health recommendations
- WebSocket endpoint for real-time updates (`wss://...`)

#### 3. Data Integration & Processing
- Satellite data processing scripts (INSAT-3DR)
- Meteorological data integration (MERRA-2)
- Ground station data sync (CPCB)
- Data cleaning and preprocessing pipeline
- Sample datasets (CSV files)
- Geospatial data processing (1km resolution)

#### 4. Enhanced Dashboard Features
- 7-day forecast visualization with confidence intervals
- Multi-city comparison charts
- Advanced policy simulation with multiple parameters
- Export functionality (PDF, CSV)
- Real-time pollution heatmaps
- Seasonal trend charts
- AQI category indicators with color coding
- Pollution source breakdown (pie/bar charts)

#### 5. Progressive Web App (PWA)
- Service worker setup
- Offline capability
- Web app manifest
- Push notification system
- Location-based alerts
- Install prompt

#### 6. Environment & Configuration
- `.env.example` file with all required variables
- MongoDB connection string template
- API keys configuration
- Model paths configuration
- Data paths configuration

#### 7. Testing & Quality
- Unit tests for API endpoints
- Integration tests for ML pipeline
- Frontend component tests
- Linting configuration
- Build optimization

---

## Implementation Approach

### Phase 1: Data & ML Infrastructure
**Goal**: Set up data pipeline and train/integrate all ML models

1. **Data Setup**
   - Create sample datasets in `data/processed_data/` folder
   - Create `final_ml_dataset.csv` with all required features
   - Create `States_pincode.csv` for pincode mapping
   - Create city-to-coordinates mapping JSON

2. **ML Models Development**
   - Create `models/train_models.py` script
   - Implement Random Forest (already partially done)
   - Implement LSTM for time-series forecasting
   - Implement K-Means for clustering
   - Implement Q-Learning for policy optimization
   - Integrate Prophet for seasonal trends
   - Save trained models in `models/` directory
   - Update `predict.py` to use all models

3. **Feature Engineering**
   - Create `data/scripts/feature_engineering.py`
   - Add temporal features (hour, day, month, season)
   - Add geospatial features
   - Add lagged features for time-series

### Phase 2: Enhanced Backend API
**Goal**: Implement all API endpoints from docs/API.md

1. **New API Endpoints** (`server.js`)
   - `GET /api/aqi/current?city={city_name}` - Current AQI by city
   - `GET /api/aqi/forecast?city={city_name}&days={1-7}` - Forecast
   - `GET /api/aqi/historical?city={city_name}&start={date}&end={date}` - Historical
   - `GET /api/cities` - List all cities
   - `GET /api/recommendations?aqi={value}` - Health recommendations
   - Add error handling and validation
   - Add rate limiting middleware

2. **Real-time WebSocket**
   - Install `socket.io` or `ws`
   - Create WebSocket server for real-time updates
   - Implement AQI update broadcasting
   - Add client subscription by city

3. **Enhanced Prediction Pipeline**
   - Update Python script to return all pollutants
   - Add forecast generation (7 days)
   - Add confidence interval calculation
   - Add source apportionment results

### Phase 3: Advanced Frontend Features
**Goal**: Build comprehensive dashboard and visualizations

1. **Enhanced Dashboard** (`src/pages/Dashboard.jsx`)
   - 7-day forecast chart with confidence bands
   - Multiple pollutant charts (PM2.5, PM10, NO2, SO2, O3)
   - Real-time AQI gauge/indicator
   - Seasonal trend visualization
   - Pollution source breakdown charts
   - City comparison feature
   - Advanced policy simulation panel

2. **Improved Map** (`src/components/Map.jsx`)
   - Real-time heatmap layer
   - Cluster analysis visualization
   - Source apportionment markers
   - Time-slider for historical data
   - Layer controls for different pollutants

3. **Export & Sharing**
   - Create `src/utils/export.js`
   - PDF export using jsPDF or similar
   - CSV export for data tables
   - Share functionality
   - Download report generation

4. **WebSocket Integration**
   - Create `src/services/websocket.js`
   - Connect to WebSocket server
   - Real-time dashboard updates
   - Notification system

### Phase 4: Progressive Web App
**Goal**: Enable offline capability and mobile features

1. **PWA Setup**
   - Create `public/manifest.json`
   - Add PWA icons (192x192, 512x512)
   - Create `public/service-worker.js`
   - Register service worker in `main.jsx`
   - Configure Workbox in `vite.config.js`

2. **Offline Capability**
   - Cache API responses
   - Cache static assets
   - Offline fallback page
   - Background sync for data updates

3. **Push Notifications**
   - Create notification service
   - Request notification permission
   - Subscribe to push notifications
   - Location-based alerts

### Phase 5: Configuration & Deployment
**Goal**: Production-ready setup

1. **Environment Configuration**
   - Create `.env.example` with:
     - `MONGODB_URI`
     - `PORT`
     - `API_BASE_URL`
     - `MODEL_PATH`
     - `DATA_PATH`
     - `NOTIFICATION_KEY` (optional)

2. **Build & Optimization**
   - Configure production build
   - Enable code splitting
   - Optimize bundle size
   - Add compression

3. **Testing**
   - Add Jest/Vitest for frontend tests
   - Add API endpoint tests
   - Add ML model validation tests

---

## Source Code Structure Changes

### New Files to Create

```
AQI-Prediction-System/
├── data/
│   ├── scripts/
│   │   ├── feature_engineering.py       [NEW]
│   │   ├── data_cleaning.py            [NEW]
│   │   └── data_integration.py         [NEW]
│   ├── processed_data/
│   │   ├── final_ml_dataset.csv        [NEW]
│   │   └── States_pincode.csv          [NEW]
├── models/
│   ├── train_models.py                  [NEW]
│   ├── rf_pm25_model.joblib            [NEW - Generated]
│   ├── rf_pm10_model.joblib            [NEW - Generated]
│   ├── lstm_model.h5                    [NEW - Generated]
│   ├── kmeans_model.joblib             [NEW - Generated]
│   └── prophet_model.json              [NEW - Generated]
├── website/
│   ├── Backend/
│   │   ├── .env.example                [NEW]
│   │   ├── server.js                   [MODIFY - Add new endpoints]
│   │   ├── predict.py                  [MODIFY - Add all models]
│   │   ├── forecast.py                 [NEW]
│   │   ├── middlewares/
│   │   │   └── rateLimit.js           [NEW]
│   │   └── utils/
│   │       ├── recommendations.js      [NEW]
│   │       └── websocket.js           [NEW]
│   ├── Frontend/
│   │   ├── public/
│   │   │   ├── manifest.json          [NEW]
│   │   │   ├── service-worker.js      [NEW]
│   │   │   ├── icons/                 [NEW]
│   │   │   └── cities.json            [NEW]
│   │   ├── src/
│   │   │   ├── pages/
│   │   │   │   ├── Dashboard.jsx      [MODIFY - Enhanced features]
│   │   │   │   ├── Forecast.jsx       [NEW]
│   │   │   │   ├── Compare.jsx        [NEW]
│   │   │   │   └── Historical.jsx     [NEW]
│   │   │   ├── components/
│   │   │   │   ├── Map.jsx            [MODIFY - Add heatmap]
│   │   │   │   ├── ForecastChart.jsx  [NEW]
│   │   │   │   ├── AQIGauge.jsx       [NEW]
│   │   │   │   ├── SourceChart.jsx    [NEW]
│   │   │   │   ├── ExportButton.jsx   [NEW]
│   │   │   │   └── PolicySimulator.jsx [NEW]
│   │   │   ├── services/
│   │   │   │   ├── api.js             [MODIFY - Add new API calls]
│   │   │   │   └── websocket.js       [NEW]
│   │   │   ├── utils/
│   │   │   │   ├── export.js          [NEW]
│   │   │   │   └── notifications.js   [NEW]
│   │   │   └── hooks/
│   │   │       └── useWebSocket.js    [NEW]
│   │   └── vite.config.js             [MODIFY - Add PWA plugin]
```

### Files to Modify

1. **website/Backend/server.js**
   - Add new API endpoints
   - Add WebSocket setup
   - Add error handling middleware
   - Add rate limiting

2. **website/Backend/predict.py**
   - Load all models
   - Add forecast generation
   - Add confidence intervals
   - Return all pollutants

3. **website/Backend/package.json**
   - Add: `socket.io`, `express-rate-limit`

4. **website/Frontend/src/pages/Dashboard.jsx**
   - Add 7-day forecast chart
   - Add multi-pollutant visualization
   - Add city comparison
   - Add advanced policy simulation
   - Add export functionality

5. **website/Frontend/src/components/Map.jsx**
   - Add heatmap layer
   - Add real-time updates via WebSocket
   - Add time controls

6. **website/Frontend/src/services/api.js**
   - Add forecast API call
   - Add historical API call
   - Add cities list API call
   - Add recommendations API call

7. **website/Frontend/package.json**
   - Add: `jspdf`, `socket.io-client`, `vite-plugin-pwa`, `workbox-*`

---

## Data Model Changes

### MongoDB Schema Additions

1. **City Schema** (New)
```javascript
{
  name: String,
  state: String,
  coordinates: { lat: Number, lng: Number },
  timezone: String,
  population: Number
}
```

2. **Forecast Schema** (New)
```javascript
{
  city: String,
  date: Date,
  aqi: Number,
  confidence: Number,
  pollutants: {
    pm25: Number,
    pm10: Number,
    no2: Number,
    so2: Number,
    o3: Number
  },
  createdAt: Date
}
```

3. **AQI Schema** (Enhance existing)
- Add `city` field for easier querying
- Add `aqi_category` field (Good, Moderate, etc.)
- Add index on `State`, `city`, `From Date`

---

## API Changes

### New Endpoints

1. **GET /api/aqi/current?city={city_name}**
   - Query AQI collection by city
   - Return latest reading with all pollutants
   - Add AQI category and health recommendation

2. **GET /api/aqi/forecast?city={city_name}&days={1-7}**
   - Use LSTM model for prediction
   - Return forecast array with confidence intervals
   - Default to 3 days if not specified

3. **GET /api/aqi/historical?city={city_name}&start={date}&end={date}**
   - Query by city and date range
   - Return time-series data
   - Add pagination support

4. **GET /api/cities**
   - Return list of all supported cities
   - Include coordinates and state info

5. **GET /api/recommendations?aqi={value}**
   - Map AQI value to category
   - Return health recommendations array

6. **WebSocket: /realtime**
   - Subscribe to city updates
   - Broadcast AQI changes
   - Send heartbeat every 30s

---

## Verification Approach

### Testing Strategy

1. **Backend Tests**
   - Test all API endpoints with sample data
   - Verify ML model predictions
   - Test WebSocket connections
   - Verify error handling and validation

2. **Frontend Tests**
   - Test component rendering
   - Test API integration
   - Test WebSocket updates
   - Test export functionality
   - Test offline mode

3. **Manual Testing**
   - Run the application: `npm run dev` (Frontend), `npm start` (Backend)
   - Test all features from README
   - Verify PWA installation
   - Test real-time updates
   - Test forecast accuracy
   - Verify export downloads

4. **Build Verification**
   - Run `npm run build` (Frontend)
   - Check bundle size
   - Verify production build works
   - Test service worker caching

### Acceptance Criteria

All features mentioned in README.md must be functional:
- ✅ Real-time AQI prediction for all pollutants
- ✅ 7-day forecast with confidence intervals
- ✅ City-wise pollution source identification (K-Means clustering)
- ✅ Seasonal trend analysis (Prophet)
- ✅ Interactive dashboard with live maps and charts
- ✅ Policy simulation tools (Q-Learning)
- ✅ Multi-city comparison
- ✅ Historical trends visualization
- ✅ Export functionality (PDF, CSV)
- ✅ PWA with offline capability
- ✅ WebSocket real-time updates
- ✅ All API endpoints functional

---

## Dependencies to Install

### Backend
```bash
npm install socket.io express-rate-limit
pip install tensorflow keras prophet scikit-learn pandas numpy joblib
```

### Frontend
```bash
npm install socket.io-client jspdf jspdf-autotable vite-plugin-pwa workbox-window
```

---

## Risks & Considerations

1. **ML Model Training Time**: Training LSTM and Prophet models may take significant time
2. **Data Availability**: Need sample datasets to train and test models
3. **Real-time Performance**: WebSocket connections may need optimization for many concurrent users
4. **Model Accuracy**: Without real satellite data, models will use synthetic/historical data
5. **Browser Compatibility**: PWA features may have limited support in some browsers
6. **Storage Requirements**: ML models and datasets may be large (hundreds of MB)

---

## Next Steps

1. Create sample datasets and place in `data/processed_data/`
2. Develop and train all ML models
3. Implement new backend API endpoints
4. Enhance frontend with advanced visualizations
5. Set up WebSocket for real-time updates
6. Configure PWA
7. Test all features end-to-end
8. Write comprehensive documentation
