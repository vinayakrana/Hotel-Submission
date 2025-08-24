import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Users, 
  Bed, 
  Wifi, 
  Car, 
  Coffee, 
  Tv, 
  Bath, 
  Wind,
  Star,
  MapPin,
  ChevronLeft,
  ChevronRight,
  Heart,
  Share
} from 'lucide-react';
import { Room } from '../../types';

interface RoomCardProps {
  room: Room;
  onSelect: (room: Room) => void;
  className?: string;
}

const RoomCard: React.FC<RoomCardProps> = ({ room, onSelect, className = '' }) => {
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [isLiked, setIsLiked] = useState(false);

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const amenityIcons = {
    wifi: Wifi,
    parking: Car,
    breakfast: Coffee,
    tv: Tv,
    bathroom: Bath,
    ac: Wind,
  };

  const nextImage = () => {
    setCurrentImageIndex((prev) => 
      prev === room.images.length - 1 ? 0 : prev + 1
    );
  };

  const prevImage = () => {
    setCurrentImageIndex((prev) => 
      prev === 0 ? room.images.length - 1 : prev - 1
    );
  };

  const cardVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { 
      opacity: 1, 
      y: 0,
      transition: { duration: 0.4, ease: "easeOut" }
    },
  };

  return (
    <motion.div
      variants={cardVariants}
      initial="hidden"
      animate="visible"
      className={`bg-white dark:bg-dark-surface rounded-2xl overflow-hidden border border-neutral-200 dark:border-dark-text-secondary/20 shadow-sm hover:shadow-lg transition-all duration-300 ${className}`}
    >
      {/* Image Carousel */}
      <div className="relative aspect-[4/3] overflow-hidden">
        <motion.img
          key={currentImageIndex}
          src={room.images[currentImageIndex]}
          alt={`${room.type} - Image ${currentImageIndex + 1}`}
          className="w-full h-full object-cover"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
        />
        
        {/* Image Navigation */}
        {room.images.length > 1 && (
          <>
            <button
              onClick={prevImage}
              className="absolute left-2 top-1/2 -translate-y-1/2 bg-black/50 hover:bg-black/70 text-white p-2 rounded-full transition-all duration-200"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <button
              onClick={nextImage}
              className="absolute right-2 top-1/2 -translate-y-1/2 bg-black/50 hover:bg-black/70 text-white p-2 rounded-full transition-all duration-200"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
            
            {/* Image Indicators */}
            <div className="absolute bottom-4 left-1/2 -translate-x-1/2 flex gap-2">
              {room.images.map((_, index) => (
                <button
                  key={index}
                  onClick={() => setCurrentImageIndex(index)}
                  className={`w-2 h-2 rounded-full transition-all duration-200 ${
                    index === currentImageIndex 
                      ? 'bg-white' 
                      : 'bg-white/50'
                  }`}
                />
              ))}
            </div>
          </>
        )}

        {/* Action Buttons */}
        <div className="absolute top-4 right-4 flex gap-2">
          <button
            onClick={() => setIsLiked(!isLiked)}
            className="bg-black/50 hover:bg-black/70 text-white p-2 rounded-full transition-all duration-200"
          >
            <Heart className={`w-4 h-4 ${isLiked ? 'fill-current text-red-500' : ''}`} />
          </button>
          <button
            className="bg-black/50 hover:bg-black/70 text-white p-2 rounded-full transition-all duration-200"
          >
            <Share className="w-4 h-4" />
          </button>
        </div>

        {/* Room Features Badge */}
        {room.featured && (
          <div className="absolute top-4 left-4">
            <div className="bg-accent-orange text-white px-3 py-1 rounded-full text-sm font-medium flex items-center gap-1">
              <Star className="w-3 h-3 fill-current" />
              Featured
            </div>
          </div>
        )}

        {/* Availability Badge */}
        <div className="absolute bottom-4 right-4">
          <div className={`px-3 py-1 rounded-full text-sm font-medium ${
            room.availability === 'available'
              ? 'bg-green-500 text-white'
              : room.availability === 'limited'
              ? 'bg-orange-500 text-white'
              : 'bg-red-500 text-white'
          }`}>
            {room.availability === 'available' && 'Available'}
            {room.availability === 'limited' && `${room.rooms_left} left`}
            {room.availability === 'unavailable' && 'Booked'}
          </div>
        </div>
      </div>

      {/* Room Details */}
      <div className="p-5">
        {/* Header */}
        <div className="flex items-start justify-between mb-3">
          <div>
            <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary">
              {room.type}
            </h3>
            <p className="text-sm text-neutral-500 dark:text-dark-text-secondary flex items-center gap-1">
              <MapPin className="w-3 h-3" />
              {room.floor ? `Floor ${room.floor}` : 'Various Floors'}
            </p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-primary-600 dark:text-primary-400">
              {formatCurrency(room.price_per_night)}
            </div>
            <div className="text-sm text-neutral-500 dark:text-dark-text-secondary">
              per night
            </div>
          </div>
        </div>

        {/* Room Stats */}
        <div className="flex items-center gap-4 mb-4 text-sm text-neutral-600 dark:text-dark-text-secondary">
          <div className="flex items-center gap-1">
            <Users className="w-4 h-4" />
            <span>Up to {room.max_occupancy} guests</span>
          </div>
          <div className="flex items-center gap-1">
            <Bed className="w-4 h-4" />
            <span>{room.bed_type}</span>
          </div>
        </div>

        {/* Room Description */}
        <p className="text-sm text-neutral-600 dark:text-dark-text-secondary mb-4 line-clamp-2">
          {room.description}
        </p>

        {/* Amenities */}
        <div className="flex flex-wrap gap-2 mb-4">
          {room.amenities.slice(0, 6).map((amenity) => {
            const IconComponent = amenityIcons[amenity as keyof typeof amenityIcons] || Coffee;
            return (
              <div
                key={amenity}
                className="flex items-center gap-1 bg-neutral-100 dark:bg-dark-bg px-2 py-1 rounded-full text-xs text-neutral-600 dark:text-dark-text-secondary"
              >
                <IconComponent className="w-3 h-3" />
                <span className="capitalize">{amenity.replace('_', ' ')}</span>
              </div>
            );
          })}
          {room.amenities.length > 6 && (
            <div className="bg-neutral-100 dark:bg-dark-bg px-2 py-1 rounded-full text-xs text-neutral-600 dark:text-dark-text-secondary">
              +{room.amenities.length - 6} more
            </div>
          )}
        </div>

        {/* Rating */}
        <div className="flex items-center gap-2 mb-4">
          <div className="flex items-center gap-1">
            {[...Array(5)].map((_, i) => (
              <Star
                key={i}
                className={`w-4 h-4 ${
                  i < Math.floor(room.rating)
                    ? 'text-yellow-400 fill-current'
                    : 'text-neutral-300 dark:text-dark-text-secondary'
                }`}
              />
            ))}
          </div>
          <span className="text-sm font-medium text-neutral-900 dark:text-dark-text-primary">
            {room.rating}
          </span>
          <span className="text-sm text-neutral-500 dark:text-dark-text-secondary">
            ({room.reviews_count} reviews)
          </span>
        </div>

        {/* Select Button */}
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={() => onSelect(room)}
          disabled={room.availability === 'unavailable'}
          className={`w-full py-3 px-4 rounded-xl font-medium transition-all duration-200 ${
            room.availability === 'unavailable'
              ? 'bg-neutral-200 dark:bg-neutral-700 text-neutral-500 dark:text-neutral-400 cursor-not-allowed'
              : 'bg-primary-600 hover:bg-primary-700 text-white shadow-sm hover:shadow-md'
          }`}
        >
          {room.availability === 'unavailable' ? 'Not Available' : 'Select Room'}
        </motion.button>

        {/* Special Offers */}
        {room.special_offer && (
          <div className="mt-3 p-3 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg">
            <p className="text-sm font-medium text-green-800 dark:text-green-200">
              🎉 {room.special_offer}
            </p>
          </div>
        )}
      </div>
    </motion.div>
  );
};

export default RoomCard;