import React from 'react';
import { motion } from 'framer-motion';
import { 
  Calendar, 
  Receipt, 
  LogOut, 
  Headphones, 
  UtensilsCrossed,
  Sparkles,
  Car,
  MessageCircle
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface QuickAction {
  id: string;
  title: string;
  description: string;
  icon: React.ElementType;
  color: string;
  bgColor: string;
  action: () => void;
}

interface QuickActionsGridProps {
  className?: string;
}

const QuickActionsGrid: React.FC<QuickActionsGridProps> = ({ className = '' }) => {
  const navigate = useNavigate();

  const quickActions: QuickAction[] = [
    {
      id: 'extend-stay',
      title: 'Extend Stay',
      description: 'Add more nights',
      icon: Calendar,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50 dark:bg-blue-900/20',
      action: () => navigate('/booking?message=I would like to extend my stay'),
    },
    {
      id: 'request-service',
      title: 'Request Service',
      description: 'Housekeeping, maintenance',
      icon: Headphones,
      color: 'text-green-600',
      bgColor: 'bg-green-50 dark:bg-green-900/20',
      action: () => navigate('/services'),
    },
    {
      id: 'view-bill',
      title: 'View Bill',
      description: 'Current charges',
      icon: Receipt,
      color: 'text-orange-600',
      bgColor: 'bg-orange-50 dark:bg-orange-900/20',
      action: () => {
        // Mock bill viewing - would open modal or navigate to billing page
        console.log('Opening bill view...');
      },
    },
    {
      id: 'checkout',
      title: 'Check Out',
      description: 'Express checkout',
      icon: LogOut,
      color: 'text-red-600',
      bgColor: 'bg-red-50 dark:bg-red-900/20',
      action: () => navigate('/?message=I would like to check out'),
    },
  ];

  // Additional service shortcuts
  const serviceShortcuts: QuickAction[] = [
    {
      id: 'room-service',
      title: 'Room Service',
      description: 'Order food & drinks',
      icon: UtensilsCrossed,
      color: 'text-purple-600',
      bgColor: 'bg-purple-50 dark:bg-purple-900/20',
      action: () => navigate('/?message=I would like to order room service'),
    },
    {
      id: 'spa-wellness',
      title: 'Spa & Wellness',
      description: 'Book treatments',
      icon: Sparkles,
      color: 'text-pink-600',
      bgColor: 'bg-pink-50 dark:bg-pink-900/20',
      action: () => navigate('/?message=I would like to book a spa treatment'),
    },
    {
      id: 'transportation',
      title: 'Transportation',
      description: 'Airport, taxi, rental',
      icon: Car,
      color: 'text-indigo-600',
      bgColor: 'bg-indigo-50 dark:bg-indigo-900/20',
      action: () => navigate('/?message=I need transportation assistance'),
    },
    {
      id: 'concierge',
      title: 'Concierge',
      description: 'Local recommendations',
      icon: MessageCircle,
      color: 'text-teal-600',
      bgColor: 'bg-teal-50 dark:bg-teal-900/20',
      action: () => navigate('/'),
    },
  ];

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

  const ActionCard: React.FC<{ action: QuickAction; size?: 'small' | 'large' }> = ({ 
    action, 
    size = 'large' 
  }) => {
    const Icon = action.icon;
    
    return (
      <motion.button
        variants={itemVariants}
        whileHover={{ scale: 1.02, y: -2 }}
        whileTap={{ scale: 0.98 }}
        onClick={action.action}
        className={`${action.bgColor} ${action.color} rounded-xl p-4 text-left transition-all duration-200 hover:shadow-lg border border-transparent hover:border-current/20 w-full ${
          size === 'small' ? 'min-h-[100px]' : 'min-h-[120px]'
        }`}
      >
        <div className="flex items-start justify-between h-full">
          <div className="flex-1">
            <Icon className={`${size === 'small' ? 'w-6 h-6' : 'w-8 h-8'} mb-2`} />
            <h3 className={`font-semibold ${size === 'small' ? 'text-sm' : 'text-base'} mb-1`}>
              {action.title}
            </h3>
            <p className={`text-current/70 ${size === 'small' ? 'text-xs' : 'text-sm'}`}>
              {action.description}
            </p>
          </div>
        </div>
      </motion.button>
    );
  };

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Primary Quick Actions */}
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-4">
          Quick Actions
        </h2>
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="grid grid-cols-2 gap-3"
        >
          {quickActions.map((action) => (
            <ActionCard key={action.id} action={action} />
          ))}
        </motion.div>
      </div>

      {/* Service Shortcuts */}
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 dark:text-dark-text-primary mb-4">
          Hotel Services
        </h2>
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="grid grid-cols-2 gap-3"
        >
          {serviceShortcuts.map((action) => (
            <ActionCard key={action.id} action={action} size="small" />
          ))}
        </motion.div>
      </div>
    </div>
  );
};

export default QuickActionsGrid;