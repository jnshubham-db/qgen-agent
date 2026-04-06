import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function getWebSocketUrl(path: string): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}${path}`;
}

export function formatDuration(seconds: number): string {
  if (seconds < 60) return `${seconds}s`;
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}m ${secs}s`;
}

export function formatTimestamp(timestamp: string): string {
  return new Date(timestamp).toLocaleString();
}

const CODING_NODE_LABELS: Record<string, string> = {
  start: 'Start',
  gen_dataset: 'Generate Dataset',
  val_dataset: 'Validate Dataset',
  check_dataset: 'Check Dataset',
  fix_dataset: 'Fix Dataset',
  fork: 'Parallel Split',
  gen_sql: 'Generate SQL',
  val_sql: 'Validate SQL',
  check_sql: 'Check SQL',
  fix_sql: 'Fix SQL',
  export_sql: 'Export SQL',
  gen_py: 'Generate Python',
  val_py: 'Validate Python',
  check_py: 'Check Python',
  fix_py: 'Fix Python',
  export_py: 'Export Python',
  gen_spark: 'Generate Spark',
  val_spark: 'Validate Spark',
  check_spark: 'Check Spark',
  fix_spark: 'Fix Spark',
  export_spark: 'Export Spark',
  consolidate: 'Consolidate',
  export_notebooks: 'Export Notebooks',
  end: 'Finish',
};

export function getNodeLabel(nodeId: string): string {
  if (CODING_NODE_LABELS[nodeId]) {
    return CODING_NODE_LABELS[nodeId];
  }

  const questionMatch = nodeId.match(/^(sql|py|spark)_q(\d+)$/);
  if (questionMatch) {
    const [, section, num] = questionMatch;
    const sectionName = section === 'py' ? 'Python' : section.charAt(0).toUpperCase() + section.slice(1);
    return `${sectionName} Question ${num}`;
  }

  return nodeId.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}
