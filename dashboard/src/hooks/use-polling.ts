'use client';

import { useEffect, useRef, useState, useCallback } from 'react';

interface UsePollingOptions<T> {
  interval?: number;
  immediate?: boolean;
  enabled?: boolean;
  onError?: (error: Error) => void;
}

interface UsePollingResult<T> {
  data: T | null;
  error: Error | null;
  isLoading: boolean;
  refetch: () => Promise<void>;
  startPolling: () => void;
  stopPolling: () => void;
  isPolling: boolean;
}

export function usePolling<T>(
  fetchFn: () => Promise<T>,
  options: UsePollingOptions<T> = {}
): UsePollingResult<T> {
  const {
    interval = 30000, // 30 seconds default
    immediate = true,
    enabled = true,
    onError,
  } = options;

  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isPolling, setIsPolling] = useState(false);

  const intervalRef = useRef<NodeJS.Timeout | undefined>(undefined);
  const mountedRef = useRef(true);

  const fetchData = useCallback(async () => {
    if (!mountedRef.current) return;
    
    setIsLoading(true);
    setError(null);

    try {
      const result = await fetchFn();
      if (mountedRef.current) {
        setData(result);
      }
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Unknown error');
      if (mountedRef.current) {
        setError(error);
        onError?.(error);
      }
    } finally {
      if (mountedRef.current) {
        setIsLoading(false);
      }
    }
  }, [fetchFn, onError]);

  const startPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }

    setIsPolling(true);
    
    // Fetch immediately if requested
    if (immediate) {
      fetchData();
    }

    // Set up polling interval
    intervalRef.current = setInterval(fetchData, interval);
  }, [fetchData, immediate, interval]);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = undefined;
    }
    setIsPolling(false);
  }, []);

  const refetch = useCallback(async () => {
    await fetchData();
  }, [fetchData]);

  // Start polling when enabled
  useEffect(() => {
    if (enabled) {
      startPolling();
    } else {
      stopPolling();
    }

    return () => {
      stopPolling();
    };
  }, [enabled, startPolling, stopPolling]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      mountedRef.current = false;
      stopPolling();
    };
  }, [stopPolling]);

  return {
    data,
    error,
    isLoading,
    refetch,
    startPolling,
    stopPolling,
    isPolling,
  };
}

// Specialized hook for agent status polling
export function useAgentStatusPolling() {
  return usePolling(
    async () => {
      // This would normally call api.fetchAgentStatus()
      // For now, return mock data
      const { mockAgentStatus } = await import('../lib/mock-data');
      return mockAgentStatus;
    },
    { interval: 10000 } // Poll every 10 seconds for agent status
  );
}

// Specialized hook for activity feed polling
export function useActivityFeedPolling() {
  return usePolling(
    async () => {
      const { mockAgentActivity } = await import('../lib/mock-data');
      return mockAgentActivity.slice(0, 10); // Latest 10 activities
    },
    { interval: 15000 } // Poll every 15 seconds for activity
  );
}