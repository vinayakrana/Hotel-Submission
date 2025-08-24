import { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Booking } from '../types';
import { userService } from '@/api/services';
import { useAuth } from '@/contexts/AuthContext';

// Mock booking data for development/demo
const mockActiveBooking: Booking & { guest_name: string } = {
  id: 'booking_demo_123',
  room_number: '504',
  room_type: 'Premium Suite',
  check_in: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(), // Yesterday
  check_out: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(), // 3 days from now
  adults: 2,
  children: 1,
  total_amount: 12999,
  status: 'checked_in',
  payment_status: 'paid',
  confirmation_code: 'HTL2024ABC',
  special_requests: 'Extra bed for child, late checkout if possible',
  created_at: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
  days_remaining: 3,
  guest_name: 'Dev User',
};

export const useActiveBooking = () => {
  const { isAuthenticated, isDevMode } = useAuth();
  const [mockBooking] = useState<Booking>(mockActiveBooking);

  // React Query for fetching active booking
  const {
    data: booking,
    isLoading,
    error,
    refetch,
  } = useQuery({
    queryKey: ['activeBooking'],
    queryFn: () => userService.getActiveBooking(),
    enabled: isAuthenticated && !isDevMode, // Only fetch if authenticated and not in dev mode
    retry: 1,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  // Return mock data in dev mode or if no real booking found
  const activeBooking = isDevMode || !booking ? mockBooking : booking;
  const hasActiveBooking = !!activeBooking;

  // Helper functions
  const getDaysRemaining = (booking: Booking): number => {
    const checkOut = new Date(booking.check_out);
    const now = new Date();
    const diffTime = checkOut.getTime() - now.getTime();
    return Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  };

  const getStayDuration = (booking: Booking): number => {
    const checkIn = new Date(booking.check_in);
    const checkOut = new Date(booking.check_out);
    const diffTime = checkOut.getTime() - checkIn.getTime();
    return Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  };

  const isCheckInDay = (booking: Booking): boolean => {
    const today = new Date();
    const checkIn = new Date(booking.check_in);
    return (
      today.getDate() === checkIn.getDate() &&
      today.getMonth() === checkIn.getMonth() &&
      today.getFullYear() === checkIn.getFullYear()
    );
  };

  const isCheckOutDay = (booking: Booking): boolean => {
    const today = new Date();
    const checkOut = new Date(booking.check_out);
    return (
      today.getDate() === checkOut.getDate() &&
      today.getMonth() === checkOut.getMonth() &&
      today.getFullYear() === checkOut.getFullYear()
    );
  };

  // Auto-refresh booking data periodically
  useEffect(() => {
    if (!isAuthenticated || isDevMode) return;

    const interval = setInterval(() => {
      refetch();
    }, 10 * 60 * 1000); // Refresh every 10 minutes

    return () => clearInterval(interval);
  }, [isAuthenticated, isDevMode, refetch]);

  return {
    booking: activeBooking,
    hasActiveBooking,
    isLoading: !isDevMode && isLoading,
    error: !isDevMode ? error : null,
    refetch,
    // Helper functions
    getDaysRemaining: () => activeBooking ? getDaysRemaining(activeBooking) : 0,
    getStayDuration: () => activeBooking ? getStayDuration(activeBooking) : 0,
    isCheckInDay: () => activeBooking ? isCheckInDay(activeBooking) : false,
    isCheckOutDay: () => activeBooking ? isCheckOutDay(activeBooking) : false,
  };
};