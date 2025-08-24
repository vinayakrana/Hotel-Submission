import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { ArrowLeft, Search, MapPin, Filter } from 'lucide-react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Room, RoomFilters } from '../types';
import { hotelService } from '@/api/services';
import RoomCard from '@/components/booking/RoomCard';
import RoomFilterBar from '@/components/booking/RoomFilterBar';
import BookingModal from '@/components/booking/BookingModal';
import LoadingSpinner from '@/components/common/LoadingSpinner';

// Mock room data for development
const mockRooms: Room[] = [
  {
    id: 'room_1',
    number: '101',
    type: 'Standard Room',
    description: 'Comfortable standard room with modern amenities and city view. Perfect for business travelers and couples.',
    price_per_night: 4500,
    max_occupancy: 2,
    bed_type: 'Queen Bed',
    floor: 1,
    images: [
      'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=800',
      'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=800',
      'https://images.unsplash.com/photo-1590490360182-c33d57733427?w=800'
    ],
    amenities: ['wifi', 'tv', 'ac', 'bathroom', 'room_service'],
    availability: 'available',
    rating: 4.2,
    reviews_count: 128,
    featured: false,
    rooms_left: 0
  },
  {
    id: 'room_2',
    number: '201',
    type: 'Deluxe Room',
    description: 'Spacious deluxe room with premium furnishings, work desk, and beautiful garden view.',
    price_per_night: 7500,
    max_occupancy: 3,
    bed_type: 'King Bed',
    floor: 2,
    images: [
      'https://images.unsplash.com/photo-1611892440504-42a792e24d32?w=800',
      'https://images.unsplash.com/photo-1584132967334-10e028bd69f7?w=800',
      'https://images.unsplash.com/photo-1566665797739-1674de7a421a?w=800'
    ],
    amenities: ['wifi', 'tv', 'ac', 'bathroom', 'room_service', 'breakfast', 'parking'],
    availability: 'limited',
    rating: 4.5,
    reviews_count: 89,
    featured: true,
    rooms_left: 2,
    special_offer: 'Free breakfast included!'
  },
  {
    id: 'room_3',
    number: '301',
    type: 'Premium Suite',
    description: 'Luxurious suite with separate living area, marble bathroom, and panoramic city views.',
    price_per_night: 12500,
    max_occupancy: 4,
    bed_type: 'King Bed',
    floor: 3,
    images: [
      'https://images.unsplash.com/photo-1520637836862-4d197d17c2a4?w=800',
      'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=800',
      'https://images.unsplash.com/photo-1595576508898-0ad5c879a061?w=800'
    ],
    amenities: ['wifi', 'tv', 'ac', 'bathroom', 'room_service', 'breakfast', 'parking', 'spa_access', 'gym_access'],
    availability: 'available',
    rating: 4.8,
    reviews_count: 156,
    featured: true,
    rooms_left: 0
  },
  {
    id: 'room_4',
    number: '401',
    type: 'Executive Suite',
    description: 'Executive suite with premium amenities, private balcony, and complimentary business center access.',
    price_per_night: 18900,
    max_occupancy: 4,
    bed_type: 'King Bed',
    floor: 4,
    images: [
      'https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=800',
      'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=800',
      'https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=800'
    ],
    amenities: ['wifi', 'tv', 'ac', 'bathroom', 'room_service', 'breakfast', 'parking', 'spa_access', 'gym_access', 'pool_access'],
    availability: 'available',
    rating: 4.9,
    reviews_count: 92,
    featured: false,
    rooms_left: 0
  },
  {
    id: 'room_5',
    number: '501',
    type: 'Presidential Suite',
    description: 'The ultimate luxury experience with butler service, private dining area, and exclusive terrace.',
    price_per_night: 35000,
    max_occupancy: 6,
    bed_type: 'King Bed',
    floor: 5,
    images: [
      'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=800',
      'https://images.unsplash.com/photo-1568495248636-6432b97bd949?w=800',
      'https://images.unsplash.com/photo-1590490360182-c33d57733427?w=800'
    ],
    amenities: ['wifi', 'tv', 'ac', 'bathroom', 'room_service', 'breakfast', 'parking', 'spa_access', 'gym_access', 'pool_access'],
    availability: 'limited',
    rating: 5.0,
    reviews_count: 45,
    featured: true,
    rooms_left: 1,
    special_offer: 'Complimentary spa treatment and airport transfer'
  }
];

const BookingPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [selectedRoom, setSelectedRoom] = useState<Room | null>(null);
  const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '');
  const [filters, setFilters] = useState<RoomFilters>({
    priceRange: { min: 0, max: 999999 },
    roomType: [],
    bedType: [],
    maxOccupancy: undefined,
    amenities: [],
    rating: 0,
    sortBy: 'price_asc'
  });

  // Extract date parameters from URL if available
  const checkIn = searchParams.get('checkin') || '';
  const checkOut = searchParams.get('checkout') || '';
  const guests = parseInt(searchParams.get('guests') || '1');

  // Mock API call - in real app this would fetch from backend
  const { data: rooms = mockRooms, isLoading, error } = useQuery({
    queryKey: ['rooms', filters, searchQuery],
    queryFn: async () => {
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 500));
      
      // Apply filters to mock data
      let filteredRooms = [...mockRooms];
      
      // Search query filter
      if (searchQuery) {
        filteredRooms = filteredRooms.filter(room =>
          room.type.toLowerCase().includes(searchQuery.toLowerCase()) ||
          room.description.toLowerCase().includes(searchQuery.toLowerCase())
        );
      }
      
      // Price range filter
      filteredRooms = filteredRooms.filter(room =>
        room.price_per_night >= filters.priceRange.min &&
        room.price_per_night <= filters.priceRange.max
      );
      
      // Room type filter
      if (filters.roomType && filters.roomType.length > 0) {
        filteredRooms = filteredRooms.filter(room =>
          filters.roomType!.includes(room.type)
        );
      }
      
      // Bed type filter
      if (filters.bedType && filters.bedType.length > 0) {
        filteredRooms = filteredRooms.filter(room =>
          filters.bedType!.includes(room.bed_type)
        );
      }
      
      // Max occupancy filter
      if (filters.maxOccupancy) {
        filteredRooms = filteredRooms.filter(room =>
          room.max_occupancy >= filters.maxOccupancy!
        );
      }
      
      // Amenities filter
      if (filters.amenities && filters.amenities.length > 0) {
        filteredRooms = filteredRooms.filter(room =>
          filters.amenities!.every(amenity => room.amenities.includes(amenity))
        );
      }
      
      // Rating filter
      if (filters.rating > 0) {
        filteredRooms = filteredRooms.filter(room => room.rating >= filters.rating);
      }
      
      // Sort rooms
      switch (filters.sortBy) {
        case 'price_asc':
          filteredRooms.sort((a, b) => a.price_per_night - b.price_per_night);
          break;
        case 'price_desc':
          filteredRooms.sort((a, b) => b.price_per_night - a.price_per_night);
          break;
        case 'rating_desc':
          filteredRooms.sort((a, b) => b.rating - a.rating);
          break;
        case 'popularity':
          filteredRooms.sort((a, b) => b.reviews_count - a.reviews_count);
          break;
      }
      
      return filteredRooms;
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  const handleRoomSelect = (room: Room) => {
    setSelectedRoom(room);
    setIsBookingModalOpen(true);
  };

  const handleBookingComplete = (booking: any) => {
    // In real app, this would send booking to backend
    console.log('Booking completed:', booking);
    
    // Navigate to chat with booking confirmation message
    navigate('/?message=My booking has been confirmed! Can you help me with check-in details?');
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { 
      opacity: 1, 
      y: 0,
      transition: { duration: 0.4, ease: "easeOut" }
    }
  };

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg">
      {/* Header */}
      <header className="bg-white dark:bg-dark-surface border-b border-neutral-200 dark:border-dark-text-secondary/20 sticky top-0 z-40">
        <div className="px-4 py-4">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/')}
              className="p-2 -ml-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-dark-bg transition-colors"
            >
              <ArrowLeft className="w-5 h-5 text-neutral-700 dark:text-dark-text-primary" />
            </button>
            
            <div className="flex-1">
              <h1 className="text-xl font-bold text-neutral-900 dark:text-dark-text-primary">
                Select Your Room
              </h1>
              {checkIn && checkOut && (
                <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">
                  {new Date(checkIn).toLocaleDateString()} - {new Date(checkOut).toLocaleDateString()} • {guests} guest{guests > 1 ? 's' : ''}
                </p>
              )}
            </div>
            
            <div className="flex items-center gap-2 text-sm text-neutral-500 dark:text-dark-text-secondary">
              <MapPin className="w-4 h-4" />
              <span>AI Hotel</span>
            </div>
          </div>
          
          {/* Search Bar */}
          <div className="mt-4 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-500 dark:text-dark-text-secondary" />
            <input
              type="text"
              placeholder="Search rooms..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-3 bg-neutral-100 dark:bg-dark-bg border border-neutral-200 dark:border-dark-text-secondary/30 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:bg-white dark:focus:bg-dark-surface transition-colors"
            />
          </div>
        </div>
      </header>

      {/* Filter Bar */}
      <div className="sticky top-[140px] z-30 bg-white dark:bg-dark-surface border-b border-neutral-200 dark:border-dark-text-secondary/20 px-4 py-3">
        <RoomFilterBar 
          filters={filters} 
          onFiltersChange={setFilters}
        />
      </div>

      {/* Main Content */}
      <main className="px-4 py-6">
        {/* Results Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary">
              Available Rooms
            </h2>
            <p className="text-sm text-neutral-500 dark:text-dark-text-secondary">
              {isLoading ? 'Loading...' : `${rooms.length} room${rooms.length !== 1 ? 's' : ''} found`}
            </p>
          </div>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-12">
            <LoadingSpinner />
          </div>
        )}

        {/* Error State */}
        {error && (
          <div className="text-center py-12">
            <p className="text-red-600 dark:text-red-400 mb-4">
              Failed to load rooms. Please try again.
            </p>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
            >
              Retry
            </button>
          </div>
        )}

        {/* No Results */}
        {!isLoading && !error && rooms.length === 0 && (
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-neutral-100 dark:bg-dark-surface rounded-full flex items-center justify-center mx-auto mb-4">
              <Search className="w-8 h-8 text-neutral-400 dark:text-dark-text-secondary" />
            </div>
            <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-2">
              No rooms found
            </h3>
            <p className="text-neutral-600 dark:text-dark-text-secondary mb-4">
              Try adjusting your filters or search criteria
            </p>
            <button
              onClick={() => {
                setFilters({
                  priceRange: { min: 0, max: 999999 },
                  roomType: [],
                  bedType: [],
                  maxOccupancy: undefined,
                  amenities: [],
                  rating: 0,
                  sortBy: 'price_asc'
                });
                setSearchQuery('');
              }}
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
            >
              Clear Filters
            </button>
          </div>
        )}

        {/* Rooms Grid */}
        {!isLoading && !error && rooms.length > 0 && (
          <motion.div
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="grid grid-cols-1 lg:grid-cols-2 gap-6"
          >
            {rooms.map((room) => (
              <motion.div key={room.id} variants={itemVariants}>
                <RoomCard 
                  room={room} 
                  onSelect={handleRoomSelect}
                />
              </motion.div>
            ))}
          </motion.div>
        )}
      </main>

      {/* Booking Modal */}
      <BookingModal
        isOpen={isBookingModalOpen}
        onClose={() => setIsBookingModalOpen(false)}
        room={selectedRoom}
        onBookingComplete={handleBookingComplete}
      />
    </div>
  );
};

export default BookingPage;