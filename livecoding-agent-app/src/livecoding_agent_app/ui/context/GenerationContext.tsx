/**
 * Global context for generation state management.
 * Manages WebSocket streaming events, node statuses, and per-node logs.
 * 
 * Key features:
 * - WebSocket-based real-time event streaming with automatic reconnection
 * - Maps call_id to individual question nodes for proper log routing
 * - Persists state to sessionStorage for page refresh resilience
 * - Uses atomic state updates to prevent graph flickering
 * - Exponential backoff for reconnection attempts
 */

import { createContext, useContext, useState, useCallback, useRef, ReactNode, useEffect } from 'react';
import type { AgentConfig, StreamingEvent, NodeStatus } from '@/components/workflow/types';
import { mapEventToReactFlowNodeId } from '@/components/workflow/ReactFlowGraph';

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
 * WebSocket connection state
 */
type ConnectionState = 'disconnected' | 'connecting' | 'connected' | 'reconnecting';

/**
 * Reconnection configuration
 */
const RECONNECT_CONFIG = {
  maxAttempts: 5,
  baseDelayMs: 1000,
  maxDelayMs: 30000,
  backoffMultiplier: 2,
};

const SESSION_STORAGE_KEY = 'qgen-generation-state';

interface GenerationState {
  isGenerating: boolean;
  config: AgentConfig | null;
  events: StreamingEvent[];
  nodeStatuses: Record<string, NodeStatus>;
  nodeLogs: Record<string, StreamingEvent[]>;  // Per-node log accumulation
  error: string | null;
  executionId: string | null;
  notebooks: Array<{ filename: string; path: string; is_solution: boolean; workspace_url: string }>;
  connectionState: ConnectionState;
  reconnectAttempts: number;
}

interface GenerationContextValue extends GenerationState {
  startGeneration: (config: AgentConfig) => Promise<void>;
  stopGeneration: () => void;
  clearGeneration: () => void;
  getNodeLogs: (nodeId: string) => StreamingEvent[];
  reconnect: () => Promise<void>;
}

const DEFAULT_STATE: GenerationState = {
  isGenerating: false,
  config: null,
  events: [],
  nodeStatuses: {},
  nodeLogs: {},
  error: null,
  executionId: null,
  notebooks: [],
  connectionState: 'disconnected',
  reconnectAttempts: 0,
};

/**
 * Load persisted state from sessionStorage.
 * Returns DEFAULT_STATE if nothing is stored or if there's an error.
 */
function loadPersistedState(): GenerationState {
  try {
    const stored = sessionStorage.getItem(SESSION_STORAGE_KEY);
    if (stored) {
      const parsed = JSON.parse(stored);
      // If it was generating before, mark as not generating (connection lost)
      // but keep all the accumulated data for display
      return {
        ...parsed,
        isGenerating: false, // Connection is lost on refresh
        connectionState: 'disconnected' as ConnectionState,
        reconnectAttempts: 0,
      };
    }
  } catch (e) {
    console.warn('Failed to load generation state from sessionStorage:', e);
  }
  return DEFAULT_STATE;
}

/**
 * Persist state to sessionStorage.
 * Only persists if there's meaningful data (events or config).
 */
function persistState(state: GenerationState): void {
  try {
    // Only persist if there's meaningful data
    if (state.events.length > 0 || state.config) {
      sessionStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(state));
    } else {
      sessionStorage.removeItem(SESSION_STORAGE_KEY);
    }
  } catch (e) {
    console.warn('Failed to persist generation state to sessionStorage:', e);
  }
}

const GenerationContext = createContext<GenerationContextValue | undefined>(undefined);

export function useGeneration() {
  const context = useContext(GenerationContext);
  if (!context) {
    throw new Error('useGeneration must be used within a GenerationProvider');
  }
  return context;
}

interface GenerationProviderProps {
  children: ReactNode;
}

/**
 * Parses question_config from LLM inputs to extract question number.
 * The input looks like: "{\"question_number\": 1, \"difficulty\": \"hard\"}"
 */
function parseQuestionNumber(inputs: Record<string, unknown> | undefined): number | null {
  if (!inputs?.question_config) return null;
  
  try {
    const configStr = String(inputs.question_config);
    const config = JSON.parse(configStr);
    return typeof config.question_number === 'number' ? config.question_number : null;
  } catch {
    return null;
  }
}

/**
 * Determines the section (sql, python, spark) from node_name.
 */
function getSectionFromNodeName(nodeName: string | null): string | null {
  if (!nodeName) return null;
  
  const lower = nodeName.toLowerCase();
  if (lower.includes('sql')) return 'sql';
  if (lower.includes('python')) return 'python';
  if (lower.includes('spark')) return 'spark';
  return null;
}

/**
 * Maps an event to all relevant node IDs for log accumulation.
 * Uses callIdToNodeMap to route LLM events with call_id to specific question nodes.
 */
function getRelevantNodeIds(
  event: StreamingEvent, 
  callIdToNodeMap: Record<string, string>
): string[] {
  const nodeIds: string[] = [];
  const nodeName = event.node_name;
  const callId = event.metadata?.call_id as string | undefined;
  
  // Check if this event has a call_id that maps to a specific question node
  if (callId && callIdToNodeMap[callId]) {
    nodeIds.push(callIdToNodeMap[callId]);
  }
  
  // Direct mapping from event node_name to graph node ID
  if (nodeName) {
    const mappedId = mapEventToReactFlowNodeId(nodeName);
    if (mappedId) {
      nodeIds.push(mappedId);
    }
  }
  
  // Special handling for workflow-level events
  if (event.event_type === 'workflow_start') {
    nodeIds.push('start');
  } else if (event.event_type === 'workflow_end') {
    nodeIds.push('end');
    nodeIds.push('consolidate');
  } else if (event.event_type === 'workflow_error') {
    nodeIds.push('end');
  }
  
  // Section complete events go to consolidate
  if (event.event_type === 'section_complete') {
    nodeIds.push('consolidate');
  }
  
  // Notebook generated events - map to appropriate export node
  if (event.event_type === 'notebook_generated') {
    const filename = String(event.metadata?.filename || '');
    if (filename.includes('SQL') || filename.includes('sql')) {
      nodeIds.push('export_sql');
    } else if (filename.includes('Python') || filename.includes('python')) {
      nodeIds.push('export_py');
    } else if (filename.includes('Spark') || filename.includes('spark')) {
      nodeIds.push('export_spark');
    }
    // Dataset notebook goes to end
    if (filename.includes('Dataset') || filename.includes('00_')) {
      nodeIds.push('end');
    }
  }
  
  // Question generated events - map to specific question node (e.g., sql_q1)
  if (event.event_type === 'question_generated') {
    const section = String(event.metadata?.section || '').toLowerCase();
    const questionNum = event.metadata?.question_num as number;
    
    if (section && questionNum) {
      const sectionKey = section === 'python' ? 'py' : section;
      nodeIds.push(`${sectionKey}_q${questionNum}`);
    }
  }
  
  // Fix events - map to appropriate fix node based on section in metadata or node_name
  if (event.event_type === 'fix_start' || event.event_type === 'fix_applied' || event.event_type === 'fix_failed') {
    const section = String(event.metadata?.section || event.node_name || '').toLowerCase();
    if (section.includes('dataset')) {
      nodeIds.push('fix_dataset');
      nodeIds.push('val_dataset'); // Also add to validation node for context
    } else if (section.includes('sql')) {
      nodeIds.push('fix_sql');
    } else if (section.includes('python')) {
      nodeIds.push('fix_py');
    } else if (section.includes('spark')) {
      nodeIds.push('fix_spark');
    }
  }
  
  // Validation events for dataset - also route to check_dataset
  if (event.event_type === 'validation_start' || event.event_type === 'validation_result') {
    const section = String(event.metadata?.section || event.node_name || '').toLowerCase();
    if (section.includes('dataset')) {
      nodeIds.push('val_dataset');
      nodeIds.push('check_dataset');
    }
  }
  
  // Status events - try to route to relevant node based on content
  if (event.event_type === 'status') {
    const content = String(event.content || '').toLowerCase();
    if (content.includes('dataset') && (content.includes('fix') || content.includes('retry'))) {
      nodeIds.push('fix_dataset');
      nodeIds.push('val_dataset');
    }
  }
  
  return [...new Set(nodeIds)]; // Remove duplicates
}

export function GenerationProvider({ children }: GenerationProviderProps) {
  // Initialize state from sessionStorage (for page refresh resilience)
  const [state, setState] = useState<GenerationState>(() => loadPersistedState());
  
  // WebSocket reference for streaming connection
  const websocketRef = useRef<WebSocket | null>(null);
  
  // Track call_id to question node mapping (e.g., "abc-123" -> "sql_q1")
  // This allows us to route LLM events to specific question nodes
  const callIdToNodeMapRef = useRef<Record<string, string>>({});
  
  // Reconnection state
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const shouldReconnectRef = useRef<boolean>(false);
  const currentConfigRef = useRef<AgentConfig | null>(null);
  const currentExecutionIdRef = useRef<string | null>(null);
  const isUnmountedRef = useRef<boolean>(false);

  // Persist state to sessionStorage whenever it changes
  useEffect(() => {
    persistState(state);
  }, [state]);
  
  // Cleanup on unmount
  useEffect(() => {
    return () => {
      isUnmountedRef.current = true;
      
      // Clear any pending reconnection
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }
      
      // Close WebSocket connection
      if (websocketRef.current) {
        shouldReconnectRef.current = false;
        websocketRef.current.close();
        websocketRef.current = null;
      }
    };
  }, []);
  
  /**
   * Calculate delay for reconnection with exponential backoff
   */
  const getReconnectDelay = useCallback((attempt: number): number => {
    const delay = Math.min(
      RECONNECT_CONFIG.baseDelayMs * Math.pow(RECONNECT_CONFIG.backoffMultiplier, attempt),
      RECONNECT_CONFIG.maxDelayMs
    );
    // Add some jitter to prevent thundering herd
    return delay + Math.random() * 1000;
  }, []);

  /**
   * Process a streaming event with a single atomic state update.
   * This prevents graph flickering caused by multiple rapid setState calls.
   */
  const processEvent = useCallback((event: StreamingEvent) => {
    setState(prev => {
      // Start with copies of all state that might change
      const newEvents = [...prev.events, event];
      const newNodeStatuses = { ...prev.nodeStatuses };
      const newNodeLogs = { ...prev.nodeLogs };
      let newNotebooks = [...prev.notebooks];
      let newError = prev.error;
      let newExecutionId = prev.executionId;
      
      // Accumulate logs per node
      const relevantNodeIds = getRelevantNodeIds(event, callIdToNodeMapRef.current);
      relevantNodeIds.forEach(nodeId => {
        newNodeLogs[nodeId] = [...(newNodeLogs[nodeId] || []), event];
      });
      
      // Register call_id mapping for LLM events with question_config
      if (event.event_type === 'llm_start' && event.metadata?.call_id && event.metadata?.inputs) {
        const callId = event.metadata.call_id as string;
        const inputs = event.metadata.inputs as Record<string, unknown>;
        const questionNum = parseQuestionNumber(inputs);
        const section = getSectionFromNodeName(event.node_name);
        
        if (callId && section && questionNum) {
          const sectionKey = section === 'python' ? 'py' : section;
          const nodeId = `${sectionKey}_q${questionNum}`;
          callIdToNodeMapRef.current[callId] = nodeId;
          newNodeStatuses[nodeId] = 'running';
        }
      }

      // Update node statuses based on event type
      switch (event.event_type) {
        case 'workflow_start':
          newNodeStatuses['start'] = 'success';
          newExecutionId = (event.metadata?.execution_id as string) || null;
          break;

        case 'node_start': {
          const mappedNodeId = mapEventToReactFlowNodeId(event.node_name);
          if (mappedNodeId) {
            newNodeStatuses[mappedNodeId] = 'running';
          }
          
          // When dataset validation starts, update check_dataset node
          if (event.node_name === 'validate_dataset') {
            newNodeStatuses['check_dataset'] = 'running';
          }
          
          // When a branch starts, mark generation and validation nodes as running
          if (event.node_name === 'run_sql_branch') {
            newNodeStatuses['gen_sql'] = 'running';
            newNodeStatuses['fork'] = 'success';
          } else if (event.node_name === 'run_python_branch') {
            newNodeStatuses['gen_py'] = 'running';
            newNodeStatuses['fork'] = 'success';
          } else if (event.node_name === 'run_spark_branch') {
            newNodeStatuses['gen_spark'] = 'running';
            newNodeStatuses['fork'] = 'success';
          }
          break;
        }

        case 'node_end': {
          const mappedNodeId = mapEventToReactFlowNodeId(event.node_name);
          if (mappedNodeId) {
            newNodeStatuses[mappedNodeId] = 'success';
          }
          
          // When dataset generation ends successfully, mark check as passed
          if (event.node_name === 'validate_dataset') {
            newNodeStatuses['check_dataset'] = 'success';
            newNodeStatuses['fork'] = 'running';
          }
          
          // When a branch ends, mark all its nodes as success
          if (event.node_name === 'run_sql_branch') {
            newNodeStatuses['gen_sql'] = 'success';
            newNodeStatuses['val_sql'] = 'success';
            newNodeStatuses['check_sql'] = 'success';
            newNodeStatuses['export_sql'] = 'success';
          } else if (event.node_name === 'run_python_branch') {
            newNodeStatuses['gen_py'] = 'success';
            newNodeStatuses['val_py'] = 'success';
            newNodeStatuses['check_py'] = 'success';
            newNodeStatuses['export_py'] = 'success';
          } else if (event.node_name === 'run_spark_branch') {
            newNodeStatuses['gen_spark'] = 'success';
            newNodeStatuses['val_spark'] = 'success';
            newNodeStatuses['check_spark'] = 'success';
            newNodeStatuses['export_spark'] = 'success';
          }
          
          // Consolidate node
          if (event.node_name === 'consolidate') {
            newNodeStatuses['consolidate'] = 'success';
          }
          break;
        }

        case 'node_error': {
          const mappedNodeId = mapEventToReactFlowNodeId(event.node_name);
          if (mappedNodeId) {
            newNodeStatuses[mappedNodeId] = 'error';
          }
          break;
        }

        // LLM start - also update general generation node status
        case 'llm_start': {
          if (event.node_name) {
            if (event.node_name.startsWith('generate_')) {
              const type = event.node_name.replace('generate_', '');
              const genNodeId = type === 'dataset' ? 'gen_dataset' : `gen_${type === 'python' ? 'py' : type}`;
              newNodeStatuses[genNodeId] = 'running';
            }
            if (event.node_name.startsWith('validate_')) {
              const type = event.node_name.replace('validate_', '');
              const valNodeId = `val_${type === 'python' ? 'py' : type}`;
              newNodeStatuses[valNodeId] = 'running';
            }
          }
          break;
        }

        // LLM thinking/response - update question node status based on call_id
        case 'llm_thinking':
        case 'llm_response': {
          const callId = event.metadata?.call_id as string | undefined;
          if (callId && callIdToNodeMapRef.current[callId]) {
            const nodeId = callIdToNodeMapRef.current[callId];
            newNodeStatuses[nodeId] = 'running';
          }
          
          // Also update general node status
          if (event.node_name?.startsWith('generate_')) {
            const type = event.node_name.replace('generate_', '');
            const genNodeId = type === 'dataset' ? 'gen_dataset' : `gen_${type === 'python' ? 'py' : type}`;
            newNodeStatuses[genNodeId] = 'running';
          }
          break;
        }

        // Tool events - validation jobs running on Databricks
        case 'tool_call':
        case 'tool_running': {
          if (event.node_name) {
            // Map dataset_validation to val_dataset
            if (event.node_name === 'dataset_validation') {
              newNodeStatuses['val_dataset'] = 'running';
            }
            // Map sql_validation, python_validation, spark_validation
            if (event.node_name.includes('_validation')) {
              const type = event.node_name.replace('_validation', '');
              const valNodeId = `val_${type === 'python' ? 'py' : type}`;
              newNodeStatuses[valNodeId] = 'running';
            }
          }
          break;
        }

        case 'tool_result': {
          if (event.node_name) {
            const success = event.metadata?.success === true;
            
            // Map dataset_validation result
            if (event.node_name === 'dataset_validation') {
              newNodeStatuses['val_dataset'] = success ? 'success' : 'error';
              newNodeStatuses['check_dataset'] = success ? 'success' : 'error';
            }
            
            // Map branch validation results
            if (event.node_name.includes('_validation')) {
              const type = event.node_name.replace('_validation', '');
              const valNodeId = `val_${type === 'python' ? 'py' : type}`;
              const checkNodeId = `check_${type === 'python' ? 'py' : type}`;
              newNodeStatuses[valNodeId] = success ? 'success' : 'error';
              newNodeStatuses[checkNodeId] = success ? 'success' : 'retrying';
            }
          }
          break;
        }

        case 'tool_error': {
          if (event.node_name === 'dataset_validation') {
            newNodeStatuses['val_dataset'] = 'error';
            newNodeStatuses['check_dataset'] = 'error';
          }
          break;
        }

        // Question generated - mark specific question node as success
        case 'question_generated': {
          const qSection = String(event.metadata?.section || '').toLowerCase();
          const qNum = event.metadata?.question_num as number;
          
          if (qSection && qNum) {
            const sectionKey = qSection === 'python' ? 'py' : qSection;
            const questionNodeId = `${sectionKey}_q${qNum}`;
            newNodeStatuses[questionNodeId] = 'success';
            // Also update the general generation node
            newNodeStatuses[`gen_${sectionKey}`] = 'running';
          }
          break;
        }

        case 'validation_result': {
          const section = String(event.metadata?.section || event.node_name || '').toLowerCase();
          const passed = event.metadata?.passed === true;
          const isFinal = event.metadata?.is_final === true;
          
          if (!passed) {
            // Validation failed - show retrying state if not final
            if (section.includes('sql')) {
              newNodeStatuses['check_sql'] = isFinal ? 'error' : 'retrying';
              if (!isFinal) newNodeStatuses['fix_sql'] = 'running';
            } else if (section.includes('python')) {
              newNodeStatuses['check_py'] = isFinal ? 'error' : 'retrying';
              if (!isFinal) newNodeStatuses['fix_py'] = 'running';
            } else if (section.includes('spark')) {
              newNodeStatuses['check_spark'] = isFinal ? 'error' : 'retrying';
              if (!isFinal) newNodeStatuses['fix_spark'] = 'running';
            } else if (section.includes('dataset')) {
              newNodeStatuses['check_dataset'] = isFinal ? 'error' : 'retrying';
              if (!isFinal) newNodeStatuses['fix_dataset'] = 'running';
            }
          } else {
            // Validation passed
            if (section.includes('sql')) {
              newNodeStatuses['check_sql'] = 'success';
              newNodeStatuses['val_sql'] = 'success';
            } else if (section.includes('python')) {
              newNodeStatuses['check_py'] = 'success';
              newNodeStatuses['val_py'] = 'success';
            } else if (section.includes('spark')) {
              newNodeStatuses['check_spark'] = 'success';
              newNodeStatuses['val_spark'] = 'success';
            } else if (section.includes('dataset')) {
              newNodeStatuses['check_dataset'] = 'success';
              newNodeStatuses['val_dataset'] = 'success';
              // When dataset passes, fork starts running
              newNodeStatuses['fork'] = 'running';
            }
          }
          break;
        }
        
        case 'fix_start': {
          // Fix attempt starting - show fix node as running
          const section = String(event.metadata?.section || event.node_name || '').toLowerCase();
          const retryAttempt = event.metadata?.retry_attempt as number | undefined;
          const maxRetries = event.metadata?.max_retries as number | undefined;
          
          if (section.includes('sql')) {
            newNodeStatuses['fix_sql'] = 'running';
            newNodeStatuses['check_sql'] = 'retrying';
          } else if (section.includes('python')) {
            newNodeStatuses['fix_py'] = 'running';
            newNodeStatuses['check_py'] = 'retrying';
          } else if (section.includes('spark')) {
            newNodeStatuses['fix_spark'] = 'running';
            newNodeStatuses['check_spark'] = 'retrying';
          } else if (section.includes('dataset')) {
            newNodeStatuses['fix_dataset'] = 'running';
            newNodeStatuses['check_dataset'] = 'retrying';
          }
          break;
        }

        case 'fix_applied': {
          // Fix completed successfully, back to validation
          const section = String(event.metadata?.section || event.node_name || '').toLowerCase();
          if (section.includes('sql')) {
            newNodeStatuses['fix_sql'] = 'success';
            newNodeStatuses['val_sql'] = 'running';
          } else if (section.includes('python')) {
            newNodeStatuses['fix_py'] = 'success';
            newNodeStatuses['val_py'] = 'running';
          } else if (section.includes('spark')) {
            newNodeStatuses['fix_spark'] = 'success';
            newNodeStatuses['val_spark'] = 'running';
          } else if (section.includes('dataset')) {
            newNodeStatuses['fix_dataset'] = 'success';
            newNodeStatuses['val_dataset'] = 'running';
          }
          break;
        }
        
        case 'fix_failed': {
          // Fix attempt failed - show fix node with error status
          // Note: Workflow may still retry with another fix attempt
          const section = String(event.metadata?.section || event.node_name || '').toLowerCase();
          if (section.includes('sql')) {
            newNodeStatuses['fix_sql'] = 'error';
          } else if (section.includes('python')) {
            newNodeStatuses['fix_py'] = 'error';
          } else if (section.includes('spark')) {
            newNodeStatuses['fix_spark'] = 'error';
          } else if (section.includes('dataset')) {
            newNodeStatuses['fix_dataset'] = 'error';
          }
          break;
        }

        case 'notebook_generated': {
          // Track generated notebooks with full info, avoiding duplicates
          const filename = String(event.metadata?.filename || '');
          const path = String(event.metadata?.workspace_path || '');
          const is_solution = Boolean(event.metadata?.is_solution);
          const workspace_url = String(event.metadata?.workspace_url || '');
          
          // Only add if not already present (deduplicate by filename)
          const alreadyExists = newNotebooks.some(nb => nb.filename === filename);
          if (!alreadyExists && filename) {
            newNotebooks = [...newNotebooks, { filename, path, is_solution, workspace_url }];
          }
          
          // Update export nodes
          if (filename.includes('SQL') || filename.includes('sql')) {
            newNodeStatuses['export_sql'] = 'running';
          } else if (filename.includes('Python') || filename.includes('python')) {
            newNodeStatuses['export_py'] = 'running';
          } else if (filename.includes('Spark') || filename.includes('spark')) {
            newNodeStatuses['export_spark'] = 'running';
          }
          break;
        }

        case 'section_complete': {
          // Mark branch as fully complete, consolidate running
          const sectionName = String(event.node_name || event.metadata?.section || '').toLowerCase();
          if (sectionName === 'sql') {
            newNodeStatuses['export_sql'] = 'success';
            newNodeStatuses['consolidate'] = 'running';
          } else if (sectionName === 'python') {
            newNodeStatuses['export_py'] = 'success';
            newNodeStatuses['consolidate'] = 'running';
          } else if (sectionName === 'spark') {
            newNodeStatuses['export_spark'] = 'success';
            newNodeStatuses['consolidate'] = 'running';
          }
          break;
        }

        case 'workflow_end':
          newNodeStatuses['consolidate'] = 'success';
          newNodeStatuses['end'] = event.metadata?.success ? 'success' : 'error';
          break;

        case 'workflow_error':
          newError = event.content || 'Unknown error';
          newNodeStatuses['end'] = 'error';
          break;

        case 'workflow_cancelled':
          newError = 'Execution cancelled by user';
          break;
      }

      // Return the new state (single atomic update)
      return {
        ...prev,
        events: newEvents,
        nodeStatuses: newNodeStatuses,
        nodeLogs: newNodeLogs,
        notebooks: newNotebooks,
        error: newError,
        executionId: newExecutionId,
      };
    });
  }, []);

  /**
   * Create and manage WebSocket connection with reconnection support
   */
  const createWebSocket = useCallback((
    config: AgentConfig,
    isReconnect: boolean = false,
    resolve?: (value: void) => void,
    reject?: (reason: Error) => void
  ) => {
    if (isUnmountedRef.current) return;
    
    // Update connection state
    setState(prev => ({
      ...prev,
      connectionState: isReconnect ? 'reconnecting' : 'connecting',
    }));
    
    try {
      const wsUrl = getWebSocketUrl('/api/ws/agent/generate');
      const ws = new WebSocket(wsUrl);
      websocketRef.current = ws;
      currentConfigRef.current = config;
      shouldReconnectRef.current = true;

      ws.onopen = () => {
        if (isUnmountedRef.current) {
          ws.close();
          return;
        }
        
        console.log('WebSocket connected');
        
        // Reset reconnect attempts on successful connection
        setState(prev => ({
          ...prev,
          connectionState: 'connected',
          reconnectAttempts: 0,
          error: isReconnect ? null : prev.error, // Clear error on reconnect
        }));
        
        // If reconnecting and we have an execution ID, try to resume
        if (isReconnect && currentExecutionIdRef.current) {
          console.log('Attempting to resume execution:', currentExecutionIdRef.current);
          ws.send(JSON.stringify({ 
            type: 'resume', 
            execution_id: currentExecutionIdRef.current 
          }));
        } else {
          // Send start message with config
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
                // Track execution_id from workflow_start event
                if (message.data.event_type === 'workflow_start' && message.data.metadata?.execution_id) {
                  currentExecutionIdRef.current = message.data.metadata.execution_id as string;
                }
                processEvent(message.data);
              }
              break;
            
            case 'resumed':
              // Successfully resumed an existing execution
              console.log('Successfully resumed execution:', message.execution_id);
              break;
            
            case 'heartbeat':
              // Heartbeat received - connection is alive
              // Update last heartbeat timestamp for monitoring
              console.debug('Heartbeat received:', message.count);
              break;
            
            case 'error':
              shouldReconnectRef.current = false; // Don't reconnect on server error
              currentExecutionIdRef.current = null;
              setState(prev => ({
                ...prev,
                error: message.message || 'Unknown error',
                isGenerating: false,
                connectionState: 'disconnected',
              }));
              break;
            
            case 'cancelled':
              shouldReconnectRef.current = false;
              currentExecutionIdRef.current = null;
              setState(prev => ({
                ...prev,
                error: 'Execution cancelled by user',
                isGenerating: false,
                connectionState: 'disconnected',
              }));
              break;
            
            case 'complete':
              shouldReconnectRef.current = false; // Generation complete, no need to reconnect
              currentExecutionIdRef.current = null;
              setState(prev => ({
                ...prev,
                isGenerating: false,
                connectionState: 'disconnected',
              }));
              break;
          }
        } catch (e) {
          console.warn('Failed to parse WebSocket message:', event.data, e);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        // Don't update state here - let onclose handle it
      };

      ws.onclose = (event) => {
        if (isUnmountedRef.current) return;
        
        websocketRef.current = null;
        const wasClean = event.wasClean;
        const closeCode = event.code;
        
        console.log(`WebSocket closed: code=${closeCode}, clean=${wasClean}`);
        
        setState(prev => {
          // Check if we should attempt reconnection
          const shouldAttemptReconnect = 
            shouldReconnectRef.current && 
            prev.isGenerating && 
            !wasClean &&
            prev.reconnectAttempts < RECONNECT_CONFIG.maxAttempts &&
            currentConfigRef.current !== null;
          
          if (shouldAttemptReconnect) {
            // Schedule reconnection
            const delay = getReconnectDelay(prev.reconnectAttempts);
            console.log(`Scheduling reconnection in ${delay}ms (attempt ${prev.reconnectAttempts + 1})`);
            
            reconnectTimeoutRef.current = setTimeout(() => {
              if (!isUnmountedRef.current && currentConfigRef.current) {
                createWebSocket(currentConfigRef.current, true, resolve, reject);
              }
            }, delay);
            
            return {
              ...prev,
              connectionState: 'reconnecting',
              reconnectAttempts: prev.reconnectAttempts + 1,
            };
          }
          
          // No reconnection - update final state
          const finalState: Partial<GenerationState> = {
            connectionState: 'disconnected',
          };
          
          if (prev.isGenerating) {
            finalState.isGenerating = false;
            if (!wasClean && prev.reconnectAttempts >= RECONNECT_CONFIG.maxAttempts) {
              finalState.error = 'Connection lost after multiple reconnection attempts';
            } else if (!wasClean) {
              finalState.error = prev.error || 'Connection closed unexpectedly';
            }
          }
          
          return { ...prev, ...finalState };
        });
        
        // Resolve the promise if this was the final close
        if (resolve && !shouldReconnectRef.current) {
          resolve();
        }
      };

    } catch (err) {
      setState(prev => ({
        ...prev,
        error: err instanceof Error ? err.message : 'Unknown error',
        isGenerating: false,
        connectionState: 'disconnected',
      }));
      if (reject) {
        reject(err instanceof Error ? err : new Error('Unknown error'));
      }
    }
  }, [processEvent, getReconnectDelay]);

  const startGeneration = useCallback(async (config: AgentConfig) => {
    // Check if already running
    if (state.isGenerating) {
      throw new Error('A generation process is already running. Please wait or cancel it first.');
    }

    // Clear any pending reconnection
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Clear call_id to node mapping and execution ID for new generation
    callIdToNodeMapRef.current = {};
    currentExecutionIdRef.current = null;

    // Reset state
    setState({
      isGenerating: true,
      config,
      events: [],
      nodeStatuses: {},
      nodeLogs: {},
      error: null,
      executionId: null,
      notebooks: [],
      connectionState: 'connecting',
      reconnectAttempts: 0,
    });

    return new Promise<void>((resolve, reject) => {
      createWebSocket(config, false, resolve, reject);
    });
  }, [state.isGenerating, createWebSocket]);

  const stopGeneration = useCallback(async () => {
    // Prevent automatic reconnection
    shouldReconnectRef.current = false;
    
    // Clear any pending reconnection
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    
    // Send cancel message via WebSocket if connected
    if (websocketRef.current && websocketRef.current.readyState === WebSocket.OPEN) {
      try {
        websocketRef.current.send(JSON.stringify({ type: 'cancel' }));
        // Wait a moment for the server to acknowledge
        await new Promise(resolve => setTimeout(resolve, 100));
      } catch (e) {
        console.warn('Failed to send cancel message via WebSocket:', e);
      }
    }
    
    // Close the WebSocket connection
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }
    
    // Also call the backend cancel endpoint as a fallback
    // This ensures the agent process is terminated even if WebSocket is disconnected
    try {
      const response = await fetch('/api/agent/cancel', {
        method: 'POST',
      });
      const result = await response.json();
      console.log('Cancel result:', result);
    } catch (e) {
      console.warn('Failed to cancel execution on backend:', e);
    }
    
    // Update state to reflect cancellation
    setState(prev => ({
      ...prev,
      isGenerating: false,
      error: 'Execution cancelled by user',
      connectionState: 'disconnected',
      reconnectAttempts: 0,
    }));
    
    // Clear refs
    currentConfigRef.current = null;
    currentExecutionIdRef.current = null;
    
    // Clear sessionStorage to prevent showing stale "running" state on refresh
    try {
      sessionStorage.removeItem(SESSION_STORAGE_KEY);
    } catch (e) {
      console.warn('Failed to clear sessionStorage on cancel:', e);
    }
  }, []);
  
  /**
   * Manually trigger a reconnection attempt.
   * Useful when the user wants to retry after connection failure.
   */
  const reconnect = useCallback(async () => {
    // Check if we have a config to reconnect with
    const config = currentConfigRef.current || state.config;
    if (!config) {
      throw new Error('No configuration available for reconnection');
    }
    
    // Clear any pending reconnection
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    
    // Close existing connection if any
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }
    
    // Reset reconnection attempts and reconnect
    setState(prev => ({
      ...prev,
      isGenerating: true,
      error: null,
      connectionState: 'reconnecting',
      reconnectAttempts: 0,
    }));
    
    return new Promise<void>((resolve, reject) => {
      createWebSocket(config, true, resolve, reject);
    });
  }, [state.config, createWebSocket]);

  const clearGeneration = useCallback(() => {
    // Prevent reconnection
    shouldReconnectRef.current = false;
    
    // Clear any pending reconnection
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    
    // Close any existing connection
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }
    
    // Clear refs
    currentConfigRef.current = null;
    currentExecutionIdRef.current = null;
    
    setState(DEFAULT_STATE);
    
    // Also clear from sessionStorage
    try {
      sessionStorage.removeItem(SESSION_STORAGE_KEY);
    } catch (e) {
      console.warn('Failed to clear sessionStorage:', e);
    }
  }, []);

  // Get logs for a specific node
  const getNodeLogs = useCallback((nodeId: string): StreamingEvent[] => {
    return state.nodeLogs[nodeId] || [];
  }, [state.nodeLogs]);

  const value: GenerationContextValue = {
    ...state,
    startGeneration,
    stopGeneration,
    clearGeneration,
    getNodeLogs,
    reconnect,
  };

  return (
    <GenerationContext.Provider value={value}>
      {children}
    </GenerationContext.Provider>
  );
}
