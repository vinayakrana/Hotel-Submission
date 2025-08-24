# Digital Key Card System - Complete Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [User Flow](#user-flow)
3. [UI/UX Design](#uiux-design)
4. [Data Flow](#data-flow)
5. [Technical Architecture](#technical-architecture)
6. [API Specifications](#api-specifications)
7. [Security Considerations](#security-considerations)
8. [Error Handling](#error-handling)

---

## System Overview

### **Purpose**
Revolutionary digital key card system that replaces physical room keys with JWT-based QR codes, providing seamless check-in/check-out experience and secure room access.

### **Key Features**
- ✅ **Digital Key Generation**: JWT-based secure keys
- ✅ **QR Code Integration**: Scannable room access
- ✅ **Automated Check-in/Check-out**: Mobile-first experience
- ✅ **Real-time Validation**: Instant key verification
- ✅ **Security**: Encrypted tokens with expiration
- ✅ **Access Logging**: Complete audit trail

---

## User Flow

### **1. Pre-Arrival Phase**
```
Guest Download App → Login → View Booking Details → Wait for Check-in Time
```

**User Actions:**
- Download hotel mobile app
- Login with booking confirmation or email
- View upcoming booking details
- Receive push notification when check-in becomes available

**System State:**
- Booking status: "confirmed"
- Check-in button: Disabled with countdown timer
- Room information: Visible but access pending

### **2. Check-in Flow**
```
Check-in Available → Tap Check-in → Generate Digital Key → Receive QR Code → Room Access
```

**Detailed Steps:**
1. **Check-in Becomes Available** (3:00 PM on arrival day)
   - Push notification: "Check-in now available!"
   - Check-in button becomes active and highlighted
   
2. **Tap Check-in Button**
   - Loading screen: "Processing your check-in..."
   - System validates booking and generates digital key
   
3. **Digital Key Generated**
   - Success animation
   - Large QR code display
   - Room details (number, floor, amenities)
   - Key expiration time shown
   
4. **Key Actions Available**
   - Save to Apple/Google Wallet
   - Share with family members
   - Screenshot (with security warnings)
   - Set as lock screen widget

### **3. Active Stay Flow**
```
Key Generated → Room Access → Hotel Services → Concierge Chat → Prepare Checkout
```

**Daily Usage:**
- **Room Entry**: Open app → QR code auto-displays → Scan at door
- **Hotel Services**: Show QR at restaurant/spa → Staff verification
- **Concierge**: Chat with AI using room context
- **Room Service**: Order with pre-filled room number

### **4. Checkout Flow**
```
Checkout Request → Bill Review → Rate Stay → Confirm → Key Expires → Receipt
```

**Checkout Steps:**
1. **Initiate Checkout**
   - Tap "Check Out" button
   - Option for early/late checkout
   
2. **Bill Review**
   - Itemized charges
   - Room rate, services, taxes
   - Payment confirmation
   
3. **Feedback Collection**
   - Star rating (1-5)
   - Optional comment
   - Photo upload for issues
   
4. **Final Confirmation**
   - Thank you message
   - Digital receipt
   - QR code grays out (expired)
   - Rebook suggestions

### **5. Error Recovery Flows**

**Early Arrival:**
```
Tap Check-in → "Early Arrival Detected" → Show Available Time → Set Reminder
```

**No Booking Found:**
```
Login → No Booking Message → Contact Front Desk → Phone/Chat Options
```

**Key Lost/Expired:**
```
Key Access Fail → "Generate New Key" → Biometric Verification → New QR Code
```

---

## UI/UX Design

### **Design Principles**
- **Mobile-First**: Optimized for smartphone usage
- **One-Tap Access**: Minimize steps to room entry
- **Visual Clarity**: High contrast QR codes for reliable scanning
- **Offline Capable**: Key works without internet connection
- **Accessibility**: WCAG 2.1 AA compliant

### **Screen Layouts**

#### **A) Dashboard Screen**
```
┌─────────────────────────┐
│  🏨 Hotel Paradise      │
│                         │
│  Welcome, John Doe      │
│                         │
│  ┌─────────────────────┐ │
│  │   🔑 Digital Key    │ │
│  │   [QR CODE HERE]    │ │
│  │   Room 302, Floor 3 │ │
│  │   Expires: Jan 26   │ │
│  └─────────────────────┘ │
│                         │
│  📱 Share Key   💾 Save │
│                         │
│  Quick Actions:         │
│  🍽️ Room Service        │
│  🧹 Housekeeping        │
│  💬 Concierge Chat      │
│  📊 Check Out           │
└─────────────────────────┘
```

#### **B) Check-in Screen**
```
┌─────────────────────────┐
│  ✅ Check-in Successful │
│                         │
│  🎉 Welcome to Room 302 │
│                         │
│  ┌─────────────────────┐ │
│  │ [LARGE QR CODE]     │ │
│  │                     │ │
│  │ Scan at room door   │ │
│  └─────────────────────┘ │
│                         │
│  Room Details:          │
│  🏨 Deluxe Suite        │
│  🌊 Ocean View          │
│  🛏️ King Bed            │
│  📶 Free WiFi           │
│                         │
│  [Continue to Room]     │
└─────────────────────────┘
```

#### **C) Room Access Screen**
```
┌─────────────────────────┐
│  🔓 Room Access         │
│                         │
│  Hold near door scanner │
│                         │
│  ┌─────────────────────┐ │
│  │                     │ │
│  │   [AUTO QR CODE]    │ │
│  │                     │ │
│  │  Room 302, Floor 3  │ │
│  └─────────────────────┘ │
│                         │
│  🔋 Key Active          │
│  ⏰ Expires: 2 days     │
│                         │
│  Having trouble?        │
│  📞 Call Front Desk     │
└─────────────────────────┘
```

### **Visual Design Elements**

#### **Color Scheme**
- **Primary**: Hotel brand colors
- **Success**: Green (#10B981) for active keys
- **Warning**: Amber (#F59E0B) for expiring keys
- **Error**: Red (#EF4444) for expired/invalid keys
- **Neutral**: Gray (#6B7280) for inactive elements

#### **Typography**
- **Headers**: Bold, clear sans-serif (Inter/SF Pro)
- **Body Text**: Regular weight, high contrast
- **Key Info**: Monospace for confirmation codes
- **QR Labels**: Small but readable guides

#### **Iconography**
- **Key Icon**: 🔑 for digital keys
- **QR Icon**: 📱 for scanning actions
- **Security**: 🛡️ for security features
- **Time**: ⏰ for expiration warnings
- **Success**: ✅ for completed actions

### **Interaction Design**

#### **Gestures & Navigation**
- **Pull-to-refresh**: Update key status
- **Long press QR**: Show sharing options
- **Shake to access**: Emergency front desk contact
- **Voice commands**: "Hey Siri, show room key"

#### **Animations**
- **Key Generation**: Smooth fade-in with success animation
- **QR Code Display**: Scale-up with glow effect
- **Status Changes**: Color transitions for key states
- **Loading States**: Progressive indicators

#### **Haptic Feedback**
- **Key Generated**: Success haptic
- **Access Granted**: Confirmation vibration
- **Key Expired**: Error haptic pattern
- **Button Taps**: Light feedback

---

## Data Flow

### **1. System Architecture Data Flow**
```
Mobile App ↔ API Gateway ↔ Authentication Service
    ↓              ↓               ↓
QR Generator   Business Logic   JWT Service
    ↓              ↓               ↓
Local Storage  ↔ Supabase DB ↔ Redis Cache
    ↓              ↓               ↓
Door Scanners ← Access Logs → Monitoring
```

### **2. Check-in Data Flow**
```mermaid
sequenceDiagram
    participant User as Mobile App
    participant API as API Server
    participant Auth as Auth Service
    participant DB as Supabase
    participant JWT as JWT Service
    participant QR as QR Generator

    User->>API: POST /checkin (email/token)
    API->>Auth: Validate user authentication
    Auth-->>API: User verified
    API->>DB: Query guest & booking data
    DB-->>API: Guest + Active booking
    API->>API: Validate booking dates
    API->>JWT: Generate digital key
    JWT-->>API: Signed JWT token
    API->>DB: Update booking status
    API->>QR: Generate QR code data
    QR-->>API: QR code string
    API-->>User: Digital key + QR + room info
    User->>User: Display QR & save locally
```

### **3. Room Access Data Flow**
```mermaid
sequenceDiagram
    participant Door as Door Scanner
    participant API as API Server
    participant JWT as JWT Service
    participant DB as Supabase
    participant Cache as Redis

    Door->>API: POST /verify-key (jwt_token, room)
    API->>Cache: Check blacklist
    Cache-->>API: Key status
    API->>JWT: Decode & verify JWT
    JWT-->>API: Payload + validation
    API->>API: Check room & time validity
    API->>DB: Log access attempt
    API-->>Door: Access granted/denied
    Door->>Door: Lock/unlock mechanism
```

### **4. Checkout Data Flow**
```mermaid
sequenceDiagram
    participant User as Mobile App
    participant API as API Server
    participant JWT as JWT Service
    participant DB as Supabase
    participant Billing as Billing Service

    User->>API: POST /checkout (digital_key)
    API->>JWT: Decode booking info
    JWT-->>API: Booking details
    API->>DB: Get booking charges
    DB-->>API: Itemized bill
    API->>Billing: Process final payment
    Billing-->>API: Payment confirmation
    API->>DB: Update booking status
    API->>Cache: Blacklist digital key
    API-->>User: Checkout success + receipt
    User->>User: Expire key locally
```

### **5. Data Models**

#### **Digital Key JWT Structure**
```json
{
  "header": {
    "alg": "HS256",
    "typ": "JWT"
  },
  "payload": {
    "iss": "hotel-system",
    "sub": "guest_uuid",
    "aud": "room_access",
    "exp": 1706275200,
    "iat": 1706188800,
    "jti": "key_uuid",
    "guest_id": "guest-uuid-123",
    "booking_id": "booking-uuid-456",
    "room_number": "302",
    "guest_name": "John Doe",
    "check_in": "2025-01-23T15:00:00Z",
    "check_out": "2025-01-26T11:00:00Z",
    "permissions": ["room_access", "hotel_services"],
    "key_version": 1,
    "device_id": "device-fingerprint"
  }
}
```

#### **Database Tables Interaction**
```sql
-- Key generation flow
SELECT * FROM guests WHERE email = ?
SELECT * FROM bookings WHERE guest_id = ? AND status = 'confirmed' ORDER BY created_at DESC LIMIT 1
UPDATE bookings SET status = 'checked_in', checked_in_at = NOW() WHERE id = ?

-- Access verification flow  
INSERT INTO access_logs (guest_id, booking_id, room_number, action, success, timestamp)
SELECT * FROM bookings WHERE id = ? AND status = 'checked_in'

-- Checkout flow
UPDATE bookings SET status = 'checked_out', checked_out_at = NOW() WHERE id = ?
INSERT INTO key_blacklist (jwt_id, blacklisted_at) VALUES (?, NOW())
```

---

## Technical Architecture

### **Backend Components**

#### **1. API Endpoints**
- `POST /api/v1/checkin` - Generate digital key
- `POST /api/v1/checkout` - Process checkout
- `POST /api/v1/verify-key` - Validate room access
- `GET /api/v1/key-status` - Check key validity
- `POST /api/v1/regenerate-key` - Issue new key

#### **2. Services**
- **AuthService**: User authentication & JWT management
- **BookingService**: Booking validation & status updates
- **KeyService**: Digital key generation & verification
- **AccessService**: Room access logging & monitoring
- **QRService**: QR code generation & formatting

#### **3. Database Schema**
```sql
-- Enhanced bookings table
ALTER TABLE bookings ADD COLUMN digital_key_id VARCHAR(255);
ALTER TABLE bookings ADD COLUMN key_issued_at TIMESTAMP;
ALTER TABLE bookings ADD COLUMN key_expires_at TIMESTAMP;

-- Access logging
CREATE TABLE access_logs (
  id UUID PRIMARY KEY,
  guest_id UUID REFERENCES guests(id),
  booking_id UUID REFERENCES bookings(id),
  room_number VARCHAR(10),
  action VARCHAR(50),
  success BOOLEAN,
  error_message TEXT,
  device_info JSONB,
  timestamp TIMESTAMP DEFAULT NOW()
);

-- Key blacklist for security
CREATE TABLE key_blacklist (
  jwt_id VARCHAR(255) PRIMARY KEY,
  guest_id UUID REFERENCES guests(id),
  reason VARCHAR(100),
  blacklisted_at TIMESTAMP DEFAULT NOW()
);
```

### **Frontend Architecture**

#### **1. State Management**
```typescript
interface KeyState {
  digitalKey: string | null;
  qrCode: string | null;
  isActive: boolean;
  expiresAt: Date | null;
  roomInfo: RoomInfo | null;
  bookingStatus: BookingStatus;
}

interface RoomInfo {
  roomNumber: string;
  floor: number;
  roomType: string;
  amenities: string[];
}
```

#### **2. Components Structure**
```
components/
├── DigitalKey/
│   ├── KeyCard.tsx        # Main key display
│   ├── QRCode.tsx         # QR code generator
│   ├── KeyStatus.tsx      # Status indicators
│   └── KeyActions.tsx     # Share, save actions
├── CheckIn/
│   ├── CheckInFlow.tsx    # Check-in process
│   ├── RoomDetails.tsx    # Room information
│   └── KeyGeneration.tsx  # Key creation UI
└── Checkout/
    ├── CheckoutFlow.tsx   # Checkout process
    ├── BillReview.tsx     # Bill display
    └── Feedback.tsx       # Rating system
```

---

## API Specifications

### **1. Check-in Endpoint**
```typescript
POST /api/v1/checkin

Request:
{
  "guest_email": "john@example.com",
  "device_info": {
    "device_id": "unique-device-id",
    "platform": "ios",
    "app_version": "1.2.0"
  }
}

Response (Success):
{
  "success": true,
  "message": "Check-in successful",
  "data": {
    "digital_key": "jwt-token-here",
    "qr_code": "qr-code-data-string",
    "booking_id": "booking-uuid",
    "room_info": {
      "room_number": "302",
      "floor": 3,
      "room_type": "Deluxe Suite",
      "amenities": ["Ocean View", "King Bed", "Mini Bar"],
      "check_in": "2025-01-23T15:00:00Z",
      "check_out": "2025-01-26T11:00:00Z"
    },
    "key_expires_at": "2025-01-26T12:00:00Z",
    "instructions": "Show QR code to room door scanner"
  }
}

Response (Early Arrival):
{
  "success": false,
  "error": "early_arrival",
  "message": "Check-in available from Jan 25, 3:00 PM",
  "data": {
    "can_checkin": false,
    "available_from": "2025-01-25T15:00:00Z",
    "booking_details": {
      "room_number": "302",
      "guest_name": "John Doe"
    }
  }
}
```

### **2. Room Access Verification**
```typescript
POST /api/v1/verify-key

Request:
{
  "digital_key": "jwt-token-here",
  "room_number": "302",
  "access_type": "room_entry",
  "scanner_id": "door-scanner-001"
}

Response (Success):
{
  "valid": true,
  "access_granted": true,
  "guest_name": "John Doe",
  "room_number": "302",
  "message": "Access granted - Welcome!",
  "expires_in": "2 days",
  "access_log_id": "log-uuid"
}

Response (Denied):
{
  "valid": false,
  "access_granted": false,
  "error": "key_expired",
  "message": "Digital key has expired",
  "support_contact": "+1-555-0123"
}
```

### **3. Checkout Endpoint**
```typescript
POST /api/v1/checkout

Request:
{
  "digital_key": "jwt-token-here",
  "feedback": {
    "rating": 5,
    "comment": "Excellent stay!"
  }
}

Response:
{
  "success": true,
  "message": "Checkout completed successfully",
  "data": {
    "checkout_time": "2025-01-26T10:30:00Z",
    "final_bill": {
      "room_charges": 750.00,
      "service_charges": 125.50,
      "taxes": 87.56,
      "total": 963.06,
      "currency": "USD"
    },
    "receipt_url": "https://receipts.hotel.com/uuid",
    "loyalty_points_earned": 963,
    "key_invalidated": true
  }
}
```

---

## Security Considerations

### **1. JWT Security**
- **Strong Secret**: 256-bit random secret key
- **Short Expiration**: Keys expire at checkout time
- **Unique JTI**: Each key has unique identifier
- **Device Binding**: Optionally tied to device fingerprint

### **2. Key Management**
- **Blacklist System**: Invalidated keys stored in Redis
- **Key Rotation**: New key invalidates previous one
- **Secure Storage**: Keys encrypted in mobile app
- **Network Security**: HTTPS only, certificate pinning

### **3. Access Control**
- **Room Validation**: Key only works for assigned room
- **Time Bounds**: Key only valid during stay period
- **Audit Logging**: All access attempts logged
- **Rate Limiting**: Prevent brute force attacks

### **4. Privacy Protection**
- **Data Minimization**: Only essential data in JWT
- **PII Protection**: No sensitive data in QR code
- **Screen Recording**: Block screenshots in secure areas
- **Biometric Gate**: Optional biometric unlock

---

## Error Handling

### **1. User-Friendly Error Messages**

#### **Check-in Errors**
```typescript
const checkinErrors = {
  no_booking: "No booking found. Please contact front desk at (555) 123-4567",
  early_arrival: "Check-in available starting {{time}}. We'll notify you!",
  already_checked_in: "You're already checked in! Your room key is ready.",
  booking_cancelled: "This booking was cancelled. Please contact front desk.",
  payment_pending: "Payment required before check-in. Please settle your bill."
}
```

#### **Room Access Errors**
```typescript
const accessErrors = {
  key_expired: "Your room key has expired. Please check out or extend your stay.",
  wrong_room: "This key is for room {{correct_room}}, not {{attempted_room}}.",
  key_invalid: "Invalid room key. Please generate a new one.",
  scanner_offline: "Door scanner offline. Please contact housekeeping.",
  key_blacklisted: "This key has been deactivated. Please get a new one."
}
```

### **2. Fallback Mechanisms**
- **Offline Mode**: Cached key works for 24 hours
- **Manual Override**: Staff can manually verify guests
- **Backup Access**: Traditional key cards as fallback
- **Emergency Access**: 24/7 front desk support

### **3. Recovery Flows**
- **Lost Key**: Biometric verification → new key
- **Expired Key**: Extend stay → regenerate key
- **Wrong Room**: Show correct room number
- **Scanner Issues**: Alternative entry methods

This comprehensive documentation provides the complete foundation for implementing the digital key card system. The system prioritizes security, user experience, and operational efficiency while maintaining fallback options for edge cases.