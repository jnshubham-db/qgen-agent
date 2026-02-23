/**
 * Global context for evaluation agent state management.
 * Manages WebSocket streaming events, node statuses, and per-node logs
 * for the evaluation workflow.
 */

import { createContext, useContext, useState, useCallback, useRef, ReactNode, useEffect } from 'react';
import type { StreamingEvent, NodeStatus } from '@/components/workflow/types';

function getWebSocketUrl(path: string): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}${path}`;
}

interface WebSocketMessage {
  type: 'event' | 'heartbeat' | 'error' | 'cancelled' | 'complete' | 'resumed';
  data?: StreamingEvent;
  message?: string;
  execution_id?: string;
  timestamp?: string;
  count?: number;
}

type ConnectionState = 'disconnected' | 'connecting' | 'connected' | 'reconnecting';

const RECONNECT_CONFIG = {
  maxAttempts: 5,
  baseDelayMs: 1000,
  maxDelayMs: 30000,
  backoffMultiplier: 2,
};

const SESSION_STORAGE_KEY = 'eval-agent-state';

export interface EvalConfig {
  candidate_name: string;
  rubric_set_name: string;
  dbc_file_path: string;
}

interface EvaluationState {
  isEvaluating: boolean;
  config: EvalConfig | null;
  events: StreamingEvent[];
  nodeStatuses: Record<string, NodeStatus>;
  nodeLogs: Record<string, StreamingEvent[]>;
  error: string | null;
  executionId: string | null;
  connectionState: ConnectionState;
  reconnectAttempts: number;
}

interface EvaluationContextValue extends EvaluationState {
  startEvaluation: (config: EvalConfig) => Promise<void>;
  stopEvaluation: () => void;
  clearEvaluation: () => void;
  getNodeLogs: (nodeId: string) => StreamingEvent[];
  reconnect: () => Promise<void>;
}

const DEFAULT_STATE: EvaluationState = {
  isEvaluating: false,
  config: null,
  events: [],
  nodeStatuses: {},
  nodeLogs: {},
  error: null,
  executionId: null,
  connectionState: 'disconnected',
  reconnectAttempts: 0,
};

/**
 * Maps evaluation event node names to graph node IDs.
 */
export function mapEvalEventToNodeId(nodeName: string | null): string | null {
  if (!nodeName) return null;

  const directMap: Record<string, string> = {
    'upload_dbc': 'upload_dbc',
    'map_notebooks': 'map_notebooks',
    'read_notebooks_and_rubric': 'read_notebooks',
    'fork': 'fork',
    'run_sql_evaluation': 'eval_sql',
    'run_python_evaluation': 'eval_python',
    'run_scala_evaluation': 'eval_scala',
    'run_spark_evaluation': 'eval_spark',
    'evaluate_sql': 'eval_sql',
    'evaluate_python': 'eval_python',
    'evaluate_scala': 'eval_scala',
    'evaluate_spark': 'eval_spark',
    'judge_sql': 'judge_sql',
    'judge_python': 'judge_python',
    'judge_scala': 'judge_scala',
    'judge_spark': 'judge_spark',
    'summarize': 'summarize',
    'calculate_score': 'calculate_score',
  };

  if (directMap[nodeName]) return directMap[nodeName];

  const lower = nodeName.toLowerCase();
  if (lower.includes('sql')) return 'eval_sql';
  if (lower.includes('python')) return 'eval_python';
  if (lower.includes('scala')) return 'eval_scala';
  if (lower.includes('spark')) return 'eval_spark';
  if (lower.includes('upload') || lower.includes('dbc')) return 'upload_dbc';
  if (lower.includes('map') && lower.includes('notebook')) return 'map_notebooks';
  if (lower.includes('read') && lower.includes('notebook')) return 'read_notebooks';
  if (lower.includes('summar')) return 'summarize';
  if (lower.includes('score')) return 'calculate_score';

  return null;
}

function getRelevantNodeIds(event: StreamingEvent): string[] {
  const nodeIds: string[] = [];
  const nodeName = event.node_name;

  if (nodeName) {
    const mappedId = mapEvalEventToNodeId(nodeName);
    if (mappedId) nodeIds.push(mappedId);
  }

  if (event.event_type === 'workflow_start') nodeIds.push('start');
  else if (event.event_type === 'workflow_end') nodeIds.push('end');
  else if (event.event_type === 'workflow_error') nodeIds.push('end');

  if (event.event_type === 'summary_generated') nodeIds.push('summarize');

  return [...new Set(nodeIds)];
}

function loadPersistedState(): EvaluationState {
  try {
    const stored = sessionStorage.getItem(SESSION_STORAGE_KEY);
    if (stored) {
      const parsed = JSON.parse(stored);
      return {
        ...parsed,
        isEvaluating: false,
        connectionState: 'disconnected' as ConnectionState,
        reconnectAttempts: 0,
      };
    }
  } catch {
    // ignore
  }
  return DEFAULT_STATE;
}

function persistState(state: EvaluationState): void {
  try {
    if (state.events.length > 0 || state.config) {
      sessionStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(state));
    } else {
      sessionStorage.removeItem(SESSION_STORAGE_KEY);
    }
  } catch {
    // ignore
  }
}

const EvaluationContext = createContext<EvaluationContextValue | undefined>(undefined);

export function useEvaluation() {
  const context = useContext(EvaluationContext);
  if (!context) {
    throw new Error('useEvaluation must be used within an EvaluationProvider');
  }
  return context;
}

interface EvaluationProviderProps {
  children: ReactNode;
}

export function EvaluationProvider({ children }: EvaluationProviderProps) {
  const [state, setState] = useState<EvaluationState>(() => loadPersistedState());

  const websocketRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const shouldReconnectRef = useRef<boolean>(false);
  const currentConfigRef = useRef<EvalConfig | null>(null);
  const currentExecutionIdRef = useRef<string | null>(null);
  const isUnmountedRef = useRef<boolean>(false);

  useEffect(() => { persistState(state); }, [state]);

  useEffect(() => {
    return () => {
      isUnmountedRef.current = true;
      if (reconnectTimeoutRef.current) clearTimeout(reconnectTimeoutRef.current);
      if (websocketRef.current) {
        shouldReconnectRef.current = false;
        websocketRef.current.close();
        websocketRef.current = null;
      }
    };
  }, []);

  const getReconnectDelay = useCallback((attempt: number): number => {
    const delay = Math.min(
      RECONNECT_CONFIG.baseDelayMs * Math.pow(RECONNECT_CONFIG.backoffMultiplier, attempt),
      RECONNECT_CONFIG.maxDelayMs
    );
    return delay + Math.random() * 1000;
  }, []);

  const processEvent = useCallback((event: StreamingEvent) => {
    setState(prev => {
      const newEvents = [...prev.events, event];
      const newNodeStatuses = { ...prev.nodeStatuses };
      const newNodeLogs = { ...prev.nodeLogs };
      let newError = prev.error;
      let newExecutionId = prev.executionId;

      const relevantNodeIds = getRelevantNodeIds(event);
      relevantNodeIds.forEach(nodeId => {
        newNodeLogs[nodeId] = [...(newNodeLogs[nodeId] || []), event];
      });

      switch (event.event_type) {
        case 'workflow_start':
          newNodeStatuses['start'] = 'success';
          newExecutionId = (event.metadata?.execution_id as string) || null;
          break;

        case 'node_start': {
          const nodeId = mapEvalEventToNodeId(event.node_name);
          if (nodeId) {
            newNodeStatuses[nodeId] = 'running';
            if (['eval_sql', 'eval_python', 'eval_scala', 'eval_spark'].includes(nodeId)) {
              newNodeStatuses['fork'] = 'success';
            }
          }
          break;
        }

        case 'node_end': {
          const nodeId = mapEvalEventToNodeId(event.node_name);
          if (nodeId && newNodeStatuses[nodeId] !== 'error') {
            newNodeStatuses[nodeId] = 'success';
          }
          if (nodeId && ['eval_sql', 'eval_python', 'eval_scala', 'eval_spark'].includes(nodeId)) {
            const sec = nodeId.replace('eval_', '');
            if (newNodeStatuses[`judge_${sec}`] !== 'error') {
              newNodeStatuses[`judge_${sec}`] = 'success';
            }
            if (newNodeStatuses[`retry_${sec}`] === 'running') {
              newNodeStatuses[`retry_${sec}`] = 'success';
            }
          }
          break;
        }

        case 'node_error': {
          const nodeId = mapEvalEventToNodeId(event.node_name);
          if (nodeId) {
            newNodeStatuses[nodeId] = 'error';
            if (['eval_sql', 'eval_python', 'eval_scala', 'eval_spark'].includes(nodeId)) {
              const sec = nodeId.replace('eval_', '');
              if (newNodeStatuses[`retry_${sec}`] === 'running') {
                newNodeStatuses[`retry_${sec}`] = 'error';
              }
            }
          }
          break;
        }

        case 'evaluation_start': {
          const section = String(event.metadata?.section || '').toLowerCase();
          if (section) newNodeStatuses[`eval_${section}`] = 'running';
          break;
        }

        case 'evaluation_result': {
          const section = String(event.metadata?.section || '').toLowerCase();
          if (section) newNodeStatuses[`eval_${section}`] = 'success';
          break;
        }

        case 'judge_start': {
          const section = String(event.metadata?.section || '').toLowerCase();
          if (section) {
            newNodeStatuses[`judge_${section}`] = 'running';
            newNodeLogs[`judge_${section}`] = [...(newNodeLogs[`judge_${section}`] || []), event];
          }
          break;
        }

        case 'judge_result': {
          const section = String(event.metadata?.section || '').toLowerCase();
          const valid = event.metadata?.valid === true;
          if (section) {
            newNodeStatuses[`judge_${section}`] = valid ? 'success' : 'retrying';
            newNodeLogs[`judge_${section}`] = [...(newNodeLogs[`judge_${section}`] || []), event];
            if (valid) {
              if (newNodeStatuses[`retry_${section}`] === 'running') {
                newNodeStatuses[`retry_${section}`] = 'success';
              }
            } else {
              newNodeStatuses[`retry_${section}`] = 'running';
              newNodeStatuses[`eval_${section}`] = 'running';
              newNodeLogs[`retry_${section}`] = [...(newNodeLogs[`retry_${section}`] || []), event];
            }
          }
          break;
        }

        case 'summary_generated':
          newNodeStatuses['summarize'] = 'success';
          break;

        case 'workflow_end':
          newNodeStatuses['end'] = event.metadata?.success ? 'success' : 'error';
          break;

        case 'workflow_error':
          newError = event.content || 'Unknown error';
          newNodeStatuses['end'] = 'error';
          break;
      }

      return {
        ...prev,
        events: newEvents,
        nodeStatuses: newNodeStatuses,
        nodeLogs: newNodeLogs,
        error: newError,
        executionId: newExecutionId,
      };
    });
  }, []);

  const createWebSocket = useCallback((
    config: EvalConfig,
    isReconnect: boolean = false,
    resolve?: (value: void) => void,
    reject?: (reason: Error) => void
  ) => {
    if (isUnmountedRef.current) return;

    setState(prev => ({
      ...prev,
      connectionState: isReconnect ? 'reconnecting' : 'connecting',
    }));

    try {
      const wsUrl = getWebSocketUrl('/api/ws/eval/generate');
      const ws = new WebSocket(wsUrl);
      websocketRef.current = ws;
      currentConfigRef.current = config;
      shouldReconnectRef.current = true;

      ws.onopen = () => {
        if (isUnmountedRef.current) { ws.close(); return; }

        setState(prev => ({
          ...prev,
          connectionState: 'connected',
          reconnectAttempts: 0,
          error: isReconnect ? null : prev.error,
        }));

        if (isReconnect && currentExecutionIdRef.current) {
          ws.send(JSON.stringify({ type: 'resume', execution_id: currentExecutionIdRef.current }));
        } else {
          ws.send(JSON.stringify({ type: 'start', config }));
        }
      };

      ws.onmessage = (event) => {
        if (isUnmountedRef.current) return;
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          switch (message.type) {
            case 'event':
              if (message.data) {
                if (message.data.event_type === 'workflow_start' && message.data.metadata?.execution_id) {
                  currentExecutionIdRef.current = message.data.metadata.execution_id as string;
                }
                processEvent(message.data);
              }
              break;
            case 'resumed':
              break;
            case 'heartbeat':
              break;
            case 'error':
              shouldReconnectRef.current = false;
              currentExecutionIdRef.current = null;
              setState(prev => ({
                ...prev,
                error: message.message || 'Unknown error',
                isEvaluating: false,
                connectionState: 'disconnected',
              }));
              break;
            case 'cancelled':
              shouldReconnectRef.current = false;
              currentExecutionIdRef.current = null;
              setState(prev => ({
                ...prev,
                error: 'Evaluation cancelled by user',
                isEvaluating: false,
                connectionState: 'disconnected',
              }));
              break;
            case 'complete':
              shouldReconnectRef.current = false;
              currentExecutionIdRef.current = null;
              setState(prev => ({
                ...prev,
                isEvaluating: false,
                connectionState: 'disconnected',
              }));
              break;
          }
        } catch {
          // ignore parse errors
        }
      };

      ws.onerror = () => {};

      ws.onclose = (event) => {
        if (isUnmountedRef.current) return;
        websocketRef.current = null;

        setState(prev => {
          const shouldAttemptReconnect =
            shouldReconnectRef.current &&
            prev.isEvaluating &&
            !event.wasClean &&
            prev.reconnectAttempts < RECONNECT_CONFIG.maxAttempts &&
            currentConfigRef.current !== null;

          if (shouldAttemptReconnect) {
            const delay = getReconnectDelay(prev.reconnectAttempts);
            reconnectTimeoutRef.current = setTimeout(() => {
              if (!isUnmountedRef.current && currentConfigRef.current) {
                createWebSocket(currentConfigRef.current, true, resolve, reject);
              }
            }, delay);
            return { ...prev, connectionState: 'reconnecting', reconnectAttempts: prev.reconnectAttempts + 1 };
          }

          const finalState: Partial<EvaluationState> = { connectionState: 'disconnected' };
          if (prev.isEvaluating) {
            finalState.isEvaluating = false;
            if (!event.wasClean && prev.reconnectAttempts >= RECONNECT_CONFIG.maxAttempts) {
              finalState.error = 'Connection lost after multiple reconnection attempts';
            }
          }
          return { ...prev, ...finalState };
        });

        if (resolve && !shouldReconnectRef.current) resolve();
      };

    } catch (err) {
      setState(prev => ({
        ...prev,
        error: err instanceof Error ? err.message : 'Unknown error',
        isEvaluating: false,
        connectionState: 'disconnected',
      }));
      if (reject) reject(err instanceof Error ? err : new Error('Unknown error'));
    }
  }, [processEvent, getReconnectDelay]);

  const startEvaluation = useCallback(async (config: EvalConfig) => {
    if (state.isEvaluating) {
      throw new Error('An evaluation is already running.');
    }

    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    currentExecutionIdRef.current = null;

    setState({
      isEvaluating: true,
      config,
      events: [],
      nodeStatuses: {},
      nodeLogs: {},
      error: null,
      executionId: null,
      connectionState: 'connecting',
      reconnectAttempts: 0,
    });

    return new Promise<void>((resolve, reject) => {
      createWebSocket(config, false, resolve, reject);
    });
  }, [state.isEvaluating, createWebSocket]);

  const stopEvaluation = useCallback(async () => {
    shouldReconnectRef.current = false;
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (websocketRef.current && websocketRef.current.readyState === WebSocket.OPEN) {
      try {
        websocketRef.current.send(JSON.stringify({ type: 'cancel' }));
        await new Promise(resolve => setTimeout(resolve, 100));
      } catch { /* ignore */ }
    }

    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }

    try {
      await fetch('/api/eval/cancel', { method: 'POST' });
    } catch { /* ignore */ }

    setState(prev => ({
      ...prev,
      isEvaluating: false,
      error: 'Evaluation cancelled by user',
      connectionState: 'disconnected',
      reconnectAttempts: 0,
    }));

    currentConfigRef.current = null;
    currentExecutionIdRef.current = null;
    try { sessionStorage.removeItem(SESSION_STORAGE_KEY); } catch { /* ignore */ }
  }, []);

  const reconnect = useCallback(async () => {
    const config = currentConfigRef.current || state.config;
    if (!config) throw new Error('No configuration available for reconnection');

    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }

    setState(prev => ({
      ...prev,
      isEvaluating: true,
      error: null,
      connectionState: 'reconnecting',
      reconnectAttempts: 0,
    }));

    return new Promise<void>((resolve, reject) => {
      createWebSocket(config, true, resolve, reject);
    });
  }, [state.config, createWebSocket]);

  const clearEvaluation = useCallback(() => {
    shouldReconnectRef.current = false;
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }
    currentConfigRef.current = null;
    currentExecutionIdRef.current = null;
    setState(DEFAULT_STATE);
    try { sessionStorage.removeItem(SESSION_STORAGE_KEY); } catch { /* ignore */ }
  }, []);

  const getNodeLogs = useCallback((nodeId: string): StreamingEvent[] => {
    return state.nodeLogs[nodeId] || [];
  }, [state.nodeLogs]);

  const value: EvaluationContextValue = {
    ...state,
    startEvaluation,
    stopEvaluation,
    clearEvaluation,
    getNodeLogs,
    reconnect,
  };

  return (
    <EvaluationContext.Provider value={value}>
      {children}
    </EvaluationContext.Provider>
  );
}
