/**
 * Hook for consuming SSE events from the agent generation endpoint.
 */

import { useState, useCallback, useRef } from 'react';
import type { StreamingEvent, NodeStatus, AgentConfig } from '@/components/workflow/types';
import { mapEventToNodeId } from '@/components/workflow/graph-utils';

interface UseAgentStreamResult {
  events: StreamingEvent[];
  nodeStatuses: Record<string, NodeStatus>;
  isGenerating: boolean;
  error: string | null;
  startGeneration: (config: AgentConfig) => Promise<void>;
  stopGeneration: () => void;
  clearEvents: () => void;
}

export function useAgentStream(): UseAgentStreamResult {
  const [events, setEvents] = useState<StreamingEvent[]>([]);
  const [nodeStatuses, setNodeStatuses] = useState<Record<string, NodeStatus>>({});
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  
  const updateNodeStatus = useCallback((nodeName: string | null, status: NodeStatus) => {
    const nodeId = mapEventToNodeId(nodeName);
    if (nodeId) {
      setNodeStatuses(prev => ({ ...prev, [nodeId]: status }));
    }
  }, []);
  
  const processEvent = useCallback((event: StreamingEvent) => {
    setEvents(prev => [...prev, event]);
    
    // Update node statuses based on event type
    switch (event.event_type) {
      case 'workflow_start':
        setNodeStatuses(prev => ({ ...prev, start: 'success' }));
        break;
        
      case 'node_start':
        updateNodeStatus(event.node_name, 'running');
        break;
        
      case 'node_end':
        updateNodeStatus(event.node_name, 'success');
        break;
        
      case 'node_error':
        updateNodeStatus(event.node_name, 'error');
        break;
        
      case 'validation_result':
        if (!event.metadata?.passed) {
          updateNodeStatus(event.node_name, 'retrying');
        }
        break;
        
      case 'fix_applied':
        updateNodeStatus(event.node_name, 'running');
        break;
        
      case 'workflow_end':
        setNodeStatuses(prev => ({ ...prev, end: event.metadata?.success ? 'success' : 'error' }));
        break;
        
      case 'workflow_error':
        setError(event.content || 'Unknown error');
        break;
    }
  }, [updateNodeStatus]);
  
  const startGeneration = useCallback(async (config: AgentConfig) => {
    // Reset state
    setEvents([]);
    setNodeStatuses({});
    setError(null);
    setIsGenerating(true);
    
    // Create abort controller
    abortControllerRef.current = new AbortController();
    
    try {
      // Use real agent streaming (mock=false is default)
      const response = await fetch('/api/agent/generate/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ config }),
        signal: abortControllerRef.current.signal,
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('No response body');
      }
      
      const decoder = new TextDecoder();
      let buffer = '';
      
      while (true) {
        const { done, value } = await reader.read();
        
        if (done) break;
        
        buffer += decoder.decode(value, { stream: true });
        
        // Parse SSE events from buffer
        const lines = buffer.split('\n');
        buffer = lines.pop() || ''; // Keep incomplete line in buffer
        
        for (const line of lines) {
          if (line.startsWith('data:')) {
            try {
              const data = JSON.parse(line.slice(5).trim());
              processEvent(data as StreamingEvent);
            } catch (e) {
              console.warn('Failed to parse SSE event:', line, e);
            }
          }
        }
      }
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') {
        // User cancelled
        console.log('Generation cancelled by user');
      } else {
        setError(err instanceof Error ? err.message : 'Unknown error');
        console.error('Stream error:', err);
      }
    } finally {
      setIsGenerating(false);
      abortControllerRef.current = null;
    }
  }, [processEvent]);
  
  const stopGeneration = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
  }, []);
  
  const clearEvents = useCallback(() => {
    setEvents([]);
    setNodeStatuses({});
    setError(null);
  }, []);
  
  return {
    events,
    nodeStatuses,
    isGenerating,
    error,
    startGeneration,
    stopGeneration,
    clearEvents,
  };
}

export default useAgentStream;
