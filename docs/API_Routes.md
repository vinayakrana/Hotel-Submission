# API Routes Documentation

Base URL: `http://localhost:8000`

## Core Routes

### Health Check
- `GET /` - Root endpoint
- `GET /health` - Health check

## Guest Chat API (`/api/v1/guest/chat`)

### Chat Sessions
- `GET /sessions` - Get chat sessions for current guest
- `GET /sessions/{session_id}/messages` - Get messages from session
- `POST /sessions/{session_id}/messages` - Send message, returns AI response with wellness/sentiment analysis
- `WebSocket /sessions/{session_id}/ws` - Real-time chat websocket

### Wellness
- `GET /wellness/alerts` - Get wellness alerts for guest
- `POST /wellness/alerts/{alert_id}/acknowledge` - Acknowledge wellness alert

### Quick Actions
- `POST /quick-actions/room-service` - Request room service
- `POST /quick-actions/housekeeping` - Request housekeeping

## Admin Analytics API (`/api/v1/admin/analytics`)

### Dashboard
- `GET /dashboard` - Analytics dashboard overview
- `GET /realtime/metrics` - Real-time metrics

### Sentiment Analysis
- `GET /sentiment/histogram` - Sentiment distribution
- `GET /sentiment/trends` - Temporal sentiment trends
- `GET /sentiment/guests` - Guest sentiment details
- `GET /sentiment/topics` - Topic analysis for sentiment changes

### Wellness Monitoring
- `GET /wellness/alerts` - Wellness alerts from guest interactions
- `POST /wellness/alerts/{alert_id}/acknowledge` - Acknowledge alert
- `POST /wellness/alerts/{alert_id}/resolve` - Resolve alert

### Export
- `GET /export/sentiment` - Export sentiment data