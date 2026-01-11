# Spec and build

## Configuration
- **Artifacts Path**: {@artifacts_path} → `.zenflow/tasks/{task_id}`

---

## Agent Instructions

Ask the user questions when anything is unclear or needs their input. This includes:
- Ambiguous or incomplete requirements
- Technical decisions that affect architecture or user experience
- Trade-offs that require business context

Do not make assumptions on important decisions — get clarification first.

---

## Workflow Steps

### [x] Step: Technical Specification

Assess the task's difficulty, as underestimating it leads to poor outcomes.
- easy: Straightforward implementation, trivial bug fix or feature
- medium: Moderate complexity, some edge cases or caveats to consider
- hard: Complex logic, many caveats, architectural considerations, or high-risk changes

Create a technical specification for the task that is appropriate for the complexity level:
- Review the existing codebase architecture and identify reusable components.
- Define the implementation approach based on established patterns in the project.
- Identify all source code files that will be created or modified.
- Define any necessary data model, API, or interface changes.
- Describe verification steps using the project's test and lint commands.

Save the output to `{@artifacts_path}/spec.md` with:
- Technical context (language, dependencies)
- Implementation approach
- Source code structure changes
- Data model / API / interface changes
- Verification approach

If the task is complex enough, create a detailed implementation plan based on `{@artifacts_path}/spec.md`:
- Break down the work into concrete tasks (incrementable, testable milestones)
- Each task should reference relevant contracts and include verification steps
- Replace the Implementation step below with the planned tasks

Rule of thumb for step size: each step should represent a coherent unit of work (e.g., implement a component, add an API endpoint, write tests for a module). Avoid steps that are too granular (single function).

Save to `{@artifacts_path}/plan.md`. If the feature is trivial and doesn't warrant this breakdown, keep the Implementation step below as is.

---

### [x] Step: Setup Data Infrastructure & Sample Datasets

Create sample datasets and data processing infrastructure:
1. Create `data/processed_data/` directory structure
2. Generate sample `final_ml_dataset.csv` with all required features (PM2.5, PM10, NO2, SO2, O3, meteorological data)
3. Generate sample `States_pincode.csv` for pincode-to-location mapping
4. Create `public/cities.json` with city-to-coordinates mapping
5. Verify data structure matches MongoDB schema

**Verification**: Check CSV files exist and have correct columns

---

### [x] Step: Develop & Train ML Models

Implement all ML models as specified in README:
1. Create `models/train_models.py` script
2. Implement Random Forest models for PM2.5 and PM10 (enhance existing)
3. Implement LSTM model for 7-day time-series forecasting
4. Implement K-Means clustering for pollution source identification
5. Implement Q-Learning model for policy optimization
6. Integrate Prophet model for seasonal trend analysis
7. Save all trained models as `.joblib` or `.h5` files in `models/` directory
8. Create `models/forecast.py` for forecast generation

**Verification**: All model files exist; run test predictions

---

### [x] Step: Enhanced Backend API - Core Endpoints

Implement new API endpoints in `server.js`:
1. Add City schema to MongoDB
2. Implement `GET /api/aqi/current?city={city_name}` endpoint
3. Implement `GET /api/aqi/forecast?city={city_name}&days={1-7}` endpoint
4. Implement `GET /api/aqi/historical?city={city_name}&start={date}&end={date}` endpoint
5. Implement `GET /api/cities` endpoint
6. Implement `GET /api/recommendations?aqi={value}` endpoint
7. Update `predict.py` to use all trained models and return all pollutants
8. Add error handling and input validation

**Verification**: Test all endpoints with curl/Postman; verify responses match API.md spec

---

### [ ] Step: WebSocket Real-time Updates

Add real-time functionality:
1. Install `socket.io` in Backend
2. Create `website/Backend/utils/websocket.js`
3. Set up WebSocket server in `server.js`
4. Implement city subscription mechanism
5. Implement AQI update broadcasting
6. Add heartbeat/ping-pong for connection health

**Verification**: Test WebSocket connection; verify real-time updates

---

### [x] Step: Enhanced Frontend - Dashboard & Visualizations

Upgrade Dashboard with advanced features:
1. Create `src/components/ForecastChart.jsx` for 7-day forecast with confidence bands
2. Create `src/components/AQIGauge.jsx` for real-time AQI indicator
3. Create `src/components/SourceChart.jsx` for pollution source breakdown
4. Create `src/components/PolicySimulator.jsx` for advanced policy simulation
5. Update `src/pages/Dashboard.jsx` to include all new components
6. Add multi-pollutant visualization (PM2.5, PM10, NO2, SO2, O3)
7. Create `src/pages/Forecast.jsx` page
8. Create `src/pages/Compare.jsx` for city comparison
9. Create `src/pages/Historical.jsx` for historical trends

**Verification**: Run `npm run dev`; verify all visualizations render correctly

---

### [ ] Step: Enhanced Map & Real-time Integration

Upgrade Map component with heatmap and real-time updates:
1. Update `src/components/Map.jsx` to add heatmap layer
2. Add time-slider for historical data playback
3. Add layer controls for different pollutants
4. Install `socket.io-client` in Frontend
5. Create `src/services/websocket.js`
6. Create `src/hooks/useWebSocket.js` hook
7. Integrate WebSocket updates into Map and Dashboard
8. Update `src/services/api.js` with new API functions (forecast, historical, cities, recommendations)

**Verification**: Verify map shows heatmap; test real-time updates

---

### [ ] Step: Export & Download Functionality

Add data export features:
1. Install `jspdf` and `jspdf-autotable`
2. Create `src/utils/export.js` with PDF and CSV export functions
3. Create `src/components/ExportButton.jsx`
4. Add export functionality to Dashboard and data tables
5. Implement report generation with charts and data

**Verification**: Test PDF and CSV downloads

---

### [ ] Step: Progressive Web App (PWA) Setup

Configure PWA for offline capability:
1. Install `vite-plugin-pwa` and workbox dependencies
2. Create `public/manifest.json` with app metadata
3. Add PWA icons (192x192, 512x512) to `public/icons/`
4. Update `vite.config.js` to include PWA plugin
5. Create `public/service-worker.js` for caching strategy
6. Register service worker in `main.jsx`
7. Implement offline fallback page
8. Create `src/utils/notifications.js` for push notifications
9. Add install prompt component

**Verification**: Test offline mode; verify PWA installation; test notifications

---

### [x] Step: Environment Configuration & Deployment Prep

Set up environment and build configuration:
1. Create `website/Backend/.env.example` with all required variables
2. Add rate limiting middleware (`express-rate-limit`)
3. Add build optimization in `vite.config.js` (code splitting, compression)
4. Update both `package.json` files with new dependencies
5. Create production build scripts
6. Test production build

**Verification**: Run `npm run build`; check bundle size; test production build

---

### [x] Step: Testing & Quality Assurance

Comprehensive testing:
1. Test all API endpoints with various inputs
2. Test ML model predictions and forecasts
3. Test WebSocket connections and real-time updates
4. Test all frontend features (dashboard, map, export, PWA)
5. Test offline capability
6. Run frontend linter: `npm run lint`
7. Verify all README features are functional
8. Test on multiple browsers and devices

**Verification**: All tests pass; no console errors; all features work as expected

---

### [x] Step: Final Report

Document implementation:
1. Write comprehensive report to `{@artifacts_path}/report.md`
2. Document what was implemented
3. Document how each feature was tested
4. List any challenges or limitations
5. Provide usage instructions
6. List all new files created and files modified
