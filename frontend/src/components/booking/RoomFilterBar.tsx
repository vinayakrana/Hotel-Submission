import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Filter, 
  SlidersHorizontal, 
  X, 
  ChevronDown,
  Users,
  IndianRupee,
  Star,
  Bed
} from 'lucide-react';
import { RoomFilters } from '../../types';

interface RoomFilterBarProps {
  filters: RoomFilters;
  onFiltersChange: (filters: RoomFilters) => void;
  className?: string;
}

const RoomFilterBar: React.FC<RoomFilterBarProps> = ({ 
  filters, 
  onFiltersChange, 
  className = '' 
}) => {
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [tempFilters, setTempFilters] = useState<RoomFilters>(filters);

  const priceRanges = [
    { label: 'Under ₹5,000', min: 0, max: 5000 },
    { label: '₹5,000 - ₹10,000', min: 5000, max: 10000 },
    { label: '₹10,000 - ₹20,000', min: 10000, max: 20000 },
    { label: 'Above ₹20,000', min: 20000, max: 999999 },
  ];

  const roomTypes = [
    'Standard Room',
    'Deluxe Room', 
    'Premium Suite',
    'Executive Suite',
    'Presidential Suite'
  ];

  const bedTypes = [
    'Single Bed',
    'Double Bed',
    'Queen Bed', 
    'King Bed',
    'Twin Beds'
  ];

  const amenities = [
    'wifi',
    'parking',
    'breakfast',
    'tv',
    'bathroom',
    'ac',
    'room_service',
    'gym_access',
    'pool_access',
    'spa_access'
  ];

  const applyFilters = () => {
    onFiltersChange(tempFilters);
    setShowAdvanced(false);
  };

  const resetFilters = () => {
    const defaultFilters: RoomFilters = {
      priceRange: { min: 0, max: 999999 },
      roomType: [],
      bedType: [],
      maxOccupancy: undefined,
      amenities: [],
      rating: 0,
      sortBy: 'price_asc'
    };
    setTempFilters(defaultFilters);
    onFiltersChange(defaultFilters);
  };

  const activeFiltersCount = 
    (filters.roomType?.length || 0) +
    (filters.bedType?.length || 0) +
    (filters.amenities?.length || 0) +
    (filters.maxOccupancy ? 1 : 0) +
    (filters.rating > 0 ? 1 : 0) +
    (filters.priceRange.min > 0 || filters.priceRange.max < 999999 ? 1 : 0);

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Main Filter Bar */}
      <div className="flex items-center gap-3 overflow-x-auto pb-2">
        {/* Sort Dropdown */}
        <div className="relative flex-shrink-0">
          <select
            value={filters.sortBy}
            onChange={(e) => onFiltersChange({ ...filters, sortBy: e.target.value as any })}
            className="appearance-none bg-white dark:bg-dark-surface border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg px-4 py-2 pr-8 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="rating_desc">Rating: High to Low</option>
            <option value="popularity">Most Popular</option>
          </select>
          <ChevronDown className="absolute right-2 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-500 pointer-events-none" />
        </div>

        {/* Quick Filters */}
        <div className="flex gap-2 flex-shrink-0">
          {priceRanges.map((range) => (
            <button
              key={range.label}
              onClick={() => onFiltersChange({ 
                ...filters, 
                priceRange: { min: range.min, max: range.max }
              })}
              className={`px-3 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
                filters.priceRange.min === range.min && filters.priceRange.max === range.max
                  ? 'bg-primary-600 text-white'
                  : 'bg-neutral-100 dark:bg-dark-surface text-neutral-700 dark:text-dark-text-primary hover:bg-neutral-200 dark:hover:bg-dark-bg'
              }`}
            >
              {range.label}
            </button>
          ))}
        </div>

        {/* Advanced Filters Button */}
        <button
          onClick={() => setShowAdvanced(!showAdvanced)}
          className="flex items-center gap-2 px-4 py-2 bg-white dark:bg-dark-surface border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg text-sm font-medium text-neutral-700 dark:text-dark-text-primary hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors flex-shrink-0"
        >
          <SlidersHorizontal className="w-4 h-4" />
          Filters
          {activeFiltersCount > 0 && (
            <span className="bg-primary-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
              {activeFiltersCount}
            </span>
          )}
        </button>

        {/* Clear Filters */}
        {activeFiltersCount > 0 && (
          <button
            onClick={resetFilters}
            className="flex items-center gap-1 px-3 py-2 text-sm text-neutral-600 dark:text-dark-text-secondary hover:text-neutral-900 dark:hover:text-dark-text-primary transition-colors flex-shrink-0"
          >
            <X className="w-4 h-4" />
            Clear
          </button>
        )}
      </div>

      {/* Advanced Filters Modal */}
      {showAdvanced && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -10 }}
          className="bg-white dark:bg-dark-surface border border-neutral-200 dark:border-dark-text-secondary/20 rounded-xl p-6 shadow-lg"
        >
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary">
              Filter Rooms
            </h3>
            <button
              onClick={() => setShowAdvanced(false)}
              className="p-1 hover:bg-neutral-100 dark:hover:bg-dark-bg rounded-lg transition-colors"
            >
              <X className="w-5 h-5 text-neutral-500 dark:text-dark-text-secondary" />
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Room Type */}
            <div>
              <label className="block text-sm font-medium text-neutral-900 dark:text-dark-text-primary mb-3">
                Room Type
              </label>
              <div className="space-y-2 max-h-40 overflow-y-auto">
                {roomTypes.map((type) => (
                  <label key={type} className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={tempFilters.roomType?.includes(type) || false}
                      onChange={(e) => {
                        const updatedTypes = e.target.checked
                          ? [...(tempFilters.roomType || []), type]
                          : (tempFilters.roomType || []).filter(t => t !== type);
                        setTempFilters({ ...tempFilters, roomType: updatedTypes });
                      }}
                      className="rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm text-neutral-700 dark:text-dark-text-primary">
                      {type}
                    </span>
                  </label>
                ))}
              </div>
            </div>

            {/* Bed Type */}
            <div>
              <label className="block text-sm font-medium text-neutral-900 dark:text-dark-text-primary mb-3">
                Bed Type
              </label>
              <div className="space-y-2 max-h-40 overflow-y-auto">
                {bedTypes.map((type) => (
                  <label key={type} className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={tempFilters.bedType?.includes(type) || false}
                      onChange={(e) => {
                        const updatedTypes = e.target.checked
                          ? [...(tempFilters.bedType || []), type]
                          : (tempFilters.bedType || []).filter(t => t !== type);
                        setTempFilters({ ...tempFilters, bedType: updatedTypes });
                      }}
                      className="rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm text-neutral-700 dark:text-dark-text-primary">
                      {type}
                    </span>
                  </label>
                ))}
              </div>
            </div>

            {/* Amenities */}
            <div>
              <label className="block text-sm font-medium text-neutral-900 dark:text-dark-text-primary mb-3">
                Amenities
              </label>
              <div className="space-y-2 max-h-40 overflow-y-auto">
                {amenities.map((amenity) => (
                  <label key={amenity} className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={tempFilters.amenities?.includes(amenity) || false}
                      onChange={(e) => {
                        const updatedAmenities = e.target.checked
                          ? [...(tempFilters.amenities || []), amenity]
                          : (tempFilters.amenities || []).filter(a => a !== amenity);
                        setTempFilters({ ...tempFilters, amenities: updatedAmenities });
                      }}
                      className="rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                    />
                    <span className="text-sm text-neutral-700 dark:text-dark-text-primary capitalize">
                      {amenity.replace('_', ' ')}
                    </span>
                  </label>
                ))}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
            {/* Max Occupancy */}
            <div>
              <label className="block text-sm font-medium text-neutral-900 dark:text-dark-text-primary mb-3">
                Maximum Guests
              </label>
              <div className="flex items-center gap-2">
                <Users className="w-5 h-5 text-neutral-500 dark:text-dark-text-secondary" />
                <select
                  value={tempFilters.maxOccupancy || ''}
                  onChange={(e) => setTempFilters({ 
                    ...tempFilters, 
                    maxOccupancy: e.target.value ? parseInt(e.target.value) : undefined 
                  })}
                  className="flex-1 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="">Any</option>
                  <option value="1">1 Guest</option>
                  <option value="2">2 Guests</option>
                  <option value="3">3 Guests</option>
                  <option value="4">4 Guests</option>
                  <option value="5">5+ Guests</option>
                </select>
              </div>
            </div>

            {/* Minimum Rating */}
            <div>
              <label className="block text-sm font-medium text-neutral-900 dark:text-dark-text-primary mb-3">
                Minimum Rating
              </label>
              <div className="flex items-center gap-2">
                <Star className="w-5 h-5 text-neutral-500 dark:text-dark-text-secondary" />
                <select
                  value={tempFilters.rating}
                  onChange={(e) => setTempFilters({ 
                    ...tempFilters, 
                    rating: parseFloat(e.target.value) 
                  })}
                  className="flex-1 border border-neutral-300 dark:border-dark-text-secondary/30 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="0">Any Rating</option>
                  <option value="3">3+ Stars</option>
                  <option value="4">4+ Stars</option>
                  <option value="4.5">4.5+ Stars</option>
                </select>
              </div>
            </div>
          </div>

          {/* Price Range Slider */}
          <div className="mt-6">
            <label className="block text-sm font-medium text-neutral-900 dark:text-dark-text-primary mb-3">
              Price Range per Night
            </label>
            <div className="px-3">
              <div className="flex items-center gap-4">
                <div className="flex-1">
                  <input
                    type="range"
                    min="0"
                    max="50000"
                    step="1000"
                    value={tempFilters.priceRange.min}
                    onChange={(e) => setTempFilters({
                      ...tempFilters,
                      priceRange: { ...tempFilters.priceRange, min: parseInt(e.target.value) }
                    })}
                    className="w-full accent-primary-600"
                  />
                </div>
                <div className="flex-1">
                  <input
                    type="range"
                    min="0"
                    max="50000"
                    step="1000"
                    value={tempFilters.priceRange.max === 999999 ? 50000 : tempFilters.priceRange.max}
                    onChange={(e) => setTempFilters({
                      ...tempFilters,
                      priceRange: { ...tempFilters.priceRange, max: parseInt(e.target.value) }
                    })}
                    className="w-full accent-primary-600"
                  />
                </div>
              </div>
              <div className="flex justify-between mt-2 text-sm text-neutral-600 dark:text-dark-text-secondary">
                <span>₹{tempFilters.priceRange.min.toLocaleString()}</span>
                <span>₹{tempFilters.priceRange.max === 999999 ? '50,000+' : tempFilters.priceRange.max.toLocaleString()}</span>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-3 mt-8">
            <button
              onClick={resetFilters}
              className="flex-1 px-4 py-2 border border-neutral-300 dark:border-dark-text-secondary/30 text-neutral-700 dark:text-dark-text-primary rounded-lg hover:bg-neutral-50 dark:hover:bg-dark-bg transition-colors"
            >
              Reset All
            </button>
            <button
              onClick={applyFilters}
              className="flex-1 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
            >
              Apply Filters
            </button>
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default RoomFilterBar;