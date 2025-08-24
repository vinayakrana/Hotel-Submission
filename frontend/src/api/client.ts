import axios, { type AxiosInstance, type AxiosRequestConfig, type AxiosResponse } from 'axios';
import { config, configHelpers } from '@/config';

// Create axios instance with base configuration
const apiClient: AxiosInstance = axios.create({
  baseURL: config.apiUrl,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Add X-Request-ID for tracking
    config.headers['X-Request-ID'] = generateRequestId();
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling errors and token refresh
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    return response;
  },
  async (error) => {
    const originalRequest = error.config;
    
    // Handle 401 errors - token expired
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      // Clear invalid token
      localStorage.removeItem('auth_token');
      localStorage.removeItem('user_data');
      
      // Redirect to login if not on public routes
      if (!window.location.pathname.startsWith('/admin')) {
        window.location.href = '/?login=required';
      } else {
        window.location.href = '/admin/login';
      }
      
      return Promise.reject(error);
    }
    
    // Handle network errors
    if (!error.response) {
      console.error('Network error:', error.message);
      return Promise.reject({
        ...error,
        message: 'Network error - please check your connection',
      });
    }
    
    return Promise.reject(error);
  }
);

// Utility function to generate request ID
function generateRequestId(): string {
  return `req_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// Generic API methods
export const api = {
  // GET request with mock data fallback
  get: async <T = any>(
    url: string,
    config?: AxiosRequestConfig
  ): Promise<T> => {
    // In mock mode, return mock data to prevent crashes
    if (configHelpers.shouldUseMockData()) {
      console.log(`[MOCK MODE] API GET ${url} - Using mock data for demo safety`);
      return mockApiResponse<T>(url, 'GET');
    }
    
    try {
      const response = await apiClient.get<T>(url, config);
      return response.data;
    } catch (error) {
      // Fallback to mock data if API fails during development/demo
      if (config.isDevelopment) {
        console.warn(`[FALLBACK] API failed, using mock data for ${url}`);
        return mockApiResponse<T>(url, 'GET');
      }
      throw error;
    }
  },
  
  // POST request with mock data fallback
  post: async <T = any>(
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<T> => {
    if (configHelpers.shouldUseMockData()) {
      console.log(`[MOCK MODE] API POST ${url} - Using mock response for demo safety`);
      return mockApiResponse<T>(url, 'POST', data);
    }
    
    try {
      const response = await apiClient.post<T>(url, data, config);
      return response.data;
    } catch (error) {
      if (config.isDevelopment) {
        console.warn(`[FALLBACK] API failed, using mock data for ${url}`);
        return mockApiResponse<T>(url, 'POST', data);
      }
      throw error;
    }
  },
  
  // PUT request
  put: async <T = any>(
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<T> => {
    const response = await apiClient.put<T>(url, data, config);
    return response.data;
  },
  
  // DELETE request
  delete: async <T = any>(
    url: string,
    config?: AxiosRequestConfig
  ): Promise<T> => {
    const response = await apiClient.delete<T>(url, config);
    return response.data;
  },
  
  // PATCH request
  patch: async <T = any>(
    url: string,
    data?: any,
    config?: AxiosRequestConfig
  ): Promise<T> => {
    const response = await apiClient.patch<T>(url, data, config);
    return response.data;
  },
};

// Auth helper methods
export const authApi = {
  setToken: (token: string) => {
    localStorage.setItem('auth_token', token);
  },
  
  getToken: (): string | null => {
    return localStorage.getItem('auth_token');
  },
  
  removeToken: () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_data');
  },
  
  isAuthenticated: (): boolean => {
    const token = localStorage.getItem('auth_token');
    return !!token;
  },
};

// Dev bypass for authentication (as requested)
export const devBypass = {
  loginAsGuest: (guestData = {
    id: 'guest_dev_123',
    full_name: 'Dev User',
    email: 'dev@example.com',
    phone: '+1234567890',
    current_room: '301',
    created_at: new Date().toISOString(),
  }) => {
    const fakeToken = `dev_token_${Date.now()}`;
    authApi.setToken(fakeToken);
    localStorage.setItem('user_data', JSON.stringify(guestData));
    localStorage.setItem('user_role', 'guest');
    return { access_token: fakeToken, user_data: guestData };
  },
  
  loginAsAdmin: (adminData = {
    id: 'admin_dev_123',
    username: 'devadmin',
    email: 'admin@hotel.com',
    full_name: 'Dev Administrator',
    role: 'manager' as const,
    department: 'front_desk' as const,
    is_active: true,
  }) => {
    const fakeToken = `dev_admin_token_${Date.now()}`;
    authApi.setToken(fakeToken);
    localStorage.setItem('user_data', JSON.stringify(adminData));
    localStorage.setItem('user_role', 'admin');
    return { access_token: fakeToken, user_data: adminData };
  },
  
  isDevMode: () => {
    return import.meta.env.DEV || localStorage.getItem('auth_token')?.startsWith('dev_');
  },
};

// Request queue for offline support
class RequestQueue {
  private queue: Array<{
    id: string;
    method: string;
    url: string;
    data?: any;
    timestamp: number;
    retryCount: number;
  }> = [];
  
  private maxRetries = 3;
  private isProcessing = false;
  
  add(method: string, url: string, data?: any) {
    const request = {
      id: generateRequestId(),
      method: method.toUpperCase(),
      url,
      data,
      timestamp: Date.now(),
      retryCount: 0,
    };
    
    this.queue.push(request);
    this.saveQueue();
    
    if (navigator.onLine) {
      this.processQueue();
    }
    
    return request.id;
  }
  
  async processQueue() {
    if (this.isProcessing || this.queue.length === 0) return;
    
    this.isProcessing = true;
    
    while (this.queue.length > 0) {
      const request = this.queue[0];
      
      try {
        switch (request.method) {
          case 'GET':
            await api.get(request.url);
            break;
          case 'POST':
            await api.post(request.url, request.data);
            break;
          case 'PUT':
            await api.put(request.url, request.data);
            break;
          case 'DELETE':
            await api.delete(request.url);
            break;
        }
        
        // Success - remove from queue
        this.queue.shift();
      } catch (error) {
        request.retryCount++;
        
        if (request.retryCount >= this.maxRetries) {
          console.error('Request failed after max retries:', request);
          this.queue.shift(); // Remove failed request
        } else {
          // Move to end of queue for retry
          this.queue.push(this.queue.shift()!);
          await new Promise(resolve => setTimeout(resolve, 1000 * request.retryCount));
        }
      }
    }
    
    this.isProcessing = false;
    this.saveQueue();
  }
  
  private saveQueue() {
    localStorage.setItem('api_queue', JSON.stringify(this.queue));
  }
  
  private loadQueue() {
    const saved = localStorage.getItem('api_queue');
    if (saved) {
      this.queue = JSON.parse(saved);
    }
  }
  
  init() {
    this.loadQueue();
    
    // Process queue when going online
    window.addEventListener('online', () => {
      this.processQueue();
    });
  }
}

export const requestQueue = new RequestQueue();

// Mock API response generator - prevents crashes during demos
const mockApiResponse = <T = any>(url: string, method: string, data?: any): Promise<T> => {
  return new Promise((resolve, reject) => {
    // Simulate realistic network delay
    setTimeout(() => {
      try {
        console.log(`🎭 Mock API: ${method} ${url}`);
        
        // Health check endpoints
        if (url.includes('/health')) {
          resolve({
            status: 'healthy',
            timestamp: new Date().toISOString(),
            service: 'hotel-concierge-api',
            version: '1.0.0',
            message: 'Mock API - System operational for demo'
          } as any);
          return;
        }
        
        // Chat endpoints
        if (url.includes('/chat')) {
          const responses = [
            'Hello! I\'m your AI concierge. How can I assist you today?',
            'I\'d be happy to help you with that! Let me check what I can do.',
            'Thank you for your question. Here are some options I can help you with.',
            'I understand you\'re looking for assistance. Let me provide you with some helpful information.',
            'Great question! I have several recommendations for you.'
          ];
          resolve({
            response: responses[Math.floor(Math.random() * responses.length)],
            provider: 'mock-demo',
            model: 'demo-assistant',
            timestamp: new Date().toISOString()
          } as any);
          return;
        }
        
        // Booking endpoints
        if (url.includes('/booking')) {
          resolve({
            success: true,
            message: 'Demo booking created successfully',
            booking_id: `demo_booking_${Date.now()}`,
            confirmation_code: `DEMO${Math.random().toString(36).substring(2, 8).toUpperCase()}`,
            room_number: '301',
            check_in: new Date().toISOString(),
            check_out: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString()
          } as any);
          return;
        }
        
        // Room/Hotel endpoints
        if (url.includes('/hotel') || url.includes('/room')) {
          resolve({
            success: true,
            message: 'Demo room data loaded',
            rooms: [], // Will use mock room data from components
            availability: 'available'
          } as any);
          return;
        }
        
        // User/Auth endpoints
        if (url.includes('/auth') || url.includes('/user')) {
          resolve({
            success: true,
            message: 'Demo authentication successful',
            access_token: `demo_token_${Date.now()}`,
            user_data: {
              id: 'demo_user_123',
              full_name: 'Demo User',
              email: 'demo@hotel.com',
              phone: '+1-555-DEMO'
            }
          } as any);
          return;
        }
        
        // Admin endpoints
        if (url.includes('/admin')) {
          resolve({
            success: true,
            message: 'Demo admin data loaded',
            dashboard: {
              total_guests: 42,
              active_bookings: 38,
              alerts: 3,
              occupancy_rate: 89.2
            }
          } as any);
          return;
        }
        
        // Default success response
        resolve({
          success: true,
          message: 'Demo API response - operation completed successfully',
          timestamp: new Date().toISOString(),
          data: data || {}
        } as any);
        
      } catch (error) {
        // Even mock responses can have controlled failures for testing
        console.warn(`Mock API error for ${method} ${url}:`, error);
        reject(new Error(`Demo API temporarily unavailable for ${method} ${url}`));
      }
    }, Math.random() * 800 + 200); // 200-1000ms delay for realism
  });
};

// Initialize request queue
requestQueue.init();

export default apiClient;