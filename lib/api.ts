/**
 * API client for backend communication
 */

import { getToken } from './auth';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface ApiResponse<T> {
  data?: T;
  error?: string;
}

interface UserResponse {
  id: string;
  email: string;
}

interface TokenResponse {
  token: string;
  user: UserResponse;
}

interface CounterResponse {
  value: number;
}

async function fetchApi<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<ApiResponse<T>> {
  try {
    const token = getToken();
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    };

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return {
        error: errorData.detail || `HTTP error ${response.status}`,
      };
    }

    const data = await response.json();
    return { data };
  } catch (error) {
    return {
      error: error instanceof Error ? error.message : 'Network error',
    };
  }
}

// Auth API calls
export async function register(
  email: string,
  password: string
): Promise<ApiResponse<TokenResponse>> {
  return fetchApi<TokenResponse>('/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
}

export async function login(
  email: string,
  password: string
): Promise<ApiResponse<TokenResponse>> {
  return fetchApi<TokenResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
}

export async function getMe(): Promise<ApiResponse<UserResponse>> {
  return fetchApi<UserResponse>('/auth/me');
}

// Counter API calls
export async function getCounter(): Promise<ApiResponse<CounterResponse>> {
  return fetchApi<CounterResponse>('/counter');
}

export async function incrementCounter(): Promise<ApiResponse<CounterResponse>> {
  return fetchApi<CounterResponse>('/counter/increment', {
    method: 'POST',
  });
}

export async function clearCounter(): Promise<ApiResponse<CounterResponse>> {
  return fetchApi<CounterResponse>('/counter/clear', {
    method: 'POST',
  });
}

// WebSocket connection
export function connectWebSocket(
  token: string,
  onMessage: (data: { type: string; value: number }) => void,
  onClose?: () => void
): WebSocket {
  const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000';
  const ws = new WebSocket(`${WS_URL}/ws/counter?token=${token}`);

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error);
    }
  };

  ws.onclose = () => {
    if (onClose) onClose();
  };

  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
  };

  return ws;
}

