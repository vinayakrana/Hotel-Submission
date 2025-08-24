// Configuration management for environment variables and feature flags

export interface AppConfig {
  // API Configuration
  apiUrl: string;
  wsUrl: string;
  
  // Data Mode - Critical for demos!
  dataMode: 'mock' | 'live';
  
  // Development settings
  isDevelopment: boolean;
  isDevMode: boolean;
  enableDevBypass: boolean;
  
  // Feature flags
  enableDigitalKeys: boolean;
  enableWebSockets: boolean;
  enableOfflineMode: boolean;
  
  // Payment
  stripePublishableKey: string;
  
  // Optional analytics
  analyticsId?: string;
}

// Environment variable parsing with safe defaults
const getEnvVar = (key: string, defaultValue: string = ''): string => {
  return import.meta.env[key] || defaultValue;
};

const getBooleanEnvVar = (key: string, defaultValue: boolean = false): boolean => {
  const value = import.meta.env[key];
  if (value === undefined) return defaultValue;
  return value === 'true' || value === '1';
};

// Main configuration object
export const config: AppConfig = {
  // API Configuration
  apiUrl: getEnvVar('VITE_API_URL', 'http://localhost:8000/api/v1'),
  wsUrl: getEnvVar('VITE_WS_URL', 'ws://localhost:8000/ws'),
  
  // Data Mode - THIS IS CRITICAL FOR DEMO STABILITY
  dataMode: (getEnvVar('VITE_DATA_MODE', 'mock') as 'mock' | 'live'),
  
  // Development settings
  isDevelopment: import.meta.env.DEV,
  isDevMode: getBooleanEnvVar('VITE_DEV_MODE', true),
  enableDevBypass: getBooleanEnvVar('VITE_ENABLE_DEV_BYPASS', true),
  
  // Feature flags
  enableDigitalKeys: getBooleanEnvVar('VITE_ENABLE_DIGITAL_KEYS', true),
  enableWebSockets: getBooleanEnvVar('VITE_ENABLE_WEBSOCKETS', false),
  enableOfflineMode: getBooleanEnvVar('VITE_ENABLE_OFFLINE_MODE', true),
  
  // Payment
  stripePublishableKey: getEnvVar('VITE_STRIPE_PUBLISHABLE_KEY', 'pk_test_demo'),
  
  // Optional analytics
  analyticsId: getEnvVar('VITE_ANALYTICS_ID'),
};

// Helper functions for common config checks
export const configHelpers = {
  // Check if we should use mock data (prevents API crashes in demos)
  shouldUseMockData: (): boolean => {
    return config.dataMode === 'mock' || config.isDevelopment;
  },
  
  // Check if API calls should be made
  shouldMakeApiCalls: (): boolean => {
    return config.dataMode === 'live' && !config.isDevelopment;
  },
  
  // Get API base URL with fallback
  getApiUrl: (): string => {
    return config.apiUrl;
  },
  
  // Check if feature is enabled
  isFeatureEnabled: (feature: keyof Pick<AppConfig, 'enableDigitalKeys' | 'enableWebSockets' | 'enableOfflineMode'>): boolean => {
    return config[feature];
  },
  
  // Development helpers
  isDemoMode: (): boolean => {
    return config.dataMode === 'mock';
  },
  
  isProductionReady: (): boolean => {
    return config.dataMode === 'live' && !config.isDevelopment;
  },
};

// Configuration validation
export const validateConfig = (): { isValid: boolean; errors: string[] } => {
  const errors: string[] = [];
  
  if (!config.apiUrl) {
    errors.push('VITE_API_URL is required');
  }
  
  if (!['mock', 'live'].includes(config.dataMode)) {
    errors.push('VITE_DATA_MODE must be either "mock" or "live"');
  }
  
  if (config.dataMode === 'live' && !config.stripePublishableKey.startsWith('pk_')) {
    errors.push('Invalid Stripe publishable key format');
  }
  
  return {
    isValid: errors.length === 0,
    errors,
  };
};

// Log configuration on startup (development only)
if (config.isDevelopment) {
  console.group('🔧 App Configuration');
  console.log('Data Mode:', config.dataMode === 'mock' ? '🎭 Mock Data (Demo Safe)' : '🔄 Live API');
  console.log('Dev Mode:', config.isDevMode ? '✅ Enabled' : '❌ Disabled');
  console.log('API URL:', config.apiUrl);
  console.log('Features:', {
    digitalKeys: config.enableDigitalKeys,
    webSockets: config.enableWebSockets,
    offlineMode: config.enableOfflineMode,
  });
  
  const validation = validateConfig();
  if (!validation.isValid) {
    console.warn('⚠️ Configuration Issues:', validation.errors);
  } else {
    console.log('✅ Configuration Valid');
  }
  console.groupEnd();
}