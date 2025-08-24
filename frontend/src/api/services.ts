import { api } from './client';


// ============================================================================
// HEALTH CHECK SERVICES
// ============================================================================

export const healthService = {
  // Basic health check
  getHealth: (): Promise<HealthCheck> => {
    return api.get('/health/');
  },
  
  // Detailed health check
  getDetailedHealth: (): Promise<HealthCheck> => {
    return api.get('/health/detailed');
  },
  
  // Readiness probe
  getReadiness: (): Promise<HealthCheck> => {
    return api.get('/health/ready');
  },
  
  // Liveness probe
  getLiveness: (): Promise<HealthCheck> => {
    return api.get('/health/live');
  },
};

// ============================================================================
// AUTHENTICATION SERVICES
// ============================================================================

export const authService = {
  // Register new guest
  register: (data: RegisterRequest): Promise<AuthResponse> => {
    return api.post('/auth/register', data);
  },
  
  // Guest login
  loginGuest: (data: LoginRequest): Promise<AuthResponse> => {
    return api.post('/auth/login/guest', data);
  },
  
  // Admin login
  loginAdmin: (data: LoginRequest): Promise<AuthResponse> => {
    return api.post('/auth/login/admin', data);
  },
  
  // Get current guest user
  getCurrentUser: (): Promise<User> => {
    return api.get('/auth/me');
  },
  
  // Get current admin user
  getCurrentAdmin: (): Promise<AdminUser> => {
    return api.get('/auth/admin/me');
  },
};

// ============================================================================
// CHAT SERVICES
// ============================================================================

export const chatService = {
  // Send simple chat message
  sendMessage: (message: string, context?: Record<string, any>): Promise<ChatResponse> => {
    return api.post('/chat/message', { message, context });
  },
  
  // Send detailed chat message with full analysis
  sendDetailedMessage: (message: string, context?: Record<string, any>): Promise<DetailedChatResponse> => {
    return api.post('/chat/message/detailed', { message, context });
  },
  
  // Direct chat with MasterBot
  sendAIMessage: (message: string): Promise<ChatResponse> => {
    return api.post('/chat/ai', { message });
  },
  
  // Room availability inquiry
  inquireRoom: (inquiry: RoomInquiry): Promise<ChatResponse> => {
    return api.post('/chat/room-inquiry', inquiry);
  },
  
  // Get chat system status
  getChatStatus: (): Promise<{
    master_agent: {
      status: string;
      hotel_agent: string;
      sentiment_agent: string;
      wellness_agent: string;
    };
    chat_system: {
      status: string;
      endpoints: Record<string, string>;
    };
  }> => {
    return api.get('/chat/status');
  },
};

// ============================================================================
// USER SERVICES
// ============================================================================

export const userService = {
  // Get user profile
  getProfile: (): Promise<User> => {
    return api.get('/user/profile');
  },
  
  // Update user profile
  updateProfile: (data: ProfileUpdateForm): Promise<{ message: string; updated_fields: string[]; timestamp: string }> => {
    return api.put('/user/profile', data);
  },
  
  // Get user dashboard
  getDashboard: (): Promise<UserDashboard> => {
    return api.get('/user/dashboard');
  },
  
  // Get booking history
  getBookingHistory: (limit?: number, offset?: number): Promise<Booking[]> => {
    const params = new URLSearchParams();
    if (limit) params.append('limit', limit.toString());
    if (offset) params.append('offset', offset.toString());
    
    return api.get(`/user/bookings/history?${params.toString()}`);
  },
  
  // Get active booking
  getActiveBooking: (): Promise<Booking> => {
    return api.get('/user/bookings/active');
  },
  
  // Get specific booking
  getBooking: (bookingId: string): Promise<Booking> => {
    return api.get(`/user/bookings/${bookingId}`);
  },
  
  // Change password (demo mode)
  changePassword: (data: PasswordChangeForm): Promise<{ message: string; timestamp: string }> => {
    return api.post('/user/settings/change-password', data);
  },
};

// ============================================================================
// ADMIN SERVICES
// ============================================================================

export const adminService = {
  // Get admin dashboard
  getDashboard: (): Promise<AdminDashboardData> => {
    return api.get('/admin/dashboard');
  },
  
  // Get all alerts with optional filtering
  getAlerts: (params?: {
    status?: 'open' | 'closed' | 'under_review';
    alert_class?: 'sentiment_alert' | 'wellness_alert';
    priority?: 'High' | 'Mid' | 'Low';
    limit?: number;
  }): Promise<Alert[]> => {
    const searchParams = new URLSearchParams();
    if (params?.status) searchParams.append('status', params.status);
    if (params?.alert_class) searchParams.append('alert_class', params.alert_class);
    if (params?.priority) searchParams.append('priority', params.priority);
    if (params?.limit) searchParams.append('limit', params.limit.toString());
    
    return api.get(`/admin/alerts?${searchParams.toString()}`);
  },
  
  // Acknowledge an alert
  acknowledgeAlert: (alertId: string): Promise<{
    status: string;
    alert_id: string;
    acknowledged_by: string;
    acknowledged_at: string;
  }> => {
    return api.post(`/admin/alerts/${alertId}/acknowledge`);
  },
  
  // Resolve an alert
  resolveAlert: (alertId: string, resolution_notes: string): Promise<{
    status: string;
    alert_id: string;
    resolved_by: string;
    resolved_at: string;
    resolution_notes: string;
  }> => {
    return api.post(`/admin/alerts/${alertId}/resolve`, { resolution_notes });
  },
  
  // Get room status information
  getRoomStatus: (urgency_filter?: 'Red' | 'Amber' | 'Green'): Promise<{
    rooms: RoomStatus[];
    summary: {
      total: number;
      red_urgency: number;
      amber_urgency: number;
      green_urgency: number;
    };
  }> => {
    const params = urgency_filter ? `?urgency_filter=${urgency_filter}` : '';
    return api.get(`/admin/rooms/status${params}`);
  },
  
  // Get all guests (admin only)
  getGuests: (skip?: number, limit?: number): Promise<PaginatedResponse<User>> => {
    const params = new URLSearchParams();
    if (skip) params.append('skip', skip.toString());
    if (limit) params.append('limit', limit.toString());
    
    return api.get(`/admin/guests?${params.toString()}`);
  },
};

// ============================================================================
// SERVICES (Hotel Amenities/Services)
// ============================================================================

export const servicesService = {
  // Get all available services
  getServices: (): Promise<Service[]> => {
    return api.get('/services');
  },
  
  // Get services by category
  getServicesByCategory: (category: string): Promise<Service[]> => {
    return api.get(`/services/category/${category}`);
  },
  
  // Request a service (mock endpoint)
  requestService: (serviceId: string, details?: Record<string, any>): Promise<{
    message: string;
    service_id: string;
    estimated_time?: string;
    confirmation_code: string;
  }> => {
    return api.post('/services/request', { service_id: serviceId, ...details });
  },
};

// ============================================================================
// MOCK DATA SERVICES (for development)
// ============================================================================

export const mockService = {
  // Mock room data
  getRooms: (): Promise<Array<{
    id: string;
    room_type: string;
    price: number;
    original_price?: number;
    discount?: number;
    amenities: string[];
    images: string[];
    available: boolean;
    description: string;
  }>> => {
    // Return mock data for development
    return Promise.resolve([
      {
        id: 'room_1',
        room_type: 'Deluxe Suite',
        price: 8999,
        original_price: 10999,
        discount: 18,
        amenities: ['WiFi', 'AC', 'TV', 'Mini Bar', 'City View', 'Room Service'],
        images: [
          'https://images.unsplash.com/photo-1611892440504-42a792e24d32?w=800',
          'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=800'
        ],
        available: true,
        description: 'Spacious deluxe suite with city view and premium amenities'
      },
      {
        id: 'room_2',
        room_type: 'Premium Suite',
        price: 12999,
        original_price: 15999,
        discount: 19,
        amenities: ['WiFi', 'AC', 'TV', 'Mini Bar', 'Ocean View', 'Balcony', 'Room Service'],
        images: [
          'https://images.unsplash.com/photo-1618773928121-c32242e63f39?w=800',
          'https://images.unsplash.com/photo-1590490360182-c33d57733427?w=800'
        ],
        available: true,
        description: 'Luxurious premium suite with ocean view and private balcony'
      },
      {
        id: 'room_3',
        room_type: 'Executive Room',
        price: 6999,
        amenities: ['WiFi', 'AC', 'TV', 'Work Desk'],
        images: [
          'https://images.unsplash.com/photo-1566665797739-1674de7a421a?w=800'
        ],
        available: true,
        description: 'Comfortable executive room perfect for business travelers'
      }
    ]);
  },
  
  // Mock payment processing
  processPayment: (paymentData: {
    amount: number;
    method: string;
    booking_id?: string;
  }): Promise<{
    success: boolean;
    transaction_id: string;
    message: string;
  }> => {
    // Simulate payment processing delay
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          success: true,
          transaction_id: `txn_${Date.now()}`,
          message: 'Payment processed successfully (Test mode)'
        });
      }, 2000);
    });
  },
  
  // Mock file upload (for admin)
  uploadFile: (file: File, type: 'pdf' | 'image'): Promise<{
    success: boolean;
    file_id: string;
    message: string;
  }> => {
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          success: true,
          file_id: `file_${Date.now()}`,
          message: `${type.toUpperCase()} file uploaded successfully (Mock)`
        });
      }, 1500);
    });
  },
};

// ============================================================================
// HOTEL SERVICES (Rooms & Booking)
// ============================================================================

export const hotelService = {
  // Get available rooms
  getAvailableRooms: (params?: {
    check_in?: string;
    check_out?: string;
    guests?: number;
  }): Promise<Room[]> => {
    const searchParams = new URLSearchParams();
    if (params?.check_in) searchParams.append('check_in', params.check_in);
    if (params?.check_out) searchParams.append('check_out', params.check_out);
    if (params?.guests) searchParams.append('guests', params.guests.toString());
    
    return api.get(`/hotel/rooms/available?${searchParams.toString()}`);
  },
  
  // Get room details
  getRoomDetails: (roomId: string): Promise<Room> => {
    return api.get(`/hotel/rooms/${roomId}`);
  },
  
  // Create booking
  createBooking: (bookingData: Omit<BookingDetails, 'id' | 'created_at' | 'confirmation_code'>): Promise<BookingDetails> => {
    return api.post('/hotel/bookings', bookingData);
  },
  
  // Get booking details
  getBookingDetails: (bookingId: string): Promise<BookingDetails> => {
    return api.get(`/hotel/bookings/${bookingId}`);
  },
  
  // Update booking
  updateBooking: (bookingId: string, updates: Partial<BookingDetails>): Promise<BookingDetails> => {
    return api.put(`/hotel/bookings/${bookingId}`, updates);
  },
  
  // Cancel booking
  cancelBooking: (bookingId: string, reason?: string): Promise<{
    success: boolean;
    message: string;
    booking_id: string;
    refund_amount?: number;
  }> => {
    return api.post(`/hotel/bookings/${bookingId}/cancel`, { reason });
  },
};