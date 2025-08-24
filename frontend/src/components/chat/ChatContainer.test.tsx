import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from '@/contexts/AuthContext';
import ChatContainer from './ChatContainer';

// Mock the API services
jest.mock('@/api/services', () => ({
  chatService: {
    sendMessage: jest.fn().mockResolvedValue({
      response: 'Test response from AI',
      provider: 'test',
      model: 'test-model',
      timestamp: new Date().toISOString(),
    }),
  },
}));

const Wrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AuthProvider>
          {children}
        </AuthProvider>
      </BrowserRouter>
    </QueryClientProvider>
  );
};

describe('ChatContainer', () => {
  it('renders chat interface', () => {
    render(
      <Wrapper>
        <ChatContainer />
      </Wrapper>
    );

    // Check for key elements
    expect(screen.getByText('Hotel Concierge')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Type your message...')).toBeInTheDocument();
    expect(screen.getByLabelText('Send message')).toBeInTheDocument();
  });

  it('shows welcome message on mount', async () => {
    render(
      <Wrapper>
        <ChatContainer />
      </Wrapper>
    );

    // Should show dev mode message initially
    expect(await screen.findByText(/Welcome!/)).toBeInTheDocument();
  });

  it('allows typing in input field', () => {
    render(
      <Wrapper>
        <ChatContainer />
      </Wrapper>
    );

    const input = screen.getByPlaceholderText('Type your message...');
    fireEvent.change(input, { target: { value: 'Hello' } });
    
    expect(input).toHaveValue('Hello');
  });
});