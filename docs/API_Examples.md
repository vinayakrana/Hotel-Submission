# API Examples

## Health Check

### GET `/`
**Response:**
```json
{
  "message": "AI-Powered Hotel Concierge API is running",
  "version": "1.0.0",
  "environment": "development"
}
```

### GET `/health`
**Response:**
```json
{
  "status": "healthy",
  "database": "connected", 
  "ai_services": "available",
  "vector_db": "ready"
}
```

## Guest Chat API

### POST `/api/v1/guest/chat/sessions/{session_id}/messages`
**Request:**
```json
{
  "content": "I need room service",
  "message_type": "text"
}
```

**Response:**
```json
{
  "id": "msg_1703123456",
  "content": "I'd be happy to help you with room service! Here's our menu...",
  "sender": "ai",
  "message_type": "text",
  "timestamp": "2025-08-21T08:30:00Z",
  "wellness_alert": null,
  "sentiment_score": 0.8
}
```

### GET `/api/v1/guest/chat/wellness/alerts`
**Response:**
```json
[
  {
    "alert_id": "alert_001",
    "guest_id": "guest_123",
    "message": "I fell down and hurt my leg",
    "alert_level": "CRITICAL",
    "recommended_action": "Dispatch security immediately",
    "requires_immediate_attention": true,
    "timestamp": "2025-08-21T08:25:00Z"
  }
]
```

## Admin Analytics API

### GET `/api/v1/admin/analytics/dashboard`
**Response:**
```json
{
  "summary": {
    "total_guests": 45,
    "active_conversations": 12,
    "avg_sentiment_score": 0.65,
    "wellness_alerts_today": 3,
    "critical_alerts": 1,
    "resolution_rate": 0.92
  },
  "sentiment_histogram": [
    {"sentiment_class": "positive", "count": 28, "percentage": 62.2},
    {"sentiment_class": "neutral", "count": 12, "percentage": 26.7},
    {"sentiment_class": "negative", "count": 5, "percentage": 11.1}
  ]
}
```

### GET `/api/v1/admin/analytics/sentiment/guests`
**Response:**
```json
[
  {
    "guest_id": "guest_001",
    "guest_name": "Priya Sharma",
    "room_number": "504",
    "current_sentiment": "positive",
    "avg_sentiment_score": 0.8,
    "total_messages": 12,
    "last_message_time": "2025-08-21T08:15:00Z",
    "sentiment_reasoning": "Guest satisfied with room service",
    "topic_summary": "Room service quality, amenities"
  }
]
```

### GET `/api/v1/admin/analytics/sentiment/trends`
**Response:**
```json
[
  {
    "timestamp": "2025-08-21T08:00:00Z",
    "avg_sentiment_score": 0.72,
    "message_count": 15
  },
  {
    "timestamp": "2025-08-21T07:00:00Z", 
    "avg_sentiment_score": 0.68,
    "message_count": 22
  }
]
```

### GET `/api/v1/admin/analytics/wellness/alerts`
**Response:**
```json
[
  {
    "alert_id": "alert_001",
    "guest_id": "guest_004",
    "guest_name": "Vikram Singh",
    "room_number": "405",
    "alert_level": "CRITICAL",
    "message": "I fell down and hurt my leg",
    "recommended_action": "Dispatch security immediately",
    "requires_immediate_attention": true,
    "timestamp": "2025-08-21T08:20:00Z",
    "status": "pending"
  }
]
```

### POST `/api/v1/admin/analytics/wellness/alerts/{alert_id}/acknowledge`
**Request:**
```json
{
  "notes": "Alert acknowledged by admin"
}
```

**Response:**
```json
{
  "status": "acknowledged",
  "alert_id": "alert_001",
  "acknowledged_at": "2025-08-21T08:30:00Z",
  "notes": "Alert acknowledged by admin"
}
```