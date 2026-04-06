/**
 * Utility functions for evaluation workflow graph labels.
 */

const EVAL_NODE_LABELS: Record<string, string> = {
  start: 'Start',
  upload_dbc: 'Upload DBC',
  map_notebooks: 'Map Notebooks',
  read_notebooks: 'Read Notebooks',
  fork: 'Parallel Evaluation',
  eval_sql: 'Evaluate SQL',
  eval_python: 'Evaluate Python',
  eval_scala: 'Evaluate Scala',
  eval_spark: 'Evaluate Spark',
  judge_sql: 'Judge SQL',
  judge_python: 'Judge Python',
  judge_scala: 'Judge Scala',
  judge_spark: 'Judge Spark',
  retry_sql: 'Retry SQL',
  retry_python: 'Retry Python',
  retry_scala: 'Retry Scala',
  retry_spark: 'Retry Spark',
  join: 'Join',
  summarize: 'Summarize',
  calculate_score: 'Calculate Score',
  end: 'Finish',
};

export function getEvalNodeLabel(nodeId: string): string {
  return EVAL_NODE_LABELS[nodeId] || nodeId.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}
