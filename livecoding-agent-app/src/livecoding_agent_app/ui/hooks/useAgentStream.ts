/**
 * Hook for consuming WebSocket events from the agent generation endpoint.
 * 
 * Note: This hook is a lightweight alternative to GenerationContext.
 * For most use cases, prefer using the GenerationContext provider which
 * has full reconnection support and state persistence.
 */

import { useState, useCallback, useRef, useEffect } from 'react';
import type { StreamingEvent, NodeStatus, AgentConfig } from '@/components/workflow/types';
import { mapEventToNodeId } from '@/components/workflow/graph-utils';

/**
 * Get WebSocket URL from the current page location.
 * Converts http:// to ws:// and https:// to wss://
 */
function getWebSocketUrl(path: string): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}${path}`;
}

/**
 * WebSocket message types from server
 */
interface WebSocketMessage {
  type: 'event' | 'heartbeat' | 'error' | 'cancelled' | 'complete' | 'resumed';
  data?: StreamingEvent;
  message?: string;
  execution_id?: string;
  timestamp?: string;
  count?: number;
}

/**
 * Connection state for the WebSocket
 */
type ConnectionState = 'disconnected' | 'connecting' | 'connected' | 'reconnecting';

interface UseAgentStreamResult {
  events: StreamingEvent[];
  nodeStatuses: Record<string, NodeStatus>;
  isGenerating: boolean;
  error: string | null;
  connectionState: ConnectionState;
  startGeneration: (config: AgentConfig) => Promise<void>;
  stopGeneration: () => void;
  clearEvents: () => void;
}

export function useAgentStream(): UseAgentStreamResult {
  const [events, setEvents] = useState<StreamingEvent[]>([]);
  const [nodeStatuses, setNodeStatuses] = useState<Record<string, NodeStatus>>({});
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [connectionState, setConnectionState] = useState<ConnectionState>('disconnected');
  const websocketRef = useRef<WebSocket | null>(null);
  const isUnmountedRef = useRef(false);
  
  // Cleanup on unmount
  useEffect(() => {
    return () => {
      isUnmountedRef.current = true;
      if (websocketRef.current) {
        websocketRef.current.close();
        websocketRef.current = null;
      }
    };
  }, []);
  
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
    setConnectionState('connecting');
    
    return new Promise<void>((resolve, reject) => {
      try {
        // Create WebSocket connection
        const wsUrl = getWebSocketUrl('/api/ws/agent/generate');
        const ws = new WebSocket(wsUrl);
        websocketRef.current = ws;

        ws.onopen = () => {
          if (isUnmountedRef.current) {
            ws.close();
            return;
          }
          setConnectionState('connected');
          // Send start message with config
          ws.send(JSON.stringify({ type: 'start', config }));
        };

        ws.onmessage = (event) => {
          if (isUnmountedRef.current) return;
          
          try {
            const message: WebSocketMessage = JSON.parse(event.data);
            
            switch (message.type) {
              case 'event':
                if (message.data) {
                  processEvent(message.data);
                }
                break;
              
              case 'resumed':
                // Successfully resumed - continue as normal
                break;
              
              case 'heartbeat':
                // Heartbeat received - connection is alive
                break;
              
              case 'error':
                setError(message.message || 'Unknown error');
                setIsGenerating(false);
                setConnectionState('disconnected');
                break;
              
              case 'cancelled':
                setError('Execution cancelled by user');
                setIsGenerating(false);
                setConnectionState('disconnected');
                break;
              
              case 'complete':
                setIsGenerating(false);
                setConnectionState('disconnected');
                break;
            }
          } catch (e) {
            console.warn('Failed to parse WebSocket message:', event.data, e);
          }
        };

        ws.onerror = (wsError) => {
          console.error('WebSocket error:', wsError);
          // Don't update state here - let onclose handle it
        };

        ws.onclose = (closeEvent) => {
          websocketRef.current = null;
          setConnectionState('disconnected');
          if (!closeEvent.wasClean && isGenerating) {
            setError('Connection closed unexpectedly');
          }
          setIsGenerating(false);
          resolve();
        };

      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
        setIsGenerating(false);
        setConnectionState('disconnected');
        reject(err);
      }
    });
  }, [processEvent, isGenerating]);
  
  const stopGeneration = useCallback(() => {
    if (websocketRef.current && websocketRef.current.readyState === WebSocket.OPEN) {
      websocketRef.current.send(JSON.stringify({ type: 'cancel' }));
    }
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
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
    connectionState,
    startGeneration,
    stopGeneration,
    clearEvents,
  };
}

export default useAgentStream;
