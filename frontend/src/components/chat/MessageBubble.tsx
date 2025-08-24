import React from 'react';
import { motion } from 'framer-motion';
import { Copy, MoreHorizontal } from 'lucide-react';
import { ChatMessage } from '../../types';

interface MessageBubbleProps {
  message: ChatMessage;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const isUser = message.sender === 'user';
  const text = message.response || message.message;

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text).then(() => {
      // Could add toast notification here
      console.log('Copied to clipboard');
    });
  };

  const bubbleVariants = {
    initial: { opacity: 0, y: 10, scale: 0.95 },
    animate: { opacity: 1, y: 0, scale: 1 },
    exit: { opacity: 0, y: -10, scale: 0.95 }
  };

  return (
    <motion.div
      variants={bubbleVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      transition={{ duration: 0.2, ease: "easeOut" }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} group`}
    >
      <div className={`max-w-[75%] ${isUser ? 'order-2' : 'order-1'}`}>
        {/* AI Avatar (only for AI messages) */}
        {!isUser && (
          <div className="flex items-center gap-2 mb-1">
            <div className="w-6 h-6 bg-primary-500 rounded-full flex items-center justify-center">
              <span className="text-white font-bold text-xs">AI</span>
            </div>
            <span className="text-xs text-neutral-500 dark:text-dark-text-secondary">
              Hotel Concierge
            </span>
            {message.provider && (
              <span className="text-xs text-neutral-400 dark:text-dark-text-secondary/60">
                · {message.provider}
              </span>
            )}
          </div>
        )}
        
        {/* Message Bubble */}
        <div
          className={`relative px-4 py-3 rounded-2xl ${
            isUser
              ? 'chat-bubble-user bg-primary-100 dark:bg-primary-600/20 text-neutral-900 dark:text-dark-text-primary rounded-br-md'
              : 'chat-bubble-ai bg-white dark:bg-dark-surface text-neutral-900 dark:text-dark-text-primary rounded-bl-md shadow-sm border border-neutral-200 dark:border-dark-text-secondary/20'
          }`}
        >
          {/* Message Text */}
          <div className="whitespace-pre-wrap break-words">
            {text}
          </div>
          
          {/* Action Buttons (visible on hover) */}
          <div className={`absolute top-2 ${isUser ? 'left-2' : 'right-2'} opacity-0 group-hover:opacity-100 transition-opacity`}>
            <div className="flex gap-1">
              <button
                onClick={() => copyToClipboard(text)}
                className="p-1 rounded hover:bg-neutral-200 dark:hover:bg-dark-text-secondary/20 transition-colors"
                title="Copy message"
              >
                <Copy className="w-3 h-3 text-neutral-500 dark:text-dark-text-secondary" />
              </button>
              <button
                className="p-1 rounded hover:bg-neutral-200 dark:hover:bg-dark-text-secondary/20 transition-colors"
                title="More options"
              >
                <MoreHorizontal className="w-3 h-3 text-neutral-500 dark:text-dark-text-secondary" />
              </button>
            </div>
          </div>
        </div>
        
        {/* Timestamp */}
        <div className={`mt-1 text-xs text-neutral-400 dark:text-dark-text-secondary ${isUser ? 'text-right' : 'text-left'}`}>
          {formatTimestamp(message.timestamp)}
        </div>
      </div>
    </motion.div>
  );
};

export default MessageBubble;