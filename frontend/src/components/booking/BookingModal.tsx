import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  X, 
  Calendar, 
  Users, 
  ArrowLeft,
  ArrowRight,
  Check,
  AlertCircle,
  CreditCard
} from 'lucide-react';
import { Room, BookingDetails } from '../../types';

interface BookingModalProps {
  isOpen: boolean;
  onClose: () => void;
  room: Room | null;
  onBookingComplete: (booking: BookingDetails) => void;
}

type BookingStep = 'dates' | 'guests' | 'details' | 'summary';

const BookingModal: React.FC<BookingModalProps> = ({ 
  isOpen, 
  onClose, 
  room, 
  onBookingComplete 
}) => {
  const [currentStep, setCurrentStep] = useState<BookingStep>('dates');
  const [bookingData, setBookingData] = useState<Partial<BookingDetails>>({
    room_id: room?.id,
    room_number: room?.number || '',
    room_type: room?.type || '',
    check_in: '',
    check_out: '',
    adults: 1,
    children: 0,
    total_amount: 0,
    special_requests: '',
    guest_name: '',
    guest_email: '',
    guest_phone: '',
  });

  const steps = [
    { key: 'dates', title: 'Select Dates', icon: Calendar },
    { key: 'guests', title: 'Guests', icon: Users },
    { key: 'details', title: 'Details', icon: AlertCircle },
    { key: 'summary', title: 'Summary', icon: Check },
  ];

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const calculateTotal = () => {
    if (!room || !bookingData.check_in || !bookingData.check_out) return 0;
    
    const checkIn = new Date(bookingData.check_in);
    const checkOut = new Date(bookingData.check_out);
    const nights = Math.ceil((checkOut.getTime() - checkIn.getTime()) / (1000 * 60 * 60 * 24));
    
    return nights * room.price_per_night;
  };

  const nextStep = () => {
    const stepOrder: BookingStep[] = ['dates', 'guests', 'details', 'summary'];
    const currentIndex = stepOrder.indexOf(currentStep);
    if (currentIndex < stepOrder.length - 1) {
      setCurrentStep(stepOrder[currentIndex + 1]);
    }
  };

  const prevStep = () => {
    const stepOrder: BookingStep[] = ['dates', 'guests', 'details', 'summary'];
    const currentIndex = stepOrder.indexOf(currentStep);
    if (currentIndex > 0) {
      setCurrentStep(stepOrder[currentIndex - 1]);
    }
  };

  const completeBooking = () => {
    const total = calculateTotal();
    const finalBooking: BookingDetails = {
      ...bookingData,
      id: `booking_${Date.now()}`,
      total_amount: total,
      status: 'confirmed',
      payment_status: 'pending',
      confirmation_code: `HTL${Math.random().toString(36).substring(2, 8).toUpperCase()}`,
      created_at: new Date().toISOString(),
    } as BookingDetails;

    onBookingComplete(finalBooking);
    onClose();
  };

  if (!isOpen || !room) return null;

  const modalVariants = {
    hidden: { opacity: 0, scale: 0.95 },
    visible: { 
      opacity: 1, 
      scale: 1,
      transition: { duration: 0.3, ease: "easeOut" }
    },
    exit: { 
      opacity: 0, 
      scale: 0.95,
      transition: { duration: 0.2 }
    }
  };

  const contentVariants = {
    hidden: { opacity: 0, x: 20 },
    visible: { 
      opacity: 1, 
      x: 0,
      transition: { duration: 0.4, ease: "easeOut" }
    },
    exit: { 
      opacity: 0, 
      x: -20,
      transition: { duration: 0.2 }
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
          onClick={onClose}
        >
          <motion.div
            variants={modalVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-2xl bg-white dark:bg-dark-surface rounded-2xl shadow-2xl overflow-hidden max-h-[90vh] flex flex-col"
          >
            {/* Header */}
            <div className="p-6 border-b border-neutral-200 dark:border-dark-text-secondary/20">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold text-neutral-900 dark:text-dark-text-primary">
                    Book {room.type}
                  </h2>
                  <p className="text-neutral-600 dark:text-dark-text-secondary">
                    {formatCurrency(room.price_per_night)} per night
                  </p>
                </div>
                <button
                  onClick={onClose}
                  className="p-2 hover:bg-neutral-100 dark:hover:bg-dark-bg rounded-lg transition-colors"
                >
                  <X className="w-6 h-6 text-neutral-500 dark:text-dark-text-secondary" />
                </button>
              </div>

              {/* Step Indicator */}
              <div className="flex items-center gap-2 mt-6">
                {steps.map((step, index) => {
                  const isActive = step.key === currentStep;
                  const isCompleted = steps.findIndex(s => s.key === currentStep) > index;
                  const StepIcon = step.icon;

                  return (
                    <React.Fragment key={step.key}>
                      <div className={`flex items-center gap-2 px-3 py-2 rounded-lg transition-colors ${
                        isActive 
                          ? 'bg-primary-100 dark:bg-primary-900/20 text-primary-700 dark:text-primary-300'
                          : isCompleted
                          ? 'bg-green-100 dark:bg-green-900/20 text-green-700 dark:text-green-300'
                          : 'text-neutral-500 dark:text-dark-text-secondary'
                      }`}>
                        <StepIcon className="w-4 h-4" />
                        <span className="text-sm font-medium">{step.title}</span>
                      </div>
                      {index < steps.length - 1 && (
                        <ArrowRight className="w-4 h-4 text-neutral-300 dark:text-dark-text-secondary" />
                      )}
                    </React.Fragment>
                  );
                })}
              </div>
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto p-6">
              <AnimatePresence mode="wait">
                <motion.div
                  key={currentStep}
                  variants={contentVariants}
                  initial="hidden"
                  animate="visible"
                  exit="exit"
                >
                  {/* Date Selection Step */}
                  {currentStep === 'dates' && (
                    <div className="space-y-6">
                      <div>
                        <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-4">
                          Select Your Dates
                        </h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Check-in Date
                            </label>
                            <input
                              type="date"
                              value={bookingData.check_in}
                              min={new Date().toISOString().split('T')[0]}
                              onChange={(e) => setBookingData({ ...bookingData, check_in: e.target.value })}
                              className="w-full px-4 py-3 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                            />
                          </div>
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Check-out Date
                            </label>
                            <input
                              type="date"
                              value={bookingData.check_out}
                              min={bookingData.check_in || new Date().toISOString().split('T')[0]}
                              onChange={(e) => setBookingData({ ...bookingData, check_out: e.target.value })}
                              className="w-full px-4 py-3 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                            />
                          </div>
                        </div>
                        {bookingData.check_in && bookingData.check_out && (
                          <div className="mt-4 p-4 bg-primary-50 dark:bg-primary-900/20 rounded-lg">
                            <p className="text-primary-700 dark:text-primary-300 font-medium">
                              {Math.ceil((new Date(bookingData.check_out).getTime() - new Date(bookingData.check_in).getTime()) / (1000 * 60 * 60 * 24))} nights
                            </p>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Guest Selection Step */}
                  {currentStep === 'guests' && (
                    <div className="space-y-6">
                      <div>
                        <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-4">
                          How many guests?
                        </h3>
                        <div className="grid grid-cols-2 gap-4">
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Adults
                            </label>
                            <div className="flex items-center gap-3">
                              <button
                                onClick={() => setBookingData({ 
                                  ...bookingData, 
                                  adults: Math.max(1, (bookingData.adults || 1) - 1) 
                                })}
                                className="w-10 h-10 flex items-center justify-center border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors"
                              >
                                -
                              </button>
                              <span className="text-lg font-medium text-neutral-900 dark:text-dark-text-primary w-8 text-center">
                                {bookingData.adults || 1}
                              </span>
                              <button
                                onClick={() => setBookingData({ 
                                  ...bookingData, 
                                  adults: Math.min(room.max_occupancy, (bookingData.adults || 1) + 1) 
                                })}
                                className="w-10 h-10 flex items-center justify-center border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors"
                              >
                                +
                              </button>
                            </div>
                          </div>
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Children
                            </label>
                            <div className="flex items-center gap-3">
                              <button
                                onClick={() => setBookingData({ 
                                  ...bookingData, 
                                  children: Math.max(0, (bookingData.children || 0) - 1) 
                                })}
                                className="w-10 h-10 flex items-center justify-center border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors"
                              >
                                -
                              </button>
                              <span className="text-lg font-medium text-neutral-900 dark:text-dark-text-primary w-8 text-center">
                                {bookingData.children || 0}
                              </span>
                              <button
                                onClick={() => setBookingData({ 
                                  ...bookingData, 
                                  children: Math.min(
                                    room.max_occupancy - (bookingData.adults || 1), 
                                    (bookingData.children || 0) + 1
                                  ) 
                                })}
                                className="w-10 h-10 flex items-center justify-center border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors"
                              >
                                +
                              </button>
                            </div>
                          </div>
                        </div>
                        <p className="text-sm text-neutral-500 dark:text-dark-text-secondary mt-2">
                          Maximum {room.max_occupancy} guests for this room
                        </p>
                      </div>
                    </div>
                  )}

                  {/* Guest Details Step */}
                  {currentStep === 'details' && (
                    <div className="space-y-6">
                      <div>
                        <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-4">
                          Guest Information
                        </h3>
                        <div className="grid grid-cols-1 gap-4">
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Full Name *
                            </label>
                            <input
                              type="text"
                              value={bookingData.guest_name}
                              onChange={(e) => setBookingData({ ...bookingData, guest_name: e.target.value })}
                              className="w-full px-4 py-3 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                              placeholder="Enter your full name"
                            />
                          </div>
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Email Address *
                            </label>
                            <input
                              type="email"
                              value={bookingData.guest_email}
                              onChange={(e) => setBookingData({ ...bookingData, guest_email: e.target.value })}
                              className="w-full px-4 py-3 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                              placeholder="Enter your email"
                            />
                          </div>
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Phone Number *
                            </label>
                            <input
                              type="tel"
                              value={bookingData.guest_phone}
                              onChange={(e) => setBookingData({ ...bookingData, guest_phone: e.target.value })}
                              className="w-full px-4 py-3 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                              placeholder="Enter your phone number"
                            />
                          </div>
                          <div>
                            <label className="block text-sm font-medium text-neutral-700 dark:text-dark-text-primary mb-2">
                              Special Requests (Optional)
                            </label>
                            <textarea
                              value={bookingData.special_requests}
                              onChange={(e) => setBookingData({ ...bookingData, special_requests: e.target.value })}
                              rows={3}
                              className="w-full px-4 py-3 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                              placeholder="Any special requests or preferences..."
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Summary Step */}
                  {currentStep === 'summary' && (
                    <div className="space-y-6">
                      <div>
                        <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-4">
                          Booking Summary
                        </h3>
                        <div className="bg-neutral-50 dark:bg-dark-bg rounded-xl p-6 space-y-4">
                          <div className="flex justify-between">
                            <span className="text-neutral-600 dark:text-dark-text-secondary">Room</span>
                            <span className="font-medium text-neutral-900 dark:text-dark-text-primary">
                              {room.type}
                            </span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-neutral-600 dark:text-dark-text-secondary">Dates</span>
                            <span className="font-medium text-neutral-900 dark:text-dark-text-primary">
                              {new Date(bookingData.check_in!).toLocaleDateString()} - {new Date(bookingData.check_out!).toLocaleDateString()}
                            </span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-neutral-600 dark:text-dark-text-secondary">Guests</span>
                            <span className="font-medium text-neutral-900 dark:text-dark-text-primary">
                              {bookingData.adults} Adult{(bookingData.adults || 1) > 1 ? 's' : ''}
                              {(bookingData.children || 0) > 0 && `, ${bookingData.children} Child${(bookingData.children || 0) > 1 ? 'ren' : ''}`}
                            </span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-neutral-600 dark:text-dark-text-secondary">Nights</span>
                            <span className="font-medium text-neutral-900 dark:text-dark-text-primary">
                              {Math.ceil((new Date(bookingData.check_out!).getTime() - new Date(bookingData.check_in!).getTime()) / (1000 * 60 * 60 * 24))}
                            </span>
                          </div>
                          <hr className="border-neutral-200 dark:border-dark-text-secondary/20" />
                          <div className="flex justify-between text-lg font-bold">
                            <span className="text-neutral-900 dark:text-dark-text-primary">Total</span>
                            <span className="text-primary-600 dark:text-primary-400">
                              {formatCurrency(calculateTotal())}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>
            </div>

            {/* Footer */}
            <div className="p-6 border-t border-neutral-200 dark:border-dark-text-secondary/20">
              <div className="flex gap-3">
                {currentStep !== 'dates' && (
                  <button
                    onClick={prevStep}
                    className="flex items-center gap-2 px-4 py-2 border border-neutral-300 dark:border-dark-text-secondary/30 text-neutral-700 dark:text-dark-text-primary rounded-lg hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors"
                  >
                    <ArrowLeft className="w-4 h-4" />
                    Back
                  </button>
                )}
                
                <div className="flex-1" />
                
                {currentStep === 'summary' ? (
                  <button
                    onClick={completeBooking}
                    disabled={!bookingData.guest_name || !bookingData.guest_email || !bookingData.guest_phone}
                    className="flex items-center gap-2 px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    <CreditCard className="w-4 h-4" />
                    Complete Booking
                  </button>
                ) : (
                  <button
                    onClick={nextStep}
                    disabled={
                      (currentStep === 'dates' && (!bookingData.check_in || !bookingData.check_out)) ||
                      (currentStep === 'guests' && !bookingData.adults) ||
                      (currentStep === 'details' && (!bookingData.guest_name || !bookingData.guest_email || !bookingData.guest_phone))
                    }
                    className="flex items-center gap-2 px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    Next
                    <ArrowRight className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default BookingModal;