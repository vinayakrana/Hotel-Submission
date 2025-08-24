import React, { useState, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Send, Mic, Paperclip, Menu } from 'lucide-react';
import { ChatMessage } from '../../types';
import { chatService } from '@/api/services';
import { useAuth } from '@/contexts/AuthContext';
import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';
import QuickReplies from './QuickReplies';

interface ChatContainerProps {
  onMenuClick?: () => void;
}

const ChatContainer: React.FC<ChatContainerProps> = ({ onMenuClick }) => {
  const { user, isAuthenticated, devLoginAsGuest, isDevMode } = useAuth();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  // Load cached messages on mount
  useEffect(() => {
    loadCachedMessages();
    if (!isAuthenticated && isDevMode) {
      // Show dev login option for unauthenticated users in dev mode
      setMessages([{
        id: 'dev_welcome',
        message: '',
        response: 'Welcome! This is development mode. You can continue as a guest or log in.',
        sender: 'ai',
        timestamp: new Date().toISOString(),
      }]);
    } else if (isAuthenticated) {
      // Show welcome message for authenticated users
      setMessages([{
        id: 'welcome',
        message: '',
        response: `Welcome back, ${user?.full_name || 'Guest'}! How can I assist you today?`,
        sender: 'ai',
        timestamp: new Date().toISOString(),
      }]);
    }
  }, [isAuthenticated, user, isDevMode]);

  const loadCachedMessages = () => {
    const cached = localStorage.getItem('chat_messages');
    if (cached) {
      try {
        const parsedMessages = JSON.parse(cached);
        // Only load recent messages (last 24 hours)
        const dayAgo = new Date(Date.now() - 24 * 60 * 60 * 1000);
        const recentMessages = parsedMessages.filter((msg: ChatMessage) => 
          new Date(msg.timestamp) > dayAgo
        );
        setMessages(recentMessages);
      } catch (error) {
        console.error('Error loading cached messages:', error);
      }
    }
  };

  const cacheMessages = (newMessages: ChatMessage[]) => {
    try {
      // Keep only last 50 messages
      const messagesToCache = newMessages.slice(-50);
      localStorage.setItem('chat_messages', JSON.stringify(messagesToCache));
    } catch (error) {
      console.error('Error caching messages:', error);
    }
  };

  const sendMessage = async (messageText?: string) => {
    const text = messageText || inputValue.trim();
    if (!text) return;

    // Clear input
    setInputValue('');
    
    // Add user message
    const userMessage: ChatMessage = {
      id: `user_${Date.now()}`,
      message: text,
      sender: 'user',
      timestamp: new Date().toISOString(),
    };

    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    setIsTyping(true);
    setIsLoading(true);

    try {
      // Send message to API
      const response = await chatService.sendMessage(text, {
        user_id: user?.id,
        timestamp: new Date().toISOString(),
      });

      // Add AI response
      const aiMessage: ChatMessage = {
        id: `ai_${Date.now()}`,
        message: text,
        response: response.response,
        sender: 'ai',
        timestamp: response.timestamp,
        provider: response.provider,
        model: response.model,
      };

      const finalMessages = [...updatedMessages, aiMessage];
      setMessages(finalMessages);
      cacheMessages(finalMessages);
    } catch (error: any) {
      console.error('Error sending message:', error);
      
      // Add error message
      const errorMessage: ChatMessage = {
        id: `error_${Date.now()}`,
        message: text,
        response: isDevMode 
          ? 'Sorry, I\'m having trouble connecting to the server. This might be because the backend is not running.' 
          : 'Sorry, I\'m having trouble responding right now. Please try again.',
        sender: 'ai',
        timestamp: new Date().toISOString(),
      };

      const finalMessages = [...updatedMessages, errorMessage];
      setMessages(finalMessages);
      cacheMessages(finalMessages);
    } finally {
      setIsTyping(false);
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleQuickReply = (reply: string) => {
    sendMessage(reply);
  };

  // Quick reply suggestions based on context
  const getQuickReplies = (): string[] => {
    if (!isAuthenticated && isDevMode) {
      return ['Continue as Guest', 'Book a Room', 'View Services', 'Help'];
    }
    
    if (messages.length <= 1) {
      return ['Book a Room', 'My Current Stay', 'Room Service', 'Help'];
    }
    
    const lastMessage = messages[messages.length - 1];
    if (lastMessage?.response?.toLowerCase().includes('book')) {
      return ['Yes, book now', 'Check availability', 'See room options', 'Not now'];
    }
    
    return ['Thank you', 'Tell me more', 'Yes', 'No'];
  };

  return (
    <div className="flex flex-col h-screen bg-neutral-50 dark:bg-dark-bg">
      {/* Chat Header */}
      <header className="bg-white dark:bg-dark-surface border-b border-neutral-200 dark:border-dark-text-secondary/20 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-primary-500 rounded-full flex items-center justify-center">
            <span className="text-white font-bold text-sm">AI</span>
          </div>
          <div>
            <h1 className="font-semibold text-neutral-900 dark:text-dark-text-primary">
              Hotel Concierge
            </h1>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 bg-accent-green rounded-full"></div>
              <span className="text-xs text-neutral-500 dark:text-dark-text-secondary">
                {isLoading ? 'Thinking...' : 'Online'}
              </span>
            </div>
          </div>
        </div>
        
        <button
          onClick={onMenuClick}
          className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-dark-surface transition-colors"
          aria-label="Menu"
        >
          <Menu className="w-5 h-5 text-neutral-700 dark:text-dark-text-primary" />
        </button>
      </header>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        
        {isTyping && <TypingIndicator />}
        
        {/* Dev mode authentication prompt */}
        {!isAuthenticated && isDevMode && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4 mx-2"
          >
            <p className="text-sm text-blue-800 dark:text-blue-200 mb-3">
              <strong>Development Mode:</strong> You can continue as a guest or log in with dev credentials.
            </p>
            <button
              onClick={devLoginAsGuest}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors text-sm"
            >
              Continue as Guest
            </button>
          </motion.div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Replies */}
      <QuickReplies
        replies={getQuickReplies()}
        onReplyClick={handleQuickReply}
        className="px-4 pb-2"
      />

      {/* Input Area */}
      <div className="bg-white dark:bg-dark-surface border-t border-neutral-200 dark:border-dark-text-secondary/20 px-4 py-3">
        <div className="flex items-end gap-2">
          <button
            className="p-2 text-neutral-500 hover:text-primary-500 transition-colors"
            aria-label="Attach file"
          >
            <Paperclip className="w-5 h-5" />
          </button>
          
          <div className="flex-1 relative">
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              className="w-full px-4 py-3 bg-neutral-50 dark:bg-dark-bg rounded-lg border border-neutral-200 dark:border-dark-text-secondary/20 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none text-neutral-900 dark:text-dark-text-primary placeholder-neutral-500 dark:placeholder-dark-text-secondary"
              disabled={isLoading}
            />
          </div>
          
          <button
            className="p-2 text-neutral-500 hover:text-primary-500 transition-colors"
            aria-label="Voice message"
          >
            <Mic className="w-5 h-5" />
          </button>
          
          <button
            onClick={() => sendMessage()}
            disabled={!inputValue.trim() || isLoading}
            className="p-3 bg-primary-500 text-white rounded-lg hover:bg-primary-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            aria-label="Send message"
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatContainer;