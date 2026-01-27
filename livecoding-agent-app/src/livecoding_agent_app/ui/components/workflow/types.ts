/**
 * Type definitions for the workflow graph components.
 */

export type NodeStatus = 'idle' | 'running' | 'success' | 'error' | 'retrying';

export interface GraphNode {
  id: string;
  label: string;
  type: 'start' | 'dataset' | 'validation' | 'split' | 'sql' | 'python' | 'spark' | 'consolidate' | 'end' | 'condition' | 'fix';
  status: NodeStatus;
  x: number;
  y: number;
  questionNum?: number;
  difficulty?: string;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  type?: 'normal' | 'fail' | 'retry';
}

export interface AgentConfig {
  dataset: {
    domain: string;
    description: string;
    output_path: string;
    large_table_rows: number;
    small_table_rows: number;
    complex_dataset: boolean;
    generate_third_table: boolean;
  };
  sql_questions: {
    difficulties: Array<{ level: string; points: number }>;
  };
  python_questions: {
    difficulties: Array<{ level: string; points: number }>;
  };
  spark_questions: {
    difficulties: Array<{ level: string; points: number }>;
  };
  output_dir_local: string;
  output_dir_databricks: string;
}

export interface LogEntry {
  id: string;
  timestamp: string;
  nodeId: string;
  eventType: string;
  content: string;
  metadata?: Record<string, unknown>;
}

export interface StreamingEvent {
  event_type: string;
  event_id: string;
  timestamp: string;
  node_name: string | null;
  content: string | null;
  metadata: Record<string, unknown>;
}

export interface NotebookInfo {
  filename: string;
  path: string;
  is_solution: boolean;
  download_url?: string;
  workspace_url?: string;
}

export interface ExecutionHistory {
  id: string;
  timestamp: string;
  config: AgentConfig;
  status: 'PENDING' | 'RUNNING' | 'COMPLETED' | 'FAILED';
  duration_seconds: number | null;
  artifacts: string[];
  logs: StreamingEvent[];
  workspace_folder: string | null;
  notebooks: NotebookInfo[];
  error_message: string | null;
}
