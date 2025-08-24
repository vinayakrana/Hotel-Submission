// Simple, clean types file - starting fresh

// User Types
export interface User {
  id: string;
  full_name: string;
  email: string;
  phone?: string;
  current_room?: string;
  created_at: string;
}

export interface AdminUser {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: 'manager' | 'staff' | 'admin';
  department: 'front_desk' | 'housekeeping' | 'maintenance' | 'concierge';
  is_active: boolean;
}

// Auth Types
export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user_data: User | AdminUser;
}

export interface LoginRequest {
  email: string;
  username?: string;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  phone: string;
}

// Basic Types
export type UserRole = 'guest' | 'admin';

// Chat Types
export interface ChatMessage {
  id: string;
  message: string;
  response?: string;
  sender: 'user' | 'ai';
  timestamp: string;
  provider?: string;
  model?: string;
  context?: Record<string, any>;
}

export interface ChatResponse {
  response: string;
  provider: string;
  model: string;
  timestamp: string;
  guest_id?: string;
  user_id?: string;
}

// Booking Types  
export interface Booking {
  id: string;
  room_number?: string;
  room_type: string;
  check_in: string;
  check_out: string;
  adults: number;
  children: number;
  total_amount: number;
  status: 'pending' | 'confirmed' | 'checked_in' | 'checked_out' | 'cancelled';
  payment_status: 'pending' | 'paid' | 'failed' | 'refunded';
  confirmation_code: string;
  special_requests?: string;
  created_at: string;
  days_remaining?: number;
  guest_name?: string;
}

export interface BookingDetails extends Booking {
  room_id?: string;
  guest_email?: string;
  guest_phone?: string;
}

// Room Types
export interface Room {
  id: string;
  number?: string;
  type: string;
  description: string;
  price_per_night: number;
  max_occupancy: number;
  bed_type: string;
  floor?: number;
  images: string[];
  amenities: string[];
  availability: 'available' | 'limited' | 'unavailable';
  rating: number;
  reviews_count: number;
  featured?: boolean;
  rooms_left?: number;
  special_offer?: string;
  video_url?: string;
  instagram_url?: string;
  youtube_url?: string;
}

export interface RoomFilters {
  priceRange: {
    min: number;
    max: number;
  };
  roomType?: string[];
  bedType?: string[];
  maxOccupancy?: number;
  amenities?: string[];
  rating: number;
  sortBy: 'price_asc' | 'price_desc' | 'rating_desc' | 'popularity';
}

// API Response Types
export interface ApiResponse<T = any> {
  data?: T;
  message?: string;
  success: boolean;
  timestamp?: string;
}

// Constants
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
export const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws';