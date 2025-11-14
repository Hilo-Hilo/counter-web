'use client';

import { useEffect, useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { getToken, removeToken, isAuthenticated } from '@/lib/auth';
import { getCounter, incrementCounter, clearCounter, connectWebSocket } from '@/lib/api';

export default function HomePage() {
  const [counter, setCounter] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [wsConnected, setWsConnected] = useState(false);
  const router = useRouter();
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  // Connect to WebSocket
  const connectWS = () => {
    const token = getToken();
    if (!token) return;

    try {
      const ws = connectWebSocket(
        token,
        (data) => {
          if (data.type === 'init' || data.type === 'update') {
            setCounter(data.value);
            setWsConnected(true);
          }
        },
        () => {
          setWsConnected(false);
          // Attempt to reconnect after 3 seconds
          reconnectTimeoutRef.current = setTimeout(() => {
            if (isAuthenticated()) {
              connectWS();
            }
          }, 3000);
        }
      );

      wsRef.current = ws;
    } catch (err) {
      console.error('WebSocket connection error:', err);
      setError('Failed to establish real-time connection');
    }
  };

  // Initial setup
  useEffect(() => {
    if (!isAuthenticated()) {
      router.push('/login');
      return;
    }

    // Fetch initial counter value
    const fetchInitialData = async () => {
      const response = await getCounter();
      if (response.error) {
        setError(response.error);
        if (response.error.includes('401') || response.error.includes('credentials')) {
          removeToken();
          router.push('/login');
        }
      } else if (response.data) {
        setCounter(response.data.value);
      }
      setLoading(false);
    };

    fetchInitialData();
    connectWS();

    // Cleanup
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [router]);

  const handleIncrement = async () => {
    const response = await incrementCounter();
    if (response.error) {
      setError(response.error);
      if (response.error.includes('401') || response.error.includes('credentials')) {
        removeToken();
        router.push('/login');
      }
    }
    // WebSocket will update the counter value automatically
  };

  const handleClear = async () => {
    const response = await clearCounter();
    if (response.error) {
      setError(response.error);
      if (response.error.includes('401') || response.error.includes('credentials')) {
        removeToken();
        router.push('/login');
      }
    }
    // WebSocket will update the counter value automatically
  };

  const handleLogout = () => {
    if (wsRef.current) {
      wsRef.current.close();
    }
    removeToken();
    router.push('/login');
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl text-gray-600">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="max-w-2xl w-full">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-5xl font-bold mb-4">Real-Time Counter</h1>
          <div className="flex items-center justify-center gap-2 text-sm">
            <div
              className={`w-2 h-2 rounded-full ${
                wsConnected ? 'bg-green-500' : 'bg-red-500'
              }`}
            />
            <span className="text-gray-600">
              {wsConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
        </div>

        {/* Counter Display */}
        <div className="bg-white rounded-lg shadow-2xl p-12 mb-6">
          <div className="text-center">
            <div className="text-gray-600 text-sm uppercase tracking-wide mb-2">
              Current Count
            </div>
            <div className="text-8xl font-bold text-blue-600 mb-8 tabular-nums">
              {counter !== null ? counter : '—'}
            </div>

            {/* Action Buttons */}
            <div className="flex gap-4 justify-center">
              <button
                onClick={handleIncrement}
                className="bg-blue-600 text-white px-8 py-4 rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 font-semibold text-lg transition-colors shadow-md hover:shadow-lg"
              >
                Increment
              </button>
              <button
                onClick={handleClear}
                className="bg-red-600 text-white px-8 py-4 rounded-lg hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2 font-semibold text-lg transition-colors shadow-md hover:shadow-lg"
              >
                Clear
              </button>
            </div>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md text-sm mb-4">
            {error}
          </div>
        )}

        {/* Info & Logout */}
        <div className="text-center space-y-4">
          <p className="text-gray-600 text-sm">
            Changes are synchronized in real-time across all connected devices
          </p>
          <button
            onClick={handleLogout}
            className="text-blue-600 hover:text-blue-700 font-medium text-sm"
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  );
}

