import React from 'react';
import { motion } from 'framer-motion';

interface QuickRepliesProps {
  replies: string[];
  onReplyClick: (reply: string) => void;
  className?: string;
}

const QuickReplies: React.FC<QuickRepliesProps> = ({ 
  replies, 
  onReplyClick, 
  className = '' 
}) => {
  if (replies.length === 0) return null;

  const containerVariants = {
    initial: { opacity: 0, y: 10 },
    animate: { 
      opacity: 1, 
      y: 0,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const replyVariants = {
    initial: { opacity: 0, x: -10 },
    animate: { opacity: 1, x: 0 },
    hover: { scale: 1.02 },
    tap: { scale: 0.98 }
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="initial"
      animate="animate"
      className={`${className}`}
    >
      <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
        {replies.map((reply, index) => (
          <motion.button
            key={`${reply}-${index}`}
            variants={replyVariants}
            whileHover="hover"
            whileTap="tap"
            onClick={() => onReplyClick(reply)}
            className="flex-shrink-0 px-4 py-2 bg-white dark:bg-dark-surface text-neutral-700 dark:text-dark-text-primary border border-primary-200 dark:border-primary-400/30 rounded-full hover:bg-primary-50 dark:hover:bg-primary-900/20 hover:border-primary-300 dark:hover:border-primary-400/50 transition-colors text-sm font-medium whitespace-nowrap"
          >
            {reply}
          </motion.button>
        ))}
      </div>
    </motion.div>
  );
};

export default QuickReplies;