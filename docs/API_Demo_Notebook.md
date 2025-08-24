# Hotel AI Concierge API Demo Notebook

This notebook demonstrates the complete API flow from health checks to guest interactions with the Hotel AI Concierge system.

## Prerequisites

- Backend server running on `http://localhost:8000`
- Python environment with `requests` library
- Valid guest account for authentication

## Table of Contents

1. [Health Check Endpoints](#1-health-check-endpoints)
2. [Authentication Flow](#2-authentication-flow)
3. [Chat System Demonstrations](#3-chat-system-demonstrations)
4. [QR Digital Key System](#4-qr-digital-key-system)
5. [Complete User Journey](#5-complete-user-journey)

---

## 1. Health Check Endpoints

### 1.1 Basic Health Check

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Basic health check
response = requests.get(f"{BASE_URL}/health")
print("Basic Health Check:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

**Expected Output:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-23T10:30:00Z",
  "service": "hotel-ai-concierge-api",
  "version": "1.0.0"
}
```

### 1.2 Detailed Health Check

```python
# Detailed health check
response = requests.get(f"{BASE_URL}/health/detailed")
print("\nDetailed Health Check:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

**Expected Output:**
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
  }
}
```

### 1.3 Readiness Probe

```python
# Readiness probe
response = requests.get(f"{BASE_URL}/health/ready")
print("\nReadiness Probe:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

**Expected Output:**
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

---

## 2. Authentication Flow

### 2.1 Guest Registration

```python
# Guest registration
guest_data = {
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890"
}

response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=guest_data)
print("Guest Registration:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# Store the access token for future requests
if response.status_code == 200:
    guest_token = response.json()["access_token"]
    print(f"\n✅ Guest token obtained: {guest_token[:50]}...")
```

**Expected Output:**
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

### 2.2 Guest Login

```python
# Guest login
login_data = {
    "email": "john.doe@example.com"
}

response = requests.post(f"{BASE_URL}/api/v1/auth/login/guest", json=login_data)
print("\nGuest Login:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# Update token if needed
if response.status_code == 200:
    guest_token = response.json()["access_token"]
```

### 2.3 Admin Login

```python
# Admin login
admin_data = {
    "email": "admin@hotel.com",
    "username": "admin"
}

response = requests.post(f"{BASE_URL}/api/v1/auth/login/admin", json=admin_data)
print("\nAdmin Login:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.status_code == 200:
    admin_token = response.json()["access_token"]
    print(f"\n✅ Admin token obtained: {admin_token[:50]}...")
```

### 2.4 Get Current User Info

```python
# Get current guest info
headers = {"Authorization": f"Bearer {guest_token}"}
response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
print("\nCurrent Guest Info:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

---

## 3. Chat System Demonstrations

### 3.1 Simple Chat Message

```python
# Simple chat message
chat_data = {
    "message": "What time is breakfast served?",
    "context": {
        "location": "lobby"
    }
}

headers = {"Authorization": f"Bearer {guest_token}"}
response = requests.post(f"{BASE_URL}/api/v1/chat/message", json=chat_data, headers=headers)
print("Simple Chat Response:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

**Expected Output:**
```json
{
  "response": "Breakfast is served daily from 6:30 AM to 10:30 AM in our main restaurant. We offer both continental and à la carte options.",
  "provider": "openai",
  "model": "gpt-4",
  "timestamp": "2025-01-23T10:30:00Z",
  "guest_id": "guest_123"
}
```

### 3.2 Detailed Chat with Multi-Agent Analysis

```python
# Detailed chat with wellness monitoring
chat_data = {
    "message": "I'm feeling stressed about my presentation tomorrow",
    "context": {
        "room_number": "302"
    }
}

response = requests.post(f"{BASE_URL}/api/v1/chat/message/detailed", json=chat_data, headers=headers)
print("\nDetailed Chat with Wellness Analysis:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

**Expected Output:**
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

### 3.3 Direct AI Chat

```python
# Direct AI chat
chat_data = {
    "message": "Can you help me book a spa appointment?"
}

response = requests.post(f"{BASE_URL}/api/v1/chat/ai", json=chat_data, headers=headers)
print("\nDirect AI Chat:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

### 3.4 Room Availability Inquiry

```python
# Room inquiry
room_data = {
    "check_in_date": "2025-02-15",
    "check_out_date": "2025-02-18",
    "guests": 2,
    "preferences": {
        "room_type": "deluxe",
        "view": "ocean"
    }
}

response = requests.post(f"{BASE_URL}/api/v1/chat/room-inquiry", json=room_data, headers=headers)
print("\nRoom Availability Inquiry:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

### 3.5 Chat System Status

```python
# Check chat system status
response = requests.get(f"{BASE_URL}/api/v1/chat/status")
print("\nChat System Status:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

---

## 4. QR Digital Key System

### Flow Diagram

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌──────────────┐
│   Guest     │    │   Mobile     │    │  Backend    │    │ Door Scanner │
│ Arrives     │    │    App       │    │   API       │    │              │
└─────┬───────┘    └──────┬───────┘    └─────┬───────┘    └──────┬───────┘
      │                   │                  │                   │
      │ 1. Check-in       │                  │                   │
      ├──────────────────▶│                  │                   │
      │                   │ 2. POST /checkin │                   │
      │                   ├─────────────────▶│                   │
      │                   │                  │ 3. Generate JWT   │
      │                   │                  │    & QR Code     │
      │                   │ 4. Digital Key   │                   │
      │                   │    + QR Code     │                   │
      │                   │◀─────────────────┤                   │
      │ 5. Show QR Code   │                  │                   │
      │◀──────────────────┤                  │                   │
      │                   │                  │                   │
      │ 6. Scan QR at Door│                  │                   │
      ├─────────────────────────────────────────────────────────▶│
      │                   │                  │                   │
      │                   │                  │ 7. Verify Key     │
      │                   │                  │◀──────────────────┤
      │                   │                  │                   │
      │                   │                  │ 8. Access Result  │
      │                   │                  │──────────────────▶│
      │ 9. Door Opens     │                  │                   │
      │◀─────────────────────────────────────────────────────────┤
```

### 4.1 Digital Key Check-in

```python
# Check-in to get digital key
checkin_data = {
    "device_info": {
        "device_id": "demo_device_12345",
        "platform": "ios",
        "app_version": "1.0.0"
    }
}

response = requests.post(f"{BASE_URL}/api/v1/digital-key/checkin", json=checkin_data, headers=headers)
print("Digital Key Check-in:")
print(f"Status: {response.status_code}")

if response.status_code == 200:
    checkin_result = response.json()
    print(f"Response: {json.dumps(checkin_result, indent=2)}")
    
    # Store the digital key for future use
    digital_key = checkin_result["data"]["digital_key"]
    qr_code = checkin_result["data"]["qr_code"]
    room_number = checkin_result["data"]["room_info"]["room_number"]
    
    print(f"\n✅ Digital key obtained for room {room_number}")
    print(f"QR Code: {qr_code[:50]}...")
else:
    error_result = response.json()
    print(f"Error: {json.dumps(error_result, indent=2)}")
```

### 4.2 QR Key Verification (Door Scanner Simulation)

```python
# Simulate door scanner verification
verify_data = {
    "digital_key": digital_key,
    "room_number": room_number,
    "access_type": "room_entry",
    "scanner_id": f"scanner_floor{room_number[0]}_001"
}

response = requests.post(f"{BASE_URL}/api/v1/digital-key/verify-key", json=verify_data)
print("\nQR Key Verification (Door Scanner):")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.json().get("access_granted"):
    print("🔓 ACCESS GRANTED - Door would open!")
else:
    print("🔒 ACCESS DENIED - Door remains locked")
```

### 4.3 Key Status Check

```python
# Check key status
params = {"digital_key": digital_key}
response = requests.get(f"{BASE_URL}/api/v1/digital-key/key-status", params=params, headers=headers)
print("\nDigital Key Status:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

### 4.4 Key Regeneration

```python
# Regenerate key (if lost or compromised)
regen_data = {
    "device_info": {
        "device_id": "new_device_67890",
        "platform": "android",
        "app_version": "1.0.0"
    }
}

response = requests.post(f"{BASE_URL}/api/v1/digital-key/regenerate-key", json=regen_data, headers=headers)
print("\nKey Regeneration:")
print(f"Status: {response.status_code}")

if response.status_code == 200:
    new_key_result = response.json()
    new_digital_key = new_key_result["data"]["digital_key"]
    print(f"✅ New digital key generated: {new_digital_key[:50]}...")
```

### 4.5 Digital Key Checkout

```python
# Checkout with digital key
checkout_data = {
    "digital_key": digital_key,
    "feedback": {
        "rating": 5,
        "comments": "Excellent stay! The digital key system was very convenient.",
        "recommend": True,
        "highlight": "Seamless check-in process"
    }
}

response = requests.post(f"{BASE_URL}/api/v1/digital-key/checkout", json=checkout_data, headers=headers)
print("\nDigital Key Checkout:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.status_code == 200:
    print("✅ Checkout completed successfully!")
    print("🔑 Digital key has been invalidated")
```

---

## 5. Complete User Journey

### 5.1 End-to-End Scenario

```python
def complete_user_journey():
    """Demonstrate a complete user journey from registration to checkout"""
    
    print("=" * 60)
    print("COMPLETE USER JOURNEY DEMONSTRATION")
    print("=" * 60)
    
    # Step 1: Health Check
    print("\n🏥 Step 1: System Health Check")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✅ System is healthy")
    else:
        print("❌ System health check failed")
        return
    
    # Step 2: Guest Registration
    print("\n👤 Step 2: Guest Registration")
    guest_data = {
        "full_name": "Alice Johnson",
        "email": "alice.johnson@example.com",
        "phone": "+1987654321"
    }
    response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=guest_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✅ Guest registered successfully")
    else:
        print("❌ Registration failed")
        return
    
    # Step 3: Digital Check-in
    print("\n🔑 Step 3: Digital Check-in")
    headers = {"Authorization": f"Bearer {token}"}
    checkin_data = {"device_info": {"device_id": "alice_phone", "platform": "ios"}}
    response = requests.post(f"{BASE_URL}/api/v1/digital-key/checkin", json=checkin_data, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        digital_key = result["data"]["digital_key"]
        room_number = result["data"]["room_info"]["room_number"]
        print(f"✅ Checked in to room {room_number}")
    else:
        print("❌ Check-in failed")
        return
    
    # Step 4: AI Chat Interaction
    print("\n💬 Step 4: Chat with AI Concierge")
    chat_data = {"message": "What are the hotel amenities?"}
    response = requests.post(f"{BASE_URL}/api/v1/chat/ai", json=chat_data, headers=headers)
    if response.status_code == 200:
        ai_response = response.json()["response"]
        print(f"✅ AI Response: {ai_response[:100]}...")
    
    # Step 5: Room Access Simulation
    print("\n🚪 Step 5: Room Access Verification")
    verify_data = {
        "digital_key": digital_key,
        "room_number": room_number,
        "access_type": "room_entry"
    }
    response = requests.post(f"{BASE_URL}/api/v1/digital-key/verify-key", json=verify_data)
    if response.json().get("access_granted"):
        print("✅ Room access granted")
    
    # Step 6: Wellness Check
    print("\n🏥 Step 6: Wellness Monitoring")
    chat_data = {"message": "I'm feeling a bit dizzy"}
    response = requests.post(f"{BASE_URL}/api/v1/chat/message/detailed", json=chat_data, headers=headers)
    if response.status_code == 200:
        wellness_alert = response.json().get("wellness_alert")
        if wellness_alert:
            print(f"✅ Wellness alert generated: {wellness_alert['level']}")
    
    # Step 7: Checkout
    print("\n📝 Step 7: Digital Checkout")
    checkout_data = {
        "digital_key": digital_key,
        "feedback": {"rating": 5, "comments": "Great stay!"}
    }
    response = requests.post(f"{BASE_URL}/api/v1/digital-key/checkout", json=checkout_data, headers=headers)
    if response.status_code == 200:
        print("✅ Checkout completed successfully")
    
    print("\n🎉 JOURNEY COMPLETED SUCCESSFULLY!")
    print("=" * 60)

# Run the complete journey
complete_user_journey()
```

---

## 6. Error Scenarios & Edge Cases

### 6.1 Invalid Token Handling

```python
# Test with invalid token
invalid_headers = {"Authorization": "Bearer invalid_token_here"}
response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=invalid_headers)
print("Invalid Token Test:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

### 6.2 Expired Key Verification

```python
# Test with expired digital key (simulation)
expired_key = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJleHAiOjE2NDA5OTUyMDB9.expired"
verify_data = {
    "digital_key": expired_key,
    "room_number": "501",
    "access_type": "room_entry"
}
response = requests.post(f"{BASE_URL}/api/v1/digital-key/verify-key", json=verify_data)
print("Expired Key Test:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

### 6.3 Wrong Room Access Attempt

```python
# Test access to wrong room
verify_data = {
    "digital_key": digital_key,
    "room_number": "999",  # Wrong room
    "access_type": "room_entry"
}
response = requests.post(f"{BASE_URL}/api/v1/digital-key/verify-key", json=verify_data)
print("Wrong Room Access Test:")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

---

## 7. Performance & Load Testing

```python
import time
import threading
from concurrent.futures import ThreadPoolExecutor

def performance_test():
    """Basic performance test for health endpoint"""
    
    start_time = time.time()
    success_count = 0
    error_count = 0
    
    def make_request():
        nonlocal success_count, error_count
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                success_count += 1
            else:
                error_count += 1
        except:
            error_count += 1
    
    # Run 50 concurrent requests
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(make_request) for _ in range(50)]
        for future in futures:
            future.result()
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"\nPerformance Test Results:")
    print(f"Total Requests: 50")
    print(f"Successful: {success_count}")
    print(f"Failed: {error_count}")
    print(f"Total Time: {total_time:.2f} seconds")
    print(f"Requests/Second: {50/total_time:.2f}")

# Run performance test
performance_test()
```

---

## Summary

This notebook demonstrated:

1. ✅ **Health Endpoints**: Basic, detailed, and readiness checks
2. ✅ **Authentication**: Registration, login, and token management
3. ✅ **Chat System**: Simple, detailed, and AI direct interactions
4. ✅ **QR Digital Keys**: Complete check-in to checkout flow
5. ✅ **Error Handling**: Invalid tokens, expired keys, wrong room access
6. ✅ **Performance**: Basic load testing capabilities

The Hotel AI Concierge API provides a comprehensive platform for seamless guest experiences with intelligent chat capabilities and secure digital key management.