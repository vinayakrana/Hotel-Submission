import React from 'react';
import { motion } from 'framer-motion';

const TypingIndicator: React.FC = () => {
  const dotVariants = {
    initial: { opacity: 0.5, y: 0 },
    animate: { opacity: 1, y: -10 },
  };

  const containerVariants = {
    initial: { opacity: 0, y: 10 },
    animate: { opacity: 1, y: 0 },
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="initial"
      animate="animate"
      className="flex justify-start"
    >
      <div className="max-w-[75%]">
        {/* AI Avatar */}
        <div className="flex items-center gap-2 mb-1">
          <div className="w-6 h-6 bg-primary-500 rounded-full flex items-center justify-center">
            <span className="text-white font-bold text-xs">AI</span>
          </div>
          <span className="text-xs text-neutral-500 dark:text-dark-text-secondary">
            Hotel Concierge
          </span>
        </div>
        
        {/* Typing Bubble */}
        <div className="chat-bubble-ai bg-white dark:bg-dark-surface rounded-bl-md shadow-sm border border-neutral-200 dark:border-dark-text-secondary/20 px-4 py-3">
          <div className="typing-indicator">
            <motion.div
              variants={dotVariants}
              animate="animate"
              transition={{
                duration: 0.6,
                repeat: Infinity,
                repeatType: "reverse",
                ease: "easeInOut"
              }}
              className="typing-dot"
            />
            <motion.div
              variants={dotVariants}
              animate="animate"
              transition={{
                duration: 0.6,
                repeat: Infinity,
                repeatType: "reverse",
                ease: "easeInOut",
                delay: 0.2
              }}
              className="typing-dot"
            />
            <motion.div
              variants={dotVariants}
              animate="animate"
              transition={{
                duration: 0.6,
                repeat: Infinity,
                repeatType: "reverse",
                ease: "easeInOut",
                delay: 0.4
              }}
              className="typing-dot"
            />
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default TypingIndicator;