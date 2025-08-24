import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from '@/contexts/AuthContext';

// Guest Pages
import ChatPage from '@/pages/ChatPage';
import BookingPage from '@/pages/BookingPage';
import MyStayPage from '@/pages/MyStayPage';
import ServicesPage from '@/pages/ServicesPage';
import ProfilePage from '@/pages/ProfilePage';

// Admin Pages
import AdminLogin from '@/pages/admin/AdminLogin';
import AdminDashboard from '@/pages/admin/AdminDashboard';
import LiveOperations from '@/pages/admin/LiveOperations';
import GuestManagement from '@/pages/admin/GuestManagement';
import AIControlCenter from '@/pages/admin/AIControlCenter';
import Analytics from '@/pages/admin/Analytics';

// Common Components
import BottomNavigation from '@/components/layouts/BottomNavigation';
import AdminLayout from '@/components/layouts/AdminLayout';
import GuestLayout from '@/components/layouts/GuestLayout';
import ErrorBoundary from '@/components/common/ErrorBoundary';
import DemoModeIndicator, { DevInfoPanel } from '@/components/common/DemoModeIndicator';
import NotFoundPage from '@/pages/NotFoundPage';

// Create a client for React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <Router>
            <div className="min-h-screen bg-neutral-50 dark:bg-dark-bg">
              {/* Demo Mode Indicator for presentations */}
              <DemoModeIndicator />
              
              <Routes>
                {/* Guest Routes */}
                <Route path="/" element={
                  <GuestLayout>
                    <ChatPage />
                  </GuestLayout>
                } />
                <Route path="/chat" element={
                  <GuestLayout>
                    <ChatPage />
                  </GuestLayout>
                } />
                <Route path="/booking" element={
                  <GuestLayout showBottomNav={false}>
                    <BookingPage />
                  </GuestLayout>
                } />
                <Route path="/stay" element={
                  <GuestLayout>
                    <MyStayPage />
                  </GuestLayout>
                } />
                <Route path="/services" element={
                  <GuestLayout>
                    <ServicesPage />
                  </GuestLayout>
                } />
                <Route path="/profile" element={
                  <GuestLayout>
                    <ProfilePage />
                  </GuestLayout>
                } />

                {/* Admin Routes */}
                <Route path="/admin/login" element={<AdminLogin />} />
                <Route path="/admin" element={
                  <AdminLayout>
                    <AdminDashboard />
                  </AdminLayout>
                } />
                <Route path="/admin/dashboard" element={
                  <AdminLayout>
                    <AdminDashboard />
                  </AdminLayout>
                } />
                <Route path="/admin/operations" element={
                  <AdminLayout>
                    <LiveOperations />
                  </AdminLayout>
                } />
                <Route path="/admin/guests" element={
                  <AdminLayout>
                    <GuestManagement />
                  </AdminLayout>
                } />
                <Route path="/admin/ai-control" element={
                  <AdminLayout>
                    <AIControlCenter />
                  </AdminLayout>
                } />
                <Route path="/admin/analytics" element={
                  <AdminLayout>
                    <Analytics />
                  </AdminLayout>
                } />

                {/* 404 Route */}
                <Route path="*" element={<NotFoundPage />} />
              </Routes>
              
              {/* Development info panel (only visible in dev mode) */}
              <DevInfoPanel />
            </div>
          </Router>
        </AuthProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  );
}

export default App;
