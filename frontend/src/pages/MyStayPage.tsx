import React from 'react';
import { motion } from 'framer-motion';
import { ArrowLeft, RefreshCw, Wifi } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useActiveBooking } from '@/hooks/useActiveBooking';
import { useAuth } from '@/contexts/AuthContext';
import DigitalKeyCard from '@/components/stay/DigitalKeyCard';
import QuickActionsGrid from '@/components/stay/QuickActionsGrid';
import BookingDetailsCard from '@/components/stay/BookingDetailsCard';

const MyStayPage: React.FC = () => {
  const navigate = useNavigate();
  const { user, isAuthenticated, devLoginAsGuest, isDevMode } = useAuth();
  const { 
    booking, 
    hasActiveBooking, 
    isLoading, 
    error, 
    refetch,
    getDaysRemaining,
    isCheckInDay,
    isCheckOutDay 
  } = useActiveBooking();

  // Show loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="w-8 h-8 animate-spin text-primary-500 mx-auto mb-4" />
          <p className="text-neutral-600 dark:text-dark-text-secondary">
            Loading your stay details...
          </p>
        </div>
      </div>
    );
  }

  // Handle unauthenticated state
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg px-4 py-8">
        <div className="max-w-md mx-auto text-center">
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-dark-text-primary mb-4">
            Access Your Stay
          </h1>
          <p className="text-neutral-600 dark:text-dark-text-secondary mb-6">
            Please sign in to view your current stay details and digital room key.
          </p>
          
          {isDevMode && (
            <button
              onClick={devLoginAsGuest}
              className="w-full bg-primary-500 text-white py-3 px-6 rounded-lg hover:bg-primary-600 transition-colors"
            >
              Continue as Guest (Dev Mode)
            </button>
          )}
          
          <button
            onClick={() => navigate('/')}
            className="w-full mt-3 border border-neutral-300 dark:border-dark-text-secondary/30 text-neutral-700 dark:text-dark-text-primary py-3 px-6 rounded-lg hover:bg-neutral-100 dark:hover:bg-dark-surface transition-colors"
          >
            Go to Chat
          </button>
        </div>
      </div>
    );
  }

  // Handle no active booking
  if (!hasActiveBooking && !error) {
    return (
      <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg px-4 py-8">
        <div className="max-w-md mx-auto text-center">
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-dark-text-primary mb-4">
            No Active Stay
          </h1>
          <p className="text-neutral-600 dark:text-dark-text-secondary mb-6">
            You don't have any active bookings at the moment.
          </p>
          
          <button
            onClick={() => navigate('/?message=I would like to make a booking')}
            className="w-full bg-primary-500 text-white py-3 px-6 rounded-lg hover:bg-primary-600 transition-colors mb-3"
          >
            Make a Booking
          </button>
          
          <button
            onClick={() => navigate('/')}
            className="w-full border border-neutral-300 dark:border-dark-text-secondary/30 text-neutral-700 dark:text-dark-text-primary py-3 px-6 rounded-lg hover:bg-neutral-100 dark:hover:bg-dark-surface transition-colors"
          >
            Go to Chat
          </button>
        </div>
      </div>
    );
  }

  // Handle error state
  if (error && !isDevMode) {
    return (
      <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg px-4 py-8">
        <div className="max-w-md mx-auto text-center">
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-dark-text-primary mb-4">
            Unable to Load Stay
          </h1>
          <p className="text-neutral-600 dark:text-dark-text-secondary mb-6">
            We're having trouble loading your stay details. Please try again.
          </p>
          
          <button
            onClick={() => refetch()}
            className="w-full bg-primary-500 text-white py-3 px-6 rounded-lg hover:bg-primary-600 transition-colors mb-3 flex items-center justify-center gap-2"
          >
            <RefreshCw className="w-4 h-4" />
            Try Again
          </button>
          
          <button
            onClick={() => navigate('/')}
            className="w-full border border-neutral-300 dark:border-dark-text-secondary/30 text-neutral-700 dark:text-dark-text-primary py-3 px-6 rounded-lg hover:bg-neutral-100 dark:hover:bg-dark-surface transition-colors"
          >
            Go to Chat
          </button>
        </div>
      </div>
    );
  }

  if (!booking) return null;

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg">
      {/* Header */}
      <header className="bg-white dark:bg-dark-surface border-b border-neutral-200 dark:border-dark-text-secondary/20 px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => navigate('/')}
              className="p-2 -ml-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-dark-bg transition-colors"
            >
              <ArrowLeft className="w-5 h-5 text-neutral-700 dark:text-dark-text-primary" />
            </button>
            <div>
              <h1 className="text-xl font-bold text-neutral-900 dark:text-dark-text-primary">
                My Stay
              </h1>
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">
                Welcome back, {user?.full_name?.split(' ')[0] || 'Guest'}
              </p>
            </div>
          </div>
          
          <div className="flex items-center gap-2 text-sm text-neutral-500 dark:text-dark-text-secondary">
            <Wifi className="w-4 h-4" />
            <span>Connected</span>
          </div>
        </div>

        {/* Special Day Notifications */}
        {isCheckInDay() && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-3"
          >
            <p className="text-blue-800 dark:text-blue-200 text-sm font-medium">
              🎉 Welcome! Today is your check-in day. Enjoy your stay!
            </p>
          </motion.div>
        )}

        {isCheckOutDay() && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-3 bg-orange-50 dark:bg-orange-900/20 border border-orange-200 dark:border-orange-800 rounded-lg p-3"
          >
            <p className="text-orange-800 dark:text-orange-200 text-sm font-medium">
              ⏰ Today is check-out day. We hope you enjoyed your stay!
            </p>
          </motion.div>
        )}
      </header>

      {/* Main Content */}
      <main className="px-4 py-6 space-y-6 max-w-lg mx-auto">
        {/* Digital Key Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: "easeOut" }}
        >
          <DigitalKeyCard booking={booking} />
        </motion.div>

        {/* Quick Actions Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2, ease: "easeOut" }}
        >
          <QuickActionsGrid />
        </motion.div>

        {/* Booking Details Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4, ease: "easeOut" }}
        >
          <BookingDetailsCard booking={booking} />
        </motion.div>

        {/* Development Mode Indicator */}
        {isDevMode && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 1 }}
            className="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-lg p-3 text-center"
          >
            <p className="text-yellow-800 dark:text-yellow-200 text-xs">
              <strong>Development Mode:</strong> Using mock booking data
            </p>
          </motion.div>
        )}
      </main>
    </div>
  );
};

export default MyStayPage;