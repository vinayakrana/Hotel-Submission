# Hotel AI Concierge API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
All protected routes require JWT token in Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

---

## Health Check Routes (`/health`)

### GET `/health/`
Basic health check endpoint

**Sample Output:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-23T10:30:00Z",
  "service": "hotel-ai-concierge-api",
  "version": "1.0.0"
}
```

### GET `/health/detailed`
Detailed health check with system components status

**Sample Output:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-23T10:30:00Z",
  "service": "hotel-ai-concierge-api",
  "version": "1.0.0",
  "components": {
    "database": {
      "status": "healthy",
      "type": "supabase",
      "response_time_ms": "<50"
    },
    "ai_services": {
      "status": "healthy",
      "available_providers": ["openai", "gemini", "groq"],
      "total_providers": 3
    },
    "master_agent": {
      "status": "healthy",
      "hotel_agent": "active",
      "sentiment_agent": "active",
      "wellness_agent": "active"
    },
    "vector_database": {
      "status": "healthy",
      "type": "chromadb",
      "cache_enabled": true
    }
  },
  "system": {
    "uptime": "running",
    "environment": "development",
    "python_version": "3.11+",
    "fastapi_version": "0.104.1"
  }
}
```

### GET `/health/ready`
Readiness probe for Kubernetes/Docker

**Sample Output:**
```json
{
  "status": "ready",
  "timestamp": "2025-01-23T10:30:00Z",
  "checks": {
    "database": "ready",
    "ai_services": "ready",
    "master_agent": "ready"
  }
}
```

### GET `/health/live`
Liveness probe for Kubernetes/Docker

**Sample Output:**
```json
{
  "status": "alive",
  "timestamp": "2025-01-23T10:30:00Z",
  "service": "hotel-ai-concierge-api"
}
```

---

## Authentication Routes (`/auth`)

### POST `/auth/register`
Register a new guest user

**Sample Input:**
```json
{
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890"
}
```

**Sample Output:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user_data": {
    "id": "guest_123",
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "created_at": "2025-01-23T10:30:00Z"
  }
}
```

### POST `/auth/login/guest`
Login for guest users

**Sample Input:**
```json
{
  "email": "john.doe@example.com"
}
```

**Sample Output:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user_data": {
    "id": "guest_123",
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "created_at": "2025-01-23T10:30:00Z"
  }
}
```

### POST `/auth/login/admin`
Login for admin users

**Sample Input:**
```json
{
  "email": "admin@hotel.com",
  "username": "admin"
}
```

**Sample Output:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user_data": {
    "id": "admin_123",
    "username": "admin",
    "email": "admin@hotel.com",
    "full_name": "Hotel Administrator",
    "role": "manager",
    "department": "front_desk"
  }
}
```

### GET `/auth/me`
Get current guest user information

**Headers:** `Authorization: Bearer <token>`

**Sample Output:**
```json
{
  "id": "guest_123",
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "created_at": "2025-01-23T10:30:00Z"
}
```

### GET `/auth/admin/me`
Get current admin user information

**Headers:** `Authorization: Bearer <admin_token>`

**Sample Output:**
```json
{
  "id": "admin_123",
  "username": "admin",
  "email": "admin@hotel.com",
  "full_name": "Hotel Administrator",
  "role": "manager",
  "department": "front_desk",
  "is_active": true
}
```

---

## Chat Routes (`/chat`)

### POST `/chat/message`
Send a chat message to the Master Agent (simple mode)

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "message": "What time is breakfast served?",
  "context": {
    "location": "lobby"
  }
}
```

**Sample Output:**
```json
{
  "response": "Breakfast is served daily from 6:30 AM to 10:30 AM in our main restaurant. We offer both continental and à la carte options.",
  "provider": "openai",
  "model": "gpt-4",
  "timestamp": "2025-01-23T10:30:00Z",
  "guest_id": "guest_123"
}
```

### POST `/chat/message/detailed`
Send a chat message with full multi-agent analysis

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "message": "I'm feeling stressed about my presentation tomorrow",
  "context": {
    "room_number": "302"
  }
}
```

**Sample Output:**
```json
{
  "user_message": "I'm feeling stressed about my presentation tomorrow",
  "timestamp": "2025-01-23T10:30:00Z",
  "intent_analysis": {
    "primary_intent": "wellness_concern",
    "confidence": 0.95,
    "category": "emotional_support"
  },
  "sentiment": {
    "score": -0.3,
    "label": "negative",
    "reasoning": "User expressing stress and anxiety"
  },
  "agent_responses": {
    "hotel_concierge": "I can arrange some relaxation services for you",
    "wellness": "Detected stress - recommending calming activities"
  },
  "final_response": {
    "response": "I understand you're feeling stressed about your presentation. Would you like me to book you a relaxing spa treatment or arrange for some herbal tea to be sent to your room?",
    "provider": "openai",
    "model": "gpt-4"
  },
  "wellness_alert": {
    "level": "MEDIUM",
    "requires_attention": false,
    "recommended_action": "Offer relaxation services"
  }
}
```

### POST `/chat/ai`
Direct chat with MasterBot

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "message": "Can you help me book a spa appointment?"
}
```

**Sample Output:**
```json
{
  "response": "I'd be happy to help you book a spa appointment! Our spa offers massage therapy, facials, and wellness treatments. What type of service would you prefer and when would you like to schedule it?",
  "provider": "gemini",
  "model": "gemini-pro",
  "timestamp": "2025-01-23T10:30:00Z",
  "user_id": "guest_123"
}
```

### POST `/chat/room-inquiry`
Handle room availability inquiries

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "check_in_date": "2025-02-15",
  "check_out_date": "2025-02-18",
  "guests": 2,
  "preferences": {
    "room_type": "deluxe",
    "view": "ocean"
  }
}
```

**Sample Output:**
```json
{
  "response": "Great news! We have availability for your requested dates. Our Deluxe Ocean View rooms are available from February 15-18 for 2 guests at $250 per night.",
  "provider": "openai",
  "model": "gpt-4",
  "check_in_date": "2025-02-15",
  "check_out_date": "2025-02-18",
  "guests": 2,
  "timestamp": "2025-01-23T10:30:00Z"
}
```

### GET `/chat/status`
Get status of the chat system and all agents

**Sample Output:**
```json
{
  "master_agent": {
    "status": "active",
    "hotel_agent": "connected",
    "sentiment_agent": "active",
    "wellness_agent": "active"
  },
  "chat_system": {
    "status": "active",
    "endpoints": {
      "/chat/message": "Simple chat responses",
      "/chat/message/detailed": "Full multi-agent analysis",
      "/chat/room-inquiry": "Room availability queries",
      "/chat/service-recommendation": "Service suggestions",
      "/chat/booking-assistance": "Booking help and status"
    }
  }
}
```

---

## User Routes (`/user`)

### GET `/user/profile`
Get current user profile information

**Headers:** `Authorization: Bearer <token>`

**Sample Output:**
```json
{
  "id": "guest_123",
  "full_name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "+1234567890",
  "created_at": "2025-01-23T10:30:00Z"
}
```

### PUT `/user/profile`
Update user profile information

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "full_name": "John Smith",
  "phone": "+1987654321"
}
```

**Sample Output:**
```json
{
  "message": "Profile updated successfully",
  "updated_fields": ["full_name", "phone", "updated_at"],
  "timestamp": "2025-01-23T10:30:00Z"
}
```

### GET `/user/bookings/history`
Get user's historical bookings

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `limit`: Number of bookings to return (default: 20)
- `offset`: Number of bookings to skip (default: 0)

**Sample Output:**
```json
[
  {
    "id": "booking_456",
    "room_number": "302",
    "room_type": "Deluxe Suite",
    "check_in": "2025-01-15T15:00:00Z",
    "check_out": "2025-01-18T11:00:00Z",
    "adults": 2,
    "children": 0,
    "total_amount": 750.0,
    "status": "checked_out",
    "payment_status": "paid",
    "confirmation_code": "ABC123",
    "special_requests": "Late checkout requested",
    "created_at": "2025-01-10T09:00:00Z"
  }
]
```

### GET `/user/bookings/active`
Get user's current active booking

**Headers:** `Authorization: Bearer <token>`

**Sample Output:**
```json
{
  "id": "booking_789",
  "room_number": "501",
  "room_type": "Premium Suite",
  "check_in": "2025-01-23T15:00:00Z",
  "check_out": "2025-01-26T11:00:00Z",
  "adults": 2,
  "children": 1,
  "total_amount": 900.0,
  "confirmation_code": "DEF456",
  "special_requests": "Extra bed for child",
  "days_remaining": 3
}
```

### GET `/user/bookings/{booking_id}`
Get specific booking details

**Headers:** `Authorization: Bearer <token>`

**Sample Output:**
```json
{
  "id": "booking_789",
  "room_number": "501",
  "room_type": "Premium Suite",
  "check_in": "2025-01-23T15:00:00Z",
  "check_out": "2025-01-26T11:00:00Z",
  "adults": 2,
  "children": 1,
  "total_amount": 900.0,
  "status": "checked_in",
  "payment_status": "paid",
  "confirmation_code": "DEF456",
  "special_requests": "Extra bed for child",
  "created_at": "2025-01-20T14:30:00Z"
}
```

### GET `/user/dashboard`
Get user dashboard with quick stats

**Headers:** `Authorization: Bearer <token>`

**Sample Output:**
```json
{
  "user_info": {
    "id": "guest_123",
    "full_name": "John Doe",
    "email": "john.doe@example.com"
  },
  "booking_stats": {
    "total_bookings": 5,
    "completed_stays": 4,
    "total_spent": 3250.0,
    "average_booking_value": 650.0
  },
  "current_status": {
    "has_active_booking": true,
    "member_since": "2025-01-23T10:30:00Z"
  },
  "last_updated": "2025-01-23T10:30:00Z"
}
```

### POST `/user/settings/change-password`
Change user password

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "current_password": "oldpassword123",
  "new_password": "newpassword456"
}
```

**Sample Output:**
```json
{
  "message": "Password change requested successfully (demo mode)",
  "timestamp": "2025-01-23T10:30:00Z"
}
```

---

## Admin Routes (`/admin`)

### GET `/admin/dashboard`
Get maintenance dashboard with room status and active alerts

**Headers:** `Authorization: Bearer <admin_token>`

**Sample Output:**
```json
{
  "rooms_status": [
    {
      "room_id": "room_301",
      "room_number": "301",
      "status": "Available",
      "urgency": "Green",
      "last_cleaned": null,
      "maintenance_notes": null,
      "guest_name": null
    },
    {
      "room_id": "room_302",
      "room_number": "302",
      "status": "Maintenance",
      "urgency": "Red",
      "last_cleaned": "2025-01-23T08:00:00Z",
      "maintenance_notes": "AC repair needed",
      "guest_name": "John Doe"
    }
  ],
  "active_alerts": [
    {
      "id": "alert_001",
      "alert_class": "wellness_alert",
      "alert_priority": "High",
      "status": "open",
      "guest_name": "Jane Smith",
      "room_number": "405",
      "title": "Guest Wellness Concern",
      "message": "Guest reported feeling unwell",
      "requires_immediate_attention": true,
      "created_at": "2025-01-23T09:15:00Z"
    }
  ],
  "summary": {
    "rooms": {
      "total": 50,
      "available": 35,
      "occupied": 12,
      "maintenance": 2,
      "out_of_order": 1
    },
    "urgency": {
      "red": 3,
      "amber": 5,
      "green": 42
    },
    "alerts": {
      "total": 8,
      "high_priority": 2,
      "immediate_attention": 1,
      "sentiment_alerts": 3,
      "wellness_alerts": 5
    },
    "last_updated": "2025-01-23T10:30:00Z"
  }
}
```

### GET `/admin/alerts`
Get all alerts with optional filtering

**Headers:** `Authorization: Bearer <admin_token>`

**Query Parameters:**
- `status`: Filter by status (open, closed, under_review)
- `alert_class`: Filter by class (sentiment_alert, wellness_alert)
- `priority`: Filter by priority (High, Mid, Low)
- `limit`: Number of alerts to return (default: 50)

**Sample Output:**
```json
[
  {
    "id": "alert_001",
    "alert_class": "wellness_alert",
    "alert_priority": "High",
    "status": "open",
    "guest_name": "Jane Smith",
    "room_number": "405",
    "title": "Guest Wellness Concern",
    "message": "Guest reported feeling dizzy and nauseous",
    "requires_immediate_attention": true,
    "created_at": "2025-01-23T09:15:00Z"
  }
]
```

### POST `/admin/alerts/{alert_id}/acknowledge`
Acknowledge an alert

**Headers:** `Authorization: Bearer <admin_token>`

**Sample Output:**
```json
{
  "status": "acknowledged",
  "alert_id": "alert_001",
  "acknowledged_by": "admin@hotel.com",
  "acknowledged_at": "2025-01-23T10:30:00Z"
}
```

### POST `/admin/alerts/{alert_id}/resolve`
Resolve an alert with notes

**Headers:** `Authorization: Bearer <admin_token>`

**Sample Input:**
```json
{
  "resolution_notes": "Staff member dispatched, guest provided medical assistance"
}
```

**Sample Output:**
```json
{
  "status": "resolved",
  "alert_id": "alert_001",
  "resolved_by": "admin@hotel.com",
  "resolved_at": "2025-01-23T10:30:00Z",
  "resolution_notes": "Staff member dispatched, guest provided medical assistance"
}
```

### GET `/admin/rooms/status`
Get detailed room status information

**Headers:** `Authorization: Bearer <admin_token>`

**Query Parameters:**
- `urgency_filter`: Filter by urgency (Red, Amber, Green)

**Sample Output:**
```json
{
  "rooms": [
    {
      "room_id": "room_301",
      "room_number": "301",
      "status": "Available",
      "urgency": "Green",
      "last_cleaned": "2025-01-23T08:00:00Z",
      "maintenance_notes": null,
      "guest_name": null
    },
    {
      "room_id": "room_302",
      "room_number": "302",
      "status": "Out of Order",
      "urgency": "Red",
      "last_cleaned": "2025-01-22T10:00:00Z",
      "maintenance_notes": "Plumbing issue - repair scheduled",
      "guest_name": null
    }
  ],
  "summary": {
    "total": 50,
    "red_urgency": 3,
    "amber_urgency": 5,
    "green_urgency": 42
  }
}
```

### GET `/admin/guests`
Get all guests (admin only)

**Headers:** `Authorization: Bearer <admin_token>`

**Query Parameters:**
- `skip`: Number of guests to skip (default: 0)
- `limit`: Number of guests to return (default: 100)

**Sample Output:**
```json
{
  "total": 150,
  "guests": [
    {
      "id": "guest_123",
      "full_name": "John Doe",
      "email": "john.doe@example.com",
      "phone": "+1234567890",
      "created_at": "2025-01-23T10:30:00Z"
    }
  ],
  "skip": 0,
  "limit": 100
}
```

---

## Digital Key Routes (`/digital-key`)

### POST `/digital-key/checkin`
Generate digital key for guest check-in with QR code

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "device_info": {
    "device_id": "iphone_12345",
    "platform": "ios",
    "app_version": "1.0.0"
  }
}
```

**Sample Output:**
```json
{
  "success": true,
  "message": "Check-in successful! Your digital key is ready.",
  "data": {
    "digital_key": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSU...",
    "booking_id": "booking_789",
    "room_info": {
      "room_number": "501",
      "floor": 5,
      "room_type": "Premium Suite",
      "amenities": ["Ocean View", "King Bed", "Free WiFi", "Mini Bar"],
      "check_in": "2025-01-23T15:00:00Z",
      "check_out": "2025-01-26T11:00:00Z"
    },
    "key_expires_at": "2025-01-26T12:00:00Z",
    "instructions": "Show QR code to room door scanner for access"
  }
}
```

### POST `/digital-key/verify-key`
Verify digital key for room access (used by door scanners)

**Sample Input:**
```json
{
  "digital_key": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "room_number": "501",
  "access_type": "room_entry",
  "scanner_id": "scanner_floor5_001"
}
```

**Sample Output:**
```json
{
  "valid": true,
  "access_granted": true,
  "guest_name": "John Doe",
  "room_number": "501",
  "message": "Access granted - Welcome, John!",
  "expires_in": "2 days",
  "checkout_time": "2025-01-26T11:00:00Z"
}
```

### POST `/digital-key/checkout`
Process guest checkout and invalidate digital key

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "digital_key": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "feedback": {
    "rating": 5,
    "comments": "Great stay, excellent service!",
    "recommend": true
  }
}
```

**Sample Output:**
```json
{
  "success": true,
  "message": "Checkout completed successfully. Thank you for staying with us!",
  "data": {
    "checkout_time": "2025-01-26T10:30:00Z",
    "final_bill": {
      "room_charges": 750.0,
      "service_charges": 0.0,
      "taxes": 75.0,
      "total": 825.0,
      "currency": "USD"
    },
    "stay_summary": {
      "room_number": "501",
      "nights": 3,
      "guest_name": "John Doe"
    },
    "key_invalidated": true,
    "loyalty_points_earned": 825,
    "receipt_url": "https://receipts.hotel.com/booking_789"
  }
}
```

### GET `/digital-key/key-status`
Check the current status and validity of a digital key

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
- `digital_key`: JWT digital key string

**Sample Output:**
```json
{
  "valid": true,
  "guest_name": "John Doe",
  "room_number": "501",
  "expires_at": "2025-01-26T12:00:00Z",
  "expires_in": "2 days",
  "permissions": ["room_access", "hotel_services"],
  "key_version": 1
}
```

### POST `/digital-key/regenerate-key`
Generate a new digital key (invalidates the previous one)

**Headers:** `Authorization: Bearer <token>`

**Sample Input:**
```json
{
  "device_info": {
    "device_id": "android_54321",
    "platform": "android",
    "app_version": "1.0.0"
  }
}
```

**Sample Output:**
```json
{
  "success": true,
  "message": "Check-in successful! Your digital key is ready.",
  "data": {
    "digital_key": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSU...",
    "booking_id": "booking_789",
    "room_info": {
      "room_number": "501",
      "floor": 5,
      "room_type": "Premium Suite",
      "amenities": ["Ocean View", "King Bed", "Free WiFi", "Mini Bar"],
      "check_in": "2025-01-23T15:00:00Z",
      "check_out": "2025-01-26T11:00:00Z"
    },
    "key_expires_at": "2025-01-26T12:00:00Z",
    "instructions": "Show QR code to room door scanner for access"
  }
}
```

---

## Error Responses

All endpoints may return these standard error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting
- Guest users: 100 requests per minute
- Admin users: 500 requests per minute
- Chat endpoints: 20 requests per minute per user

## Response Headers
All responses include:
- `Content-Type: application/json`
- `X-Request-ID: <unique_request_id>`
- `X-RateLimit-Remaining: <remaining_requests>`