import React, { ReactNode } from 'react';

interface AdminLayoutProps {
  children: ReactNode;
}

const AdminLayout: React.FC<AdminLayoutProps> = ({ children }) => {
  return (
    <div className="min-h-screen bg-neutral-100 dark:bg-dark-bg">
      <div className="flex">
        {/* Sidebar - Coming soon */}
        <aside className="w-64 bg-white dark:bg-dark-surface border-r border-neutral-200 dark:border-dark-text-secondary/20 min-h-screen">
          <div className="p-4">
            <h2 className="font-bold text-lg">Admin Panel</h2>
            <p className="text-sm text-neutral-500">Coming soon - Navigation sidebar</p>
          </div>
        </aside>
        
        {/* Main Content */}
        <main className="flex-1 min-h-screen">
          {children}
        </main>
      </div>
    </div>
  );
};

export default AdminLayout;