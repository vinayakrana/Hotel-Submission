// Demo utilities for safe presentation mode

import { config, configHelpers } from '@/config';

export class DemoDataManager {
  private static instance: DemoDataManager;

  private constructor() {}

  static getInstance(): DemoDataManager {
    if (!DemoDataManager.instance) {
      DemoDataManager.instance = new DemoDataManager();
    }
    return DemoDataManager.instance;
  }

  // Check if we're in safe demo mode
  isDemoMode(): boolean {
    return configHelpers.isDemoMode();
  }

  // Force enable demo mode (useful for presentations)
  enableDemoMode(): void {
    localStorage.setItem('FORCE_DEMO_MODE', 'true');
    window.location.reload();
  }

  // Disable demo mode
  disableDemoMode(): void {
    localStorage.removeItem('FORCE_DEMO_MODE');
    window.location.reload();
  }

  // Get demo-safe data or real data based on mode
  getData<T>(mockData: T, realDataFetcher: () => Promise<T>): Promise<T> {
    if (this.isDemoMode()) {
      console.log('🎭 Demo Mode: Using mock data for presentation safety');
      return Promise.resolve(mockData);
    }
    return realDataFetcher();
  }

  // Demo-safe error handling
  handleDemoError(error: any, fallbackData: any): any {
    if (this.isDemoMode()) {
      console.warn('🎭 Demo Mode: API error caught, using fallback data', error.message);
      return fallbackData;
    }
    throw error;
  }

  // Create demo-safe API wrapper
  wrapApiCall<T>(
    apiCall: () => Promise<T>, 
    mockResponse: T,
    description: string = 'API call'
  ): Promise<T> {
    if (this.isDemoMode()) {
      console.log(`🎭 Demo Mode: ${description} - Using mock response`);
      return new Promise(resolve => {
        // Simulate realistic delay
        setTimeout(() => resolve(mockResponse), Math.random() * 1000 + 300);
      });
    }

    return apiCall().catch(error => {
      if (config.isDevelopment) {
        console.warn(`⚠️ ${description} failed, falling back to mock data:`, error.message);
        return mockResponse;
      }
      throw error;
    });
  }

  // Generate demo notifications for UI testing
  getDemoNotification(): { type: 'info' | 'success' | 'warning', message: string } {
    const notifications = [
      { type: 'success' as const, message: '🎉 Demo booking confirmed! Room 301 is ready.' },
      { type: 'info' as const, message: '🔑 Your digital key will be available at 3:00 PM.' },
      { type: 'info' as const, message: '🧹 Housekeeping has refreshed your room.' },
      { type: 'warning' as const, message: '⚠️ Demo mode active - All data is simulated.' }
    ];
    return notifications[Math.floor(Math.random() * notifications.length)];
  }

  // Generate realistic demo timestamps
  getDemoTimestamp(offset: number = 0): string {
    return new Date(Date.now() + offset).toISOString();
  }

  // Demo booking data
  getDemoBooking() {
    return {
      id: `demo_booking_${Date.now()}`,
      room_number: '301',
      room_type: 'Deluxe Suite',
      check_in: this.getDemoTimestamp(-24 * 60 * 60 * 1000), // Yesterday
      check_out: this.getDemoTimestamp(2 * 24 * 60 * 60 * 1000), // Day after tomorrow
      adults: 2,
      children: 0,
      total_amount: 15000,
      status: 'checked_in' as const,
      payment_status: 'paid' as const,
      confirmation_code: `DEMO${Math.random().toString(36).substring(2, 8).toUpperCase()}`,
      special_requests: 'Late checkout requested, room service menu in Hindi',
      created_at: this.getDemoTimestamp(-7 * 24 * 60 * 60 * 1000), // Week ago
      guest_name: 'Demo Guest',
    };
  }

  // Demo user data
  getDemoUser() {
    return {
      id: 'demo_user_123',
      full_name: 'Demo User',
      email: 'demo@hotel.com',
      phone: '+91-98765-43210',
      created_at: this.getDemoTimestamp(-30 * 24 * 60 * 60 * 1000), // Month ago
    };
  }

  // Demo chat responses
  getDemoChatResponse(message: string) {
    const responses = {
      booking: "I'd be happy to help you with your booking! Let me check our available rooms for your dates.",
      room: "Your room is ready! You're staying in our Deluxe Suite 301 with beautiful city views.",
      service: "Certainly! I can help you with room service, housekeeping, or any other hotel services.",
      checkout: "I can assist you with express checkout. Your final bill will be ready shortly.",
      concierge: "As your AI concierge, I'm here to help with recommendations, bookings, and any requests.",
      default: "Thank you for your message! I'm your AI concierge assistant and I'm here to help make your stay comfortable."
    };

    const key = Object.keys(responses).find(k => 
      message.toLowerCase().includes(k)
    ) || 'default';

    return {
      response: responses[key as keyof typeof responses],
      provider: 'demo-ai',
      model: 'concierge-assistant',
      timestamp: this.getDemoTimestamp(),
    };
  }

  // Log demo mode status
  logDemoStatus(): void {
    if (this.isDemoMode()) {
      console.group('🎭 Demo Mode Status');
      console.log('Status: ACTIVE - Safe for presentations');
      console.log('API Calls: Intercepted and mocked');
      console.log('Data Source: Local mock data');
      console.log('Crash Risk: ELIMINATED');
      console.groupEnd();
    }
  }
}

// Export singleton instance
export const demoManager = DemoDataManager.getInstance();

// Convenience functions
export const isDemoMode = () => demoManager.isDemoMode();
export const enableDemoMode = () => demoManager.enableDemoMode();
export const disableDemoMode = () => demoManager.disableDemoMode();
export const getDemoData = <T>(mock: T, real: () => Promise<T>) => demoManager.getData(mock, real);