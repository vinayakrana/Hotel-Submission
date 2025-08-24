import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, Eye } from 'lucide-react';
import { config, configHelpers } from '@/config';

interface DemoModeIndicatorProps {
  className?: string;
}

const DemoModeIndicator: React.FC<DemoModeIndicatorProps> = ({ className = '' }) => {
  // Only show in demo mode
  if (!configHelpers.isDemoMode()) return null;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -20 }}
        className={`fixed top-4 left-1/2 -translate-x-1/2 z-50 ${className}`}
      >
        <div className="bg-amber-100 dark:bg-amber-900/20 border border-amber-300 dark:border-amber-700 text-amber-800 dark:text-amber-200 px-4 py-2 rounded-lg shadow-lg backdrop-blur-sm flex items-center gap-2 text-sm">
          <Eye className="w-4 h-4" />
          <span className="font-medium">Demo Mode</span>
          <span className="opacity-75">|</span>
          <span className="text-xs opacity-90">
            Using mock data for presentation safety
          </span>
        </div>
      </motion.div>
    </AnimatePresence>
  );
};

// Alternative compact version for smaller screens
export const CompactDemoIndicator: React.FC<DemoModeIndicatorProps> = ({ className = '' }) => {
  if (!configHelpers.isDemoMode()) return null;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className={`inline-flex items-center gap-1 bg-amber-100 dark:bg-amber-900/20 border border-amber-300 dark:border-amber-700 text-amber-700 dark:text-amber-300 px-2 py-1 rounded-full text-xs font-medium ${className}`}
    >
      <Eye className="w-3 h-3" />
      <span>Demo</span>
    </motion.div>
  );
};

// Banner version for admin pages
export const DemoModeBanner: React.FC<DemoModeIndicatorProps> = ({ className = '' }) => {
  if (!configHelpers.isDemoMode()) return null;

  return (
    <motion.div
      initial={{ opacity: 0, height: 0 }}
      animate={{ opacity: 1, height: 'auto' }}
      exit={{ opacity: 0, height: 0 }}
      className={`w-full bg-gradient-to-r from-amber-50 to-orange-50 dark:from-amber-900/10 dark:to-orange-900/10 border-b border-amber-200 dark:border-amber-800 ${className}`}
    >
      <div className="px-4 py-3 flex items-center justify-center gap-3 text-amber-800 dark:text-amber-200">
        <AlertCircle className="w-5 h-5" />
        <div className="text-center">
          <p className="font-semibold text-sm">
            🎭 Demo Mode Active
          </p>
          <p className="text-xs opacity-90">
            All data is simulated for presentation purposes. No real API calls are being made.
          </p>
        </div>
      </div>
    </motion.div>
  );
};

// Development info panel (only visible in dev mode)
export const DevInfoPanel: React.FC = () => {
  if (!config.isDevelopment) return null;

  const toggleDataMode = () => {
    const newMode = config.dataMode === 'mock' ? 'live' : 'mock';
    localStorage.setItem('VITE_DATA_MODE_OVERRIDE', newMode);
    window.location.reload();
  };

  return (
    <motion.div
      initial={{ opacity: 0, x: 300 }}
      animate={{ opacity: 1, x: 0 }}
      className="fixed bottom-4 right-4 bg-slate-800 text-white p-4 rounded-lg shadow-xl border border-slate-600 text-xs font-mono z-50 max-w-xs"
    >
      <div className="flex items-center gap-2 mb-3">
        <div className={`w-2 h-2 rounded-full ${configHelpers.isDemoMode() ? 'bg-amber-400' : 'bg-green-400'}`}></div>
        <span className="font-semibold">Dev Panel</span>
      </div>
      
      <div className="space-y-2 text-slate-300">
        <div>
          <span className="text-slate-400">Mode:</span>{' '}
          <span className={configHelpers.isDemoMode() ? 'text-amber-300' : 'text-green-300'}>
            {config.dataMode}
          </span>
        </div>
        
        <div>
          <span className="text-slate-400">API:</span>{' '}
          <span className="text-blue-300">{config.apiUrl.split('/').pop()}</span>
        </div>
        
        <div>
          <span className="text-slate-400">Features:</span>{' '}
          <div className="text-slate-400 text-[10px] mt-1">
            Digital Keys: {config.enableDigitalKeys ? '✅' : '❌'}
            {' | '}
            WebSockets: {config.enableWebSockets ? '✅' : '❌'}
          </div>
        </div>
        
        <button
          onClick={toggleDataMode}
          className="w-full mt-3 bg-slate-700 hover:bg-slate-600 px-2 py-1 rounded text-[10px] transition-colors"
        >
          Switch to {config.dataMode === 'mock' ? 'Live' : 'Mock'} Mode
        </button>
      </div>
    </motion.div>
  );
};

export default DemoModeIndicator;