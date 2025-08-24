import React, { ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import BottomNavigation from './BottomNavigation';

interface GuestLayoutProps {
  children: ReactNode;
}

const GuestLayout: React.FC<GuestLayoutProps> = ({ children }) => {
  const location = useLocation();
  
  // Hide bottom navigation on chat page (since it's the primary interface)
  const showBottomNav = location.pathname !== '/' && location.pathname !== '/chat';

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg">
      {/* Main Content */}
      <main className={`${showBottomNav ? 'pb-16' : ''}`}>
        {children}
      </main>
      
      {/* Bottom Navigation */}
      {showBottomNav && <BottomNavigation />}
    </div>
  );
};

export default GuestLayout;