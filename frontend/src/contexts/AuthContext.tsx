import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, AdminUser, AuthResponse, UserRole } from '../types';
import { authService } from '@/api/services';
import { authApi, devBypass } from '@/api/client';
import { config } from '@/config';

interface AuthState {
  user: User | AdminUser | null;
  role: UserRole | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

interface AuthContextType extends AuthState {
  // Guest methods
  loginGuest: (email: string) => Promise<void>;
  registerGuest: (data: { full_name: string; email: string; phone: string }) => Promise<void>;
  
  // Admin methods  
  loginAdmin: (email: string, username?: string) => Promise<void>;
  
  // Common methods
  logout: () => void;
  refreshUser: () => Promise<void>;
  
  // Dev bypass methods
  devLoginAsGuest: () => void;
  devLoginAsAdmin: () => void;
  isDevMode: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [state, setState] = useState<AuthState>({
    user: null,
    role: null,
    isAuthenticated: false,
    isLoading: true,
    error: null,
  });

  const isDevMode = config.enableDevBypass;

  // Initialize auth state on mount
  useEffect(() => {
    initializeAuth();
  }, []);

  const initializeAuth = async () => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }));
      
      const token = authApi.getToken();
      const userData = localStorage.getItem('user_data');
      const userRole = localStorage.getItem('user_role') as UserRole;
      
      if (token && userData && userRole) {
        const user = JSON.parse(userData);
        
        // Validate token with backend (skip in dev mode)
        if (!isDevMode) {
          try {
            const currentUser = userRole === 'admin' 
              ? await authService.getCurrentAdmin()
              : await authService.getCurrentUser();
            
            setState({
              user: currentUser,
              role: userRole,
              isAuthenticated: true,
              isLoading: false,
              error: null,
            });
            return;
          } catch (error) {
            // Token is invalid, clear storage
            authApi.removeToken();
            localStorage.removeItem('user_role');
          }
        } else {
          // Dev mode - trust local storage
          setState({
            user,
            role: userRole,
            isAuthenticated: true,
            isLoading: false,
            error: null,
          });
          return;
        }
      }
      
      // No valid auth found
      setState({
        user: null,
        role: null,
        isAuthenticated: false,
        isLoading: false,
        error: null,
      });
    } catch (error) {
      console.error('Auth initialization error:', error);
      setState({
        user: null,
        role: null,
        isAuthenticated: false,
        isLoading: false,
        error: 'Failed to initialize authentication',
      });
    }
  };

  const loginGuest = async (email: string) => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }));
      
      const response: AuthResponse = await authService.loginGuest({ email });
      
      // Store auth data
      authApi.setToken(response.access_token);
      localStorage.setItem('user_data', JSON.stringify(response.user_data));
      localStorage.setItem('user_role', 'guest');
      
      setState({
        user: response.user_data as User,
        role: 'guest',
        isAuthenticated: true,
        isLoading: false,
        error: null,
      });
    } catch (error: any) {
      console.error('Guest login error:', error);
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: error.response?.data?.detail || 'Login failed',
      }));
      throw error;
    }
  };

  const registerGuest = async (data: { full_name: string; email: string; phone: string }) => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }));
      
      const response: AuthResponse = await authService.register(data);
      
      // Store auth data
      authApi.setToken(response.access_token);
      localStorage.setItem('user_data', JSON.stringify(response.user_data));
      localStorage.setItem('user_role', 'guest');
      
      setState({
        user: response.user_data as User,
        role: 'guest',
        isAuthenticated: true,
        isLoading: false,
        error: null,
      });
    } catch (error: any) {
      console.error('Guest registration error:', error);
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: error.response?.data?.detail || 'Registration failed',
      }));
      throw error;
    }
  };

  const loginAdmin = async (email: string, username?: string) => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }));
      
      const response: AuthResponse = await authService.loginAdmin({ email, username });
      
      // Store auth data
      authApi.setToken(response.access_token);
      localStorage.setItem('user_data', JSON.stringify(response.user_data));
      localStorage.setItem('user_role', 'admin');
      
      setState({
        user: response.user_data as AdminUser,
        role: 'admin',
        isAuthenticated: true,
        isLoading: false,
        error: null,
      });
    } catch (error: any) {
      console.error('Admin login error:', error);
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: error.response?.data?.detail || 'Admin login failed',
      }));
      throw error;
    }
  };

  const logout = () => {
    authApi.removeToken();
    localStorage.removeItem('user_role');
    
    setState({
      user: null,
      role: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
    });
  };

  const refreshUser = async () => {
    if (!state.isAuthenticated || !state.role) return;
    
    try {
      const currentUser = state.role === 'admin' 
        ? await authService.getCurrentAdmin()
        : await authService.getCurrentUser();
      
      localStorage.setItem('user_data', JSON.stringify(currentUser));
      setState(prev => ({ ...prev, user: currentUser }));
    } catch (error) {
      console.error('Failed to refresh user:', error);
      logout();
    }
  };

  // Dev bypass methods
  const devLoginAsGuest = () => {
    if (!isDevMode) return;
    
    const { access_token, user_data } = devBypass.loginAsGuest();
    
    setState({
      user: user_data as User,
      role: 'guest',
      isAuthenticated: true,
      isLoading: false,
      error: null,
    });
  };

  const devLoginAsAdmin = () => {
    if (!isDevMode) return;
    
    const { access_token, user_data } = devBypass.loginAsAdmin();
    
    setState({
      user: user_data as AdminUser,
      role: 'admin',
      isAuthenticated: true,
      isLoading: false,
      error: null,
    });
  };

  const contextValue: AuthContextType = {
    ...state,
    loginGuest,
    registerGuest,
    loginAdmin,
    logout,
    refreshUser,
    devLoginAsGuest,
    devLoginAsAdmin,
    isDevMode,
  };

  return (
    <AuthContext.Provider value={contextValue}>
      {children}
    </AuthContext.Provider>
  );
};

// Auth guard component
interface AuthGuardProps {
  children: ReactNode;
  requireRole?: UserRole;
  fallback?: ReactNode;
}

export const AuthGuard: React.FC<AuthGuardProps> = ({ 
  children, 
  requireRole, 
  fallback = <div>Please log in to access this page.</div> 
}) => {
  const { isAuthenticated, isLoading, role } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse text-lg">Loading...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <>{fallback}</>;
  }

  if (requireRole && role !== requireRole) {
    return <div>You don't have permission to access this page.</div>;
  }

  return <>{children}</>;
};