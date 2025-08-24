import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Users, 
  Calendar, 
  CreditCard, 
  MapPin, 
  Clock,
  ChevronDown,
  ChevronUp,
  CheckCircle,
  AlertCircle
} from 'lucide-react';
import { Booking } from '../../types';

interface BookingDetailsCardProps {
  booking: Booking;
  className?: string;
}

const BookingDetailsCard: React.FC<BookingDetailsCardProps> = ({ 
  booking, 
  className = '' 
}) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      weekday: 'short',
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'confirmed':
      case 'checked_in':
        return 'text-green-600 bg-green-50 dark:bg-green-900/20';
      case 'pending':
        return 'text-orange-600 bg-orange-50 dark:bg-orange-900/20';
      case 'cancelled':
        return 'text-red-600 bg-red-50 dark:bg-red-900/20';
      default:
        return 'text-neutral-600 bg-neutral-50 dark:bg-neutral-900/20';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'confirmed':
      case 'checked_in':
        return <CheckCircle className="w-4 h-4" />;
      case 'pending':
        return <AlertCircle className="w-4 h-4" />;
      default:
        return <Clock className="w-4 h-4" />;
    }
  };

  const getDaysRemaining = () => {
    const checkOut = new Date(booking.check_out);
    const now = new Date();
    const diffTime = checkOut.getTime() - now.getTime();
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  const daysRemaining = getDaysRemaining();

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-white dark:bg-dark-surface rounded-xl border border-neutral-200 dark:border-dark-text-secondary/20 overflow-hidden ${className}`}
    >
      {/* Header */}
      <div className="p-4 border-b border-neutral-200 dark:border-dark-text-secondary/20">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary">
              Booking Details
            </h3>
            <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">
              Confirmation: {booking.confirmation_code}
            </p>
          </div>
          
          {/* Status Badge */}
          <div className={`flex items-center gap-2 px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(booking.status)}`}>
            {getStatusIcon(booking.status)}
            <span className="capitalize">{booking.status.replace('_', ' ')}</span>
          </div>
        </div>
      </div>

      {/* Basic Info */}
      <div className="p-4 space-y-4">
        {/* Stay Duration */}
        {daysRemaining > 0 && (
          <div className="bg-primary-50 dark:bg-primary-900/20 border border-primary-200 dark:border-primary-400/30 rounded-lg p-3">
            <div className="flex items-center gap-2 text-primary-700 dark:text-primary-300">
              <Calendar className="w-4 h-4" />
              <span className="text-sm font-medium">
                {daysRemaining === 1 ? '1 day remaining' : `${daysRemaining} days remaining`}
              </span>
            </div>
          </div>
        )}

        {/* Quick Info Grid */}
        <div className="grid grid-cols-2 gap-4">
          <div className="flex items-start gap-3">
            <MapPin className="w-5 h-5 text-neutral-500 dark:text-dark-text-secondary mt-0.5" />
            <div>
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">Room</p>
              <p className="font-medium text-neutral-900 dark:text-dark-text-primary">
                {booking.room_number} - {booking.room_type}
              </p>
            </div>
          </div>

          <div className="flex items-start gap-3">
            <Users className="w-5 h-5 text-neutral-500 dark:text-dark-text-secondary mt-0.5" />
            <div>
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">Guests</p>
              <p className="font-medium text-neutral-900 dark:text-dark-text-primary">
                {booking.adults} Adult{booking.adults !== 1 ? 's' : ''}
                {booking.children > 0 && `, ${booking.children} Child${booking.children !== 1 ? 'ren' : ''}`}
              </p>
            </div>
          </div>
        </div>

        {/* Dates */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">Check-in</p>
              <p className="font-medium text-neutral-900 dark:text-dark-text-primary">
                {formatDate(booking.check_in)}
              </p>
            </div>
            <div className="text-right">
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">Check-out</p>
              <p className="font-medium text-neutral-900 dark:text-dark-text-primary">
                {formatDate(booking.check_out)}
              </p>
            </div>
          </div>
        </div>

        {/* Expand/Collapse Button */}
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="w-full flex items-center justify-center gap-2 py-2 text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300 transition-colors"
        >
          <span className="text-sm font-medium">
            {isExpanded ? 'Show Less' : 'Show More Details'}
          </span>
          {isExpanded ? (
            <ChevronUp className="w-4 h-4" />
          ) : (
            <ChevronDown className="w-4 h-4" />
          )}
        </button>
      </div>

      {/* Expanded Details */}
      <motion.div
        initial={{ height: 0, opacity: 0 }}
        animate={{ 
          height: isExpanded ? 'auto' : 0, 
          opacity: isExpanded ? 1 : 0 
        }}
        transition={{ duration: 0.3, ease: "easeInOut" }}
        className="overflow-hidden"
      >
        <div className="px-4 pb-4 space-y-4 border-t border-neutral-200 dark:border-dark-text-secondary/20 pt-4">
          {/* Payment Info */}
          <div className="flex items-start gap-3">
            <CreditCard className="w-5 h-5 text-neutral-500 dark:text-dark-text-secondary mt-0.5" />
            <div className="flex-1">
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">Payment</p>
              <div className="flex items-center justify-between">
                <p className="font-medium text-neutral-900 dark:text-dark-text-primary">
                  {formatCurrency(booking.total_amount)}
                </p>
                <span className={`text-xs px-2 py-1 rounded-full ${
                  booking.payment_status === 'paid' 
                    ? 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-300'
                    : 'bg-orange-100 text-orange-800 dark:bg-orange-900/20 dark:text-orange-300'
                }`}>
                  {booking.payment_status}
                </span>
              </div>
            </div>
          </div>

          {/* Special Requests */}
          {booking.special_requests && (
            <div>
              <p className="text-sm text-neutral-500 dark:text-dark-text-secondary mb-1">
                Special Requests
              </p>
              <p className="text-sm text-neutral-700 dark:text-dark-text-primary bg-neutral-50 dark:bg-dark-bg rounded-lg p-3">
                {booking.special_requests}
              </p>
            </div>
          )}

          {/* Booking Date */}
          <div className="text-xs text-neutral-400 dark:text-dark-text-secondary border-t border-neutral-200 dark:border-dark-text-secondary/20 pt-3">
            Booked on {new Date(booking.created_at).toLocaleDateString('en-US', {
              month: 'long',
              day: 'numeric',
              year: 'numeric',
            })}
          </div>
        </div>
      </motion.div>
    </motion.div>
  );
};

export default BookingDetailsCard;