import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Wifi, NfcIcon, QrCode, Copy, Download } from 'lucide-react';
import { Booking } from '../../types';

interface DigitalKeyCardProps {
  booking: Booking;
  className?: string;
}

const DigitalKeyCard: React.FC<DigitalKeyCardProps> = ({ booking, className = '' }) => {
  const [showQR, setShowQR] = useState(true);
  const [copied, setCopied] = useState(false);

  // Generate QR code data (in real app, this would come from backend)
  const qrData = `HOTEL_KEY:${booking.confirmation_code}:${booking.room_number}:${booking.id}`;

  // Mock QR code SVG (in production, use a proper QR library)
  const generateQRCodeSVG = (data: string) => {
    // This is a simplified mock QR code for demonstration
    return (
      <svg viewBox="0 0 100 100" className="w-32 h-32">
        <rect width="100" height="100" fill="white" />
        {/* Mock QR pattern */}
        <rect x="10" y="10" width="15" height="15" fill="black" />
        <rect x="75" y="10" width="15" height="15" fill="black" />
        <rect x="10" y="75" width="15" height="15" fill="black" />
        <rect x="30" y="30" width="40" height="40" fill="black" />
        <rect x="35" y="35" width="30" height="30" fill="white" />
        <rect x="45" y="45" width="10" height="10" fill="black" />
        {/* Additional pattern elements */}
        <rect x="30" y="60" width="5" height="5" fill="black" />
        <rect x="60" y="30" width="5" height="5" fill="black" />
        <rect x="70" y="70" width="10" height="10" fill="black" />
        <text x="50" y="95" textAnchor="middle" fontSize="4" fill="black">
          {booking.confirmation_code}
        </text>
      </svg>
    );
  };

  const copyConfirmationCode = () => {
    navigator.clipboard.writeText(booking.confirmation_code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  const cardVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { 
      opacity: 1, 
      y: 0,
      transition: { duration: 0.6, ease: "easeOut" }
    },
  };

  const qrVariants = {
    hidden: { scale: 0.8, opacity: 0 },
    visible: { 
      scale: 1, 
      opacity: 1,
      transition: { delay: 0.3, duration: 0.4, ease: "easeOut" }
    },
  };

  return (
    <motion.div
      variants={cardVariants}
      initial="hidden"
      animate="visible"
      className={`relative overflow-hidden rounded-2xl ${className}`}
    >
      {/* Card Background with Gradient */}
      <div className="relative bg-gradient-to-br from-primary-600 via-primary-700 to-primary-800 p-6 text-white min-h-[280px]">
        {/* Background Pattern */}
        <div className="absolute inset-0 opacity-10">
          <svg className="w-full h-full" viewBox="0 0 100 100">
            <defs>
              <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
                <path d="M 10 0 L 0 0 0 10" fill="none" stroke="white" strokeWidth="0.5"/>
              </pattern>
            </defs>
            <rect width="100" height="100" fill="url(#grid)" />
          </svg>
        </div>

        {/* Hotel Branding */}
        <div className="relative z-10 flex justify-between items-start mb-4">
          <div>
            <h3 className="text-lg font-semibold opacity-90">AI Hotel Concierge</h3>
            <p className="text-sm opacity-75">Digital Room Key</p>
          </div>
          <div className="flex gap-2">
            <Wifi className="w-5 h-5 opacity-75" />
            <NfcIcon className="w-5 h-5 opacity-75" />
          </div>
        </div>

        {/* Main Content */}
        <div className="relative z-10 flex items-center justify-between">
          <div className="flex-1">
            {/* Room Number */}
            <div className="mb-4">
              <h1 className="text-3xl font-bold">Room {booking.room_number}</h1>
              <p className="text-lg opacity-90">{booking.room_type}</p>
            </div>

            {/* Guest Info */}
            <div className="mb-4">
              <p className="text-sm opacity-75">Guest Name</p>
              <p className="font-medium text-lg">{booking.guest_name || 'Guest'}</p>
            </div>

            {/* Stay Dates */}
            <div className="flex gap-4 text-sm">
              <div>
                <p className="opacity-75">Check-in</p>
                <p className="font-medium">{formatDate(booking.check_in)}</p>
              </div>
              <div>
                <p className="opacity-75">Check-out</p>
                <p className="font-medium">{formatDate(booking.check_out)}</p>
              </div>
            </div>
          </div>

          {/* QR Code */}
          <motion.div 
            variants={qrVariants}
            className="flex flex-col items-center"
          >
            <div className="bg-white p-3 rounded-xl mb-2 shadow-lg">
              {generateQRCodeSVG(qrData)}
            </div>
            <p className="text-xs opacity-75 text-center">Scan to unlock</p>
          </motion.div>
        </div>

        {/* Confirmation Code */}
        <div className="relative z-10 mt-4 pt-4 border-t border-white/20">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs opacity-75">Confirmation Code</p>
              <p className="font-mono font-bold text-lg tracking-wide">
                {booking.confirmation_code}
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={copyConfirmationCode}
                className="p-2 bg-white/20 rounded-lg hover:bg-white/30 transition-colors"
                title="Copy confirmation code"
              >
                <Copy className="w-4 h-4" />
              </button>
              <button
                className="p-2 bg-white/20 rounded-lg hover:bg-white/30 transition-colors"
                title="Add to wallet"
              >
                <Download className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Status Indicator */}
        <div className="absolute top-4 right-4">
          <div className="flex items-center gap-2 bg-white/20 px-3 py-1 rounded-full text-sm">
            <div className="w-2 h-2 bg-accent-green rounded-full animate-pulse"></div>
            <span>Active</span>
          </div>
        </div>

        {/* Copy Success Message */}
        {copied && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="absolute inset-x-6 top-6 bg-accent-green text-white px-4 py-2 rounded-lg text-sm text-center"
          >
            Confirmation code copied!
          </motion.div>
        )}
      </div>

      {/* Tap to Unlock Animation */}
      <motion.div
        className="absolute bottom-0 inset-x-0 bg-gradient-to-t from-black/20 to-transparent p-4"
        animate={{ 
          background: [
            'linear-gradient(to top, rgba(0,0,0,0.2), transparent)',
            'linear-gradient(to top, rgba(0,0,0,0.3), transparent)',
            'linear-gradient(to top, rgba(0,0,0,0.2), transparent)'
          ]
        }}
        transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
      >
        <div className="flex items-center justify-center gap-2 text-white/90">
          <motion.div
            animate={{ scale: [1, 1.1, 1] }}
            transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
          >
            <NfcIcon className="w-5 h-5" />
          </motion.div>
          <span className="text-sm font-medium">Tap phone to unlock door</span>
        </div>
      </motion.div>
    </motion.div>
  );
};

export default DigitalKeyCard;