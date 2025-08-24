c# AI-Powered Hotel Concierge - UI/UX Design Document
**Version:** 1.0  
**Date:** August 20, 2025  
**Document Type:** Design System & Implementation Guide

---

## 1. Executive Summary

This design document provides comprehensive guidelines for implementing the AI-Powered Hotel Concierge interface. The design philosophy emphasizes **simplicity, accessibility, and cultural sensitivity** while maintaining a premium, modern aesthetic that appeals to our diverse user base across India and global markets.

### Core Design Principles
- **Minimal Cognitive Load**: Every interaction should require minimal thinking
- **Progressive Disclosure**: Show only what's needed, when it's needed
- **Mobile-First**: 75% of users will interact via mobile devices
- **Culturally Adaptive**: Design adapts to user's cultural context
- **Accessibility-First**: WCAG 2.1 AA compliance minimum

---

## 2. Design System Foundation

### 2.1 Color Palette

#### Primary Colors
```css
--primary-600: #2563EB  /* Royal Blue - Primary Actions */
--primary-500: #3B82F6  /* Interactive Elements */
--primary-100: #EFF6FF  /* Backgrounds */

--accent-gold: #F59E0B  /* Premium/Upsell Features */
--accent-green: #10B981 /* Success States */
--accent-red: #EF4444   /* Error/Critical */
```

#### Neutral Colors
```css
--neutral-900: #111827  /* Primary Text */
--neutral-700: #374151  /* Secondary Text */
--neutral-500: #6B7280  /* Tertiary/Disabled */
--neutral-200: #E5E7EB  /* Borders */
--neutral-50: #F9FAFB   /* Background */
--white: #FFFFFF        /* Cards/Modals */
```

#### Dark Mode (Auto-switch based on device preference)
```css
--dark-bg: #0F172A
--dark-surface: #1E293B
--dark-text-primary: #F1F5F9
--dark-text-secondary: #CBD5E1
```

### 2.2 Typography

#### Font Stack
```css
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', sans-serif;
/* Noto Sans for Devanagari script support */
```

#### Type Scale
```css
--text-xs: 0.75rem    /* 12px - Captions */
--text-sm: 0.875rem   /* 14px - Secondary text */
--text-base: 1rem     /* 16px - Body text */
--text-lg: 1.125rem   /* 18px - Subheadings */
--text-xl: 1.25rem    /* 20px - Section headers */
--text-2xl: 1.5rem    /* 24px - Page titles */
--text-3xl: 1.875rem  /* 30px - Hero text */
```

### 2.3 Spacing System
Use 8px grid system:
```css
--space-1: 0.25rem  /* 4px */
--space-2: 0.5rem   /* 8px */
--space-3: 0.75rem  /* 12px */
--space-4: 1rem     /* 16px */
--space-6: 1.5rem   /* 24px */
--space-8: 2rem     /* 32px */
--space-12: 3rem    /* 48px */
```

### 2.4 Border Radius
```css
--radius-sm: 0.25rem   /* 4px - Buttons, inputs */
--radius-md: 0.5rem    /* 8px - Cards */
--radius-lg: 0.75rem   /* 12px - Modals */
--radius-full: 9999px  /* Pills, avatars */
```

---

## 3. Component Library

### 3.1 Chat Interface Component

The chat is the heart of our application. Design it as a full-screen experience on mobile, and a sidebar/modal on desktop.

#### Structure:
```jsx
<ChatContainer>
  <ChatHeader>
    <Avatar /> /* Hotel logo or AI avatar */
    <StatusIndicator /> /* Online, typing, etc. */
    <OptionsMenu /> /* Settings, end chat, etc. */
  </ChatHeader>
  
  <MessageArea>
    <MessageBubble type="ai|user">
      <MessageContent />
      <MessageTimestamp />
      <MessageActions /> /* Copy, translate, etc. */
    </MessageBubble>
    
    <QuickReplies /> /* Suggested responses */
    <MediaPreview /> /* Images, videos from Instagram/YouTube */
  </MessageArea>
  
  <InputArea>
    <AttachmentButton />
    <TextInput multiline />
    <VoiceButton />
    <SendButton />
  </InputArea>
</ChatContainer>
```

#### Design Specifications:
- **Message Bubbles**: 
  - AI: Left-aligned, white background, subtle shadow
  - User: Right-aligned, primary-100 background
  - Max width: 75% of container
  - Padding: 12px 16px
  - Border radius: 16px (with tail on first message)

- **Quick Replies**: 
  - Horizontal scroll on mobile
  - Pill-shaped buttons with primary border
  - Max 5 visible at once

- **Media Integration**:
  - Aspect ratio 16:9 for videos
  - Lazy loading with skeleton screens
  - Tap to expand fullscreen

### 3.2 Booking Flow Interface

#### Step-by-Step Wizard Pattern:
```
Step 1: Date Selection → Step 2: Room Selection → Step 3: Preferences → Step 4: Payment
```

Each step should show:
- Progress indicator (1 of 4)
- Back button (except first step)
- Skip option (where applicable)
- Save & Continue button

#### Room Selection Card:
```jsx
<RoomCard>
  <ImageCarousel>
    /* Multiple images with Instagram integration */
    <VideoThumbnail /> /* YouTube preview */
  </ImageCarousel>
  
  <RoomInfo>
    <RoomType>Deluxe Suite</RoomType>
    <Price>
      <CurrentPrice>₹8,999</CurrentPrice>
      <OriginalPrice>₹10,999</OriginalPrice>
      <Discount>Save 18%</Discount>
    </Price>
    <Amenities>
      /* Icon grid - max 6 visible */
    </Amenities>
  </RoomInfo>
  
  <CTAButton>Select Room</CTAButton>
</RoomCard>
```

### 3.3 Mobile Check-in Flow

#### Digital Key Card Design:
```jsx
<DigitalKeyCard>
  <HotelBranding />
  <RoomNumber>Room 504</RoomNumber>
  <GuestName>Priya Sharma</GuestName>
  <QRCode animated />
  <ValidityPeriod>Valid until: Aug 25, 2025</ValidityPeriod>
  <TapToUnlock>
    /* NFC indicator with animation */
  </TapToUnlock>
</DigitalKeyCard>
```

Design as a full-screen card that mimics a physical key card with premium feel:
- Gradient background matching hotel branding
- Subtle animation on QR code
- Haptic feedback on tap (mobile)

### 3.4 Request & Service Cards

```jsx
<ServiceCard>
  <IconContainer>
    /* Animated icon on hover/tap */
  </IconContainer>
  <ServiceName>Room Service</ServiceName>
  <EstimatedTime>20-30 mins</EstimatedTime>
  <QuickActions>
    <Button variant="primary">Order Now</Button>
    <Button variant="ghost">View Menu</Button>
  </QuickActions>
</ServiceCard>
```

---

## 4. Page Layouts & User Flows

### 4.1 Guest Dashboard (Home Screen)

Layout Grid (Mobile):
```
[Welcome Banner with personalized greeting]
[Current Stay Status Card]
[Quick Actions Grid - 2x2]
[Upcoming Services/Bookings]
[Explore Hotel Amenities]
[Local Recommendations]
```

Layout Grid (Desktop):
```
[Sidebar Navigation] | [Main Content Area]
                     | [Welcome + Status]
                     | [Quick Actions - 4 columns]
                     | [Services + Recommendations - 2 columns]
```

### 4.2 Pre-Arrival Preference Collection

Progressive form with these screens:
1. **Welcome Screen**: Personalized greeting with guest name
2. **Room Preferences**: Temperature, bedding, floor preference
3. **Dietary Preferences**: Allergies, cuisine preferences, meal times
4. **Accessibility Needs**: Visual, mobility, hearing accommodations
5. **Local Interests**: Activities, experiences, transportation
6. **Summary & Confirmation**: Review all selections

Each screen should:
- Show progress (Step X of 6)
- Allow skipping non-critical steps
- Save progress automatically
- Use illustrations to make forms engaging

### 4.3 Issue Resolution Flow

```
1. Report Issue Button (Floating on all screens)
   ↓
2. Issue Category Selection (Grid of icons)
   ↓
3. Describe Issue (Text/Voice/Photo)
   ↓
4. AI Classification & Routing
   ↓
5. Real-time Status Updates
   ↓
6. Resolution Confirmation & Feedback
```

---

## 5. Responsive Design Guidelines

### 5.1 Breakpoints
```css
--mobile: 320px - 767px
--tablet: 768px - 1023px
--desktop: 1024px - 1439px
--wide: 1440px+
```

### 5.2 Mobile-Specific Considerations

#### Touch Targets:
- Minimum 44x44px (iOS) / 48x48dp (Android)
- 8px minimum spacing between targets
- Primary actions at thumb-reach zones

#### Gesture Support:
- Swipe to dismiss modals
- Pull-to-refresh on dashboards
- Long-press for context menus
- Pinch-to-zoom on images/maps

#### Performance:
- Lazy load images below fold
- Skeleton screens during loading
- Offline mode for critical features
- Cache chat history locally

### 5.3 Tablet Optimization
- Use 2-column layouts where appropriate
- Larger touch targets than desktop
- Support both portrait and landscape
- Floating action buttons for key actions

---

## 6. Accessibility Guidelines

### 6.1 WCAG 2.1 AA Compliance

#### Color Contrast:
- Normal text: 4.5:1 minimum
- Large text: 3:1 minimum
- Interactive elements: 3:1 minimum
- Never use color alone to convey information

#### Keyboard Navigation:
- All interactive elements keyboard accessible
- Visible focus indicators (2px minimum)
- Logical tab order
- Skip links for repetitive content

#### Screen Reader Support:
```jsx
// Example ARIA labels
<button aria-label="Open room service menu">
  <IconRoomService />
  <span className="sr-only">Room Service</span>
</button>

<div role="status" aria-live="polite">
  Order confirmed. Arriving in 20 minutes.
</div>
```

### 6.2 Multi-Language Support

#### RTL Languages:
- Mirror layout for Arabic, Hebrew, Urdu
- Flip icons where directional
- Right-align text appropriately

#### Font Considerations:
- Devanagari (Hindi): Increase line-height by 1.2x
- Chinese/Japanese: Increase font-size by 1px
- Arabic: Increase line-height by 1.3x

---

## 7. Interaction Patterns

### 7.1 Loading States

#### Skeleton Screens:
Use animated skeleton screens that match actual content layout:
```jsx
<SkeletonCard>
  <SkeletonImage />
  <SkeletonText lines={3} />
  <SkeletonButton />
</SkeletonCard>
```

#### Progress Indicators:
- Determinate: For file uploads, form submissions
- Indeterminate: For AI processing, searches
- Micro-animations: For instant feedback

### 7.2 Error Handling

#### Error Message Structure:
```jsx
<ErrorMessage>
  <ErrorIcon />
  <ErrorTitle>Unable to process payment</ErrorTitle>
  <ErrorDescription>
    Your card was declined. Please try another payment method.
  </ErrorDescription>
  <ErrorActions>
    <Button>Try Again</Button>
    <Button variant="link">Contact Support</Button>
  </ErrorActions>
</ErrorMessage>
```

#### Error Prevention:
- Real-time validation
- Clear helper text
- Disable submit until valid
- Auto-save drafts

### 7.3 Notifications

#### Toast Notifications:
- Position: Top-center on mobile, top-right on desktop
- Duration: 4 seconds for success, 6 seconds for errors
- Dismissible: Swipe or click X
- Stack maximum: 3 notifications

#### In-App Notifications:
- Badge on navigation items
- Pull-down notification center
- Group by category
- Mark as read functionality

---

## 8. AI-Specific UI Patterns

### 8.1 AI Thinking States

Show users when AI is processing:
```jsx
<AIThinking>
  <AnimatedDots />
  <Text>Finding the best restaurants near you...</Text>
</AIThinking>
```

### 8.2 Confidence Indicators

When AI provides recommendations:
```jsx
<Recommendation confidence="high">
  <ConfidenceBadge>95% Match</ConfidenceBadge>
  <RecommendationContent />
  <WhyThisMatch>Based on your preferences for...</WhyThisMatch>
</Recommendation>
```

### 8.3 Fallback to Human

Clear escalation path:
```jsx
<EscalationPrompt>
  <Text>I understand this is complex.</Text>
  <Button icon={<PhoneIcon />}>
    Speak with a Human Concierge
  </Button>
  <EstimatedWait>~2 minute wait</EstimatedWait>
</EscalationPrompt>
```

---

## 9. Implementation Tips for Junior Developers

### 9.1 Component Structure

#### Use Compound Components:
```jsx
// Good - Flexible and maintainable
<Card>
  <Card.Header>Title</Card.Header>
  <Card.Body>Content</Card.Body>
  <Card.Footer>Actions</Card.Footer>
</Card>

// Avoid - Rigid prop-based approach
<Card 
  title="Title"
  content="Content"
  footer="Actions"
/>
```

#### State Management:
```jsx
// For chat state, use React Context
const ChatContext = createContext();

function ChatProvider({ children }) {
  const [messages, setMessages] = useState([]);
  const [isTyping, setIsTyping] = useState(false);
  
  return (
    <ChatContext.Provider value={{ messages, isTyping, setMessages }}>
      {children}
    </ChatContext.Provider>
  );
}
```

### 9.2 Performance Optimization

#### Image Optimization:
```jsx
// Use lazy loading and responsive images
<img
  src="room-thumbnail.jpg"
  srcSet="room-thumbnail@2x.jpg 2x, room-thumbnail@3x.jpg 3x"
  loading="lazy"
  alt="Deluxe room with city view"
/>
```

#### Code Splitting:
```jsx
// Lazy load heavy components
const BookingFlow = lazy(() => import('./BookingFlow'));
const Analytics = lazy(() => import('./Analytics'));
```

### 9.3 CSS Architecture

#### Use CSS Modules or Styled Components:
```jsx
// CSS Modules approach
import styles from './ChatBubble.module.css';

function ChatBubble({ type, children }) {
  return (
    <div className={styles[type]}>
      {children}
    </div>
  );
}
```

#### Utility-First with Tailwind (Alternative):
```jsx
<div className="flex items-center p-4 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow">
  {/* Content */}
</div>
```

### 9.4 Testing Considerations

#### Accessibility Testing:
```jsx
// Use React Testing Library with accessibility queries
import { render, screen } from '@testing-library/react';

test('booking button is accessible', () => {
  render(<BookingButton />);
  const button = screen.getByRole('button', { name: /book now/i });
  expect(button).toBeInTheDocument();
});
```

#### Visual Regression Testing:
- Set up Storybook for component documentation
- Use Chromatic or Percy for visual testing
- Test on multiple viewport sizes

---

## 10. Design Handoff Checklist

### For Developers:
- [ ] All colors defined in CSS variables
- [ ] Typography scale implemented
- [ ] Spacing system consistent
- [ ] Components documented in Storybook
- [ ] Accessibility audit passed
- [ ] Mobile gestures implemented
- [ ] Loading states for all async operations
- [ ] Error boundaries implemented
- [ ] Offline mode functional
- [ ] Performance budget met (<3s FCP)

### For Designers:
- [ ] All states designed (empty, loading, error, success)
- [ ] Micro-interactions defined
- [ ] Dark mode variants created
- [ ] Icons exported as SVG
- [ ] Design tokens documented
- [ ] Prototype flows created
- [ ] Edge cases considered
- [ ] Responsive layouts defined
- [ ] Animation timing documented
- [ ] Brand guidelines integrated

---

## 11. Cultural & Regional Adaptations

### India-Specific Considerations:

#### Payment Methods:
- UPI prominent placement
- Wallet options (Paytm, PhonePe)
- EMI options for high-value bookings
- Pay at hotel option

#### Language Toggle:
```jsx
<LanguageSelector>
  <Option value="en">English</Option>
  <Option value="hi">हिंदी</Option>
  <Option value="ta">தமிழ்</Option>
  <Option value="te">తెలుగు</Option>
  {/* Add more regional languages */}
</LanguageSelector>
```

#### Festival Themes:
- Diwali: Gold accents, lamp icons
- Holi: Colorful gradients
- Christmas: Red/green accents
- Eid: Crescent moon motifs

#### Price Display:
```jsx
// Always show INR with proper formatting
<Price>₹{amount.toLocaleString('en-IN')}</Price>
// Shows: ₹8,99,999
```

---

## 12. Page Architecture & User Flows

### 12.1 Guest Side Pages (Mobile-First, Ultra-Minimal)

#### Page Structure:
```
Total Pages: 5 Core + 3 Modal Views
Primary Navigation: None (Chat-driven)
Secondary Navigation: Bottom tab bar (3 icons only)
```

#### 1. Chat Screen (Landing Page)
**URL:** `/` or `/chat`

**Layout:**
```
[Status Bar - System]
[Chat Header - 56px]
  - Hotel Logo (left)
  - "Online" status dot
  - Menu icon (right)
[Message Area - Dynamic Height]
  - Previous chat history (returning users)
  - Welcome message (new users)
  - Message bubbles with timestamps
  - Quick reply chips (contextual)
[Input Bar - 56px]
  - Attachment icon
  - Text input (expandable)
  - Voice input icon
  - Send button
```

**Returning User Features:**
- Auto-load last 20 messages
- "Continue where you left off" prompt
- Quick access to last booking details
- Stored preferences indicator

**Offline Capability:**
- Cache last 50 messages locally
- Queue messages for sending when online
- Show connection status banner

#### 2. My Stay (Minimal Dashboard)
**URL:** `/stay`

**Layout:**
```
[Header - "My Stay"]
[Digital Key Card - Full Width]
  - Animated QR Code
  - Room Number (Large)
  - Guest Name
  - Check-in/out dates
  - Tap to unlock animation
[Quick Actions - 2x2 Grid]
  - Extend Stay
  - Request Service  
  - View Bill
  - Check Out
[Bottom Navigation]
```

**Offline Features:**
- Store QR code locally
- Cache booking details
- Sync when reconnected

#### 3. Services Grid
**URL:** `/services`

**Layout:**
```
[Header - "Quick Services"]
[Service Grid - 2 columns]
  - Room Service (icon + label)
  - Housekeeping
  - Spa & Wellness  
  - Restaurant
  - Concierge
  - Transportation
[Each Card Opens Chat with Context]
[Bottom Navigation]
```

#### 4. Profile (Minimal Settings)
**URL:** `/profile`

**Layout:**
```
[Header - "Profile"]
[User Info Card]
  - Name (editable)
  - Phone (editable)
  - Email (editable)
[Preferences]
  - Language: [Dropdown]
  - Chat History: [Toggle]
  - Notifications: [Toggle]
[Actions]
  - View Past Stays
  - Clear Chat History
  - Logout Button
[App Version - Bottom]
```

#### Modal Views (Overlay on Chat):

**A. Room Selection Cards** (During Booking)
```
[Modal Header - "Select Your Room"]
[Filter Pills - Horizontal Scroll]
  - All Rooms
  - Deluxe
  - Suite
  - Premium
[Room Cards - Vertical Scroll]
  [Room Image Carousel]
    - Instagram/YouTube embeds
    - Swipe for more images
  [Room Info]
    - Room Type & Name
    - Price (with strike-through if discounted)
    - 4 key amenities (icons)
  [Select Button - Full Width]
[Close Button - Top Right]
```

**B. Payment Modal**
```
[Secure Payment Header]
[Order Summary - Collapsed by default]
[Payment Methods]
  - UPI (Primary)
  - Credit/Debit Card
  - Net Banking
  - Pay at Hotel
[Payment Form - Based on selection]
[Pay Button with Amount]
```

**C. Digital Receipt**
```
[Receipt Header with Logo]
[Booking Details]
[Itemized Charges]
[Download/Share Options]
```

### 12.2 Admin Dashboard Pages (Desktop-First)

#### Navigation Structure:
```
Sidebar (240px fixed):
  - Dashboard
  - Live Operations  
  - Guests
  - AI Control
  - Analytics
  - Services
  - Settings
  
Main Content Area (Fluid)
Header Bar (80px):
  - Search
  - Notifications
  - Profile Menu
```

#### 1. Dashboard (Overview)
**URL:** `/admin/dashboard`

**Grid Layout (12 columns):**
```
Row 1: Key Metrics (4 cards)
[Occupancy Rate] [Active Requests] [Today's Revenue] [AI Resolution Rate]
   3 cols           3 cols           3 cols            3 cols

Row 2: Live Feed + Quick Stats
[Active Conversations - 8 cols]     [Today's Activity - 4 cols]
  - List with status indicators        - Check-ins: 12
  - Click to open chat                 - Check-outs: 8
  - AI confidence score shown          - Services: 34
                                       - Issues: 2

Row 3: Charts
[Weekly Occupancy Trend - 6 cols]  [Request Types - 6 cols]
  - Line chart                        - Donut chart

Row 4: Recent Alerts
[Alerts & Notifications - 12 cols]
  - Table with timestamp, type, guest, action needed
```

#### 2. Live Operations
**URL:** `/admin/operations`

**Split View Layout:**
```
Left Panel (40%):
[Filters Bar]
  - All | Urgent | AI Handover | Pending
[Request Queue]
  - Card-based list
  - Guest name, room, request type
  - Time elapsed indicator
  - Priority color coding
  - One-click assign

Right Panel (60%):
[Selected Request Details]
  - Full chat history
  - Guest profile sidebar
  - Quick actions toolbar
  - Internal notes section
[Action Bar]
  - Resolve | Escalate | Assign | Message
```

#### 3. Guest Management
**URL:** `/admin/guests`

**Table View:**
```
[Search & Filter Bar]
  - Search by name/room
  - Filter: Current | Upcoming | Past
  - Date range picker

[Guests Table]
Columns:
  - Guest Name
  - Room Number  
  - Check-in Date
  - Check-out Date
  - Status (Active/Upcoming)
  - Total Spent
  - Satisfaction Score
  - Actions (View/Edit/Message)

[Pagination - Bottom]
```

#### 4. AI Control Center
**URL:** `/admin/ai-control`

**Tab Layout:**
```
Tabs: Responses | Quick Replies | Rules | Training

[Responses Tab]
  - Template list (searchable)
  - Edit template modal
  - Variables: {{guest_name}}, {{room}}, etc.
  - Preview pane

[Quick Replies Tab]
  - Context-based grouping
  - Drag to reorder
  - Enable/disable toggle
  - Edit inline

[Rules Tab]
  - Handover thresholds
  - Blocked keywords
  - Auto-escalation rules
  - Business hours settings

[Training Tab]
  - Failed interactions log
  - Correction interface
  - Feedback loop stats
```

#### 5. Analytics
**URL:** `/admin/analytics`

**Dashboard Layout:**
```
[Date Range Selector - Top Right]

[Summary Cards - Top Row]
  - Avg Response Time
  - Resolution Rate
  - Guest Satisfaction
  - Revenue Impact

[Detailed Charts - Grid]
  - Request Volume (line chart)
  - Category Breakdown (bar chart)
  - Peak Hours Heatmap
  - Satisfaction Trends
  - Top Services Requested
  - Staff Performance Comparison

[Export Options - Bottom]
  - Download CSV
  - Generate Report
  - Schedule Email
```

#### 6. Services & Inventory
**URL:** `/admin/services`

**Two-Column Layout:**
```
Left Column:
[Service Categories]
  - Room Service Menu
  - Spa Services
  - Transportation
  - Amenities
  - Activities

Right Column:
[Selected Category Items]
  - Item name
  - Description
  - Price
  - Availability toggle
  - Edit/Delete actions
[Add New Item Button]
```

#### 7. Settings
**URL:** `/admin/settings`

**Grouped Sections:**
```
[Property Settings]
  - Hotel name, address, contact
  - Check-in/out times
  - Policies

[Integration Settings]
  - PMS Configuration
  - Payment Gateway
  - API Keys
  - Webhooks

[Notification Settings]
  - Email alerts
  - SMS settings
  - Escalation rules

[System Settings]
  - Timezone
  - Currency
  - Languages
  - Backup schedule
```

## 13. User Flow Diagrams

### 13.1 Guest Booking Flow (Chat-Driven with Cards)

```
Start: Land on Chat
    ↓
"Hi! Looking to book a room?"
    ↓
Quick Replies: [Book Now] [Check Availability] [View Rooms]
    ↓
User selects "Book Now"
    ↓
Chat: "When would you like to stay?"
    ↓
Date Picker Component (in chat)
    ↓
Chat: "How many guests?"
    ↓
Number Selector (in chat)
    ↓
Room Cards Modal Opens
    ↓
User Browses & Selects Room
    ↓
Modal Closes → Returns to Chat
    ↓
Chat: "Great choice! The Deluxe Suite for ₹8,999/night"
    ↓
Quick Replies: [Add Preferences] [Proceed to Payment]
    ↓
Payment Modal Opens
    ↓
Complete Payment
    ↓
Chat: "Booking confirmed! Your room number is 504"
    ↓
Digital Key Generated → Stored Offline
```

### 13.2 Guest Service Request Flow

```
Start: User on Any Screen
    ↓
Tap Service Icon or Type in Chat
    ↓
Chat: "What can I help you with?"
    ↓
If Room Service:
  → "Here's our menu" [View Menu Button]
  → User selects items (in chat cards)
  → "Confirm order for ₹1,299?"
  → Payment (if not room charge)
  → "Order confirmed! Arriving in 25 mins"
  → Real-time status updates
    ↓
If Housekeeping:
  → Quick Replies: [Clean Now] [Clean Later] [Extra Towels]
  → User selects
  → "Housekeeping will arrive in 15 mins"
  → Completion notification
```

### 13.3 Admin Handling Guest Request

```
Start: Dashboard Alert
    ↓
New Request Notification
    ↓
Click → Live Operations
    ↓
View Request in Queue
    ↓
Click to Open Details
    ↓
Review Chat History & Context
    ↓
Decision Point:
  → If Simple: Quick Action Button
  → If Complex: Take Over Chat
  → If Urgent: Escalate to Manager
    ↓
Execute Action
    ↓
Add Internal Note
    ↓
Mark as Resolved
    ↓
Auto-update Guest via Chat
```

### 13.4 Check-in Flow (Fully Digital)

```
Start: Guest Receives Pre-arrival Message (24hrs before)
    ↓
Chat: "Ready to check in online?"
    ↓
[Check In Now] button
    ↓
Identity Verification (if required)
    ↓
Room Preferences Confirmation
    ↓
Digital Key Generated
    ↓
Saved to "My Stay" (Offline Access)
    ↓
Arrival at Hotel
    ↓
Use Digital Key (QR/NFC)
    ↓
Room Access Granted
    ↓
Welcome Message in Chat
```

## 14. Future Enhancements

### Phase 2 Considerations:
1. **AR Room Preview**: Design space for AR viewer
2. **Voice UI**: Visual feedback for voice commands
3. **Predictive UI**: Contextual action suggestions
4. **Social Features**: Guest community/reviews
5. **Gamification**: Loyalty points visualization

### Scalability Planning:
- Design system versioning
- Component deprecation strategy
- A/B testing framework
- Feature flags implementation
- Analytics event tracking

---

## Appendix A: Quick Reference

### Common CSS Classes:
```css
.btn-primary { /* Primary CTA */ }
.btn-secondary { /* Secondary actions */ }
.btn-ghost { /* Tertiary actions */ }
.card { /* Container component */ }
.input { /* Form inputs */ }
.label { /* Form labels */ }
.error { /* Error messages */ }
.success { /* Success messages */ }
.skeleton { /* Loading placeholders */ }
```

### Icon Library:
Use Lucide React or Heroicons for consistency:
- Navigation: Home, Search, Menu, Close, Back
- Actions: Plus, Edit, Delete, Share, Download
- Status: Check, X, Alert, Info, Clock
- Services: Bed, Restaurant, Spa, Gym, Pool

### Animation Timings:
```css
--animation-fast: 150ms
--animation-base: 250ms
--animation-slow: 350ms
--animation-slower: 500ms
```

---

## Appendix B: Resources & References

### Design Tools:
- Figma: Main design tool
- FigJam: User flow mapping
- Principle/Framer: Micro-interactions
- Maze: Usability testing

### Development Resources:
- React Documentation
- FastAPI Documentation
- WebSocket Implementation Guide
- Stripe Integration Guide
- WCAG Guidelines

### Inspiration:
- Airbnb: Booking flow
- WhatsApp: Chat interface
- Uber: Real-time tracking
- Apple Wallet: Digital cards

---

*This document is a living guide and should be updated as the product evolves. For questions or clarifications, please refer to the design system in Figma or contact the UX team.*