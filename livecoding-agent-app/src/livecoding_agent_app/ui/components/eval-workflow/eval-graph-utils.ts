/**
 * Utility functions for generating evaluation workflow graphs.
 *
 * Graph structure:
 * Start -> Upload DBC -> Map Notebooks -> Read Notebooks -> [Fork]
 *   -> Eval SQL (evaluate + judge loop)
 *   -> Eval Python/Scala (evaluate + judge loop)
 *   -> Eval Spark (evaluate + judge loop)
 *   -> [Join] -> Summarize -> Calculate Score -> End
 */

import type { Node, Edge } from 'reactflow';

const NODE_WIDTH = 160;
const NODE_HEIGHT = 56;
const VERTICAL_GAP = 60;
const BRANCH_GAP = 280;

export interface EvalGraphConfig {
  active_sections: string[];
}

/**
 * Generate ReactFlow nodes for the evaluation workflow.
 */
export function generateEvalNodes(config?: EvalGraphConfig): Node[] {
  const centerX = 600;
  let currentY = 50;

  const nodes: Node[] = [];

  const addNode = (id: string, label: string, type: string, x: number = centerX) => {
    nodes.push({
      id,
      position: { x: x - NODE_WIDTH / 2, y: currentY },
      data: { label, status: 'idle', nodeType: type },
      type: type === 'start' || type === 'end' ? 'startEnd' : type === 'fork' ? 'fork' : 'task',
    });
    currentY += VERTICAL_GAP + NODE_HEIGHT;
  };

  // Preparation phase
  addNode('start', 'Start', 'start');
  addNode('upload_dbc', 'Upload DBC', 'task');
  addNode('map_notebooks', 'Map Notebooks', 'task');
  addNode('read_notebooks', 'Read Notebooks', 'task');
  addNode('fork', 'Parallel Evaluation', 'fork');

  // Parallel evaluation branches
  const sections = config?.active_sections || ['SQL', 'Python', 'Spark'];
  const activeBranches = sections.length;
  const branchStartY = currentY;

  const branchXPositions: number[] = [];
  if (activeBranches === 1) {
    branchXPositions.push(centerX);
  } else if (activeBranches === 2) {
    branchXPositions.push(centerX - BRANCH_GAP / 2);
    branchXPositions.push(centerX + BRANCH_GAP / 2);
  } else {
    branchXPositions.push(centerX - BRANCH_GAP);
    branchXPositions.push(centerX);
    branchXPositions.push(centerX + BRANCH_GAP);
  }

  sections.forEach((section, idx) => {
    const sectionLower = section.toLowerCase();
    const x = branchXPositions[idx];
    currentY = branchStartY;

    nodes.push({
      id: `eval_${sectionLower}`,
      position: { x: x - NODE_WIDTH / 2, y: currentY },
      data: {
        label: `Eval ${section}`,
        status: 'idle',
        nodeType: sectionLower === 'sql' ? 'sql' : sectionLower === 'spark' ? 'spark' : 'python',
        subtitle: 'Evaluate + Judge',
      },
      type: 'task',
    });
  });

  // Post-evaluation
  currentY = branchStartY + VERTICAL_GAP + NODE_HEIGHT + VERTICAL_GAP;

  nodes.push({
    id: 'join',
    position: { x: centerX - NODE_WIDTH / 2, y: currentY },
    data: { label: 'Join', status: 'idle', nodeType: 'fork' },
    type: 'fork',
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;

  addNode('summarize', 'Summarize', 'task');
  addNode('calculate_score', 'Calculate Score', 'task');
  addNode('end', 'Finish', 'end');

  return nodes;
}

/**
 * Generate ReactFlow edges for the evaluation workflow.
 */
export function generateEvalEdges(config?: EvalGraphConfig): Edge[] {
  const edges: Edge[] = [];
  const sections = config?.active_sections || ['SQL', 'Python', 'Spark'];

  // Preparation chain
  edges.push({ id: 'e_start_upload', source: 'start', target: 'upload_dbc' });
  edges.push({ id: 'e_upload_map', source: 'upload_dbc', target: 'map_notebooks' });
  edges.push({ id: 'e_map_read', source: 'map_notebooks', target: 'read_notebooks' });
  edges.push({ id: 'e_read_fork', source: 'read_notebooks', target: 'fork' });

  // Fork to each eval branch
  sections.forEach(section => {
    const sectionLower = section.toLowerCase();
    edges.push({
      id: `e_fork_eval_${sectionLower}`,
      source: 'fork',
      target: `eval_${sectionLower}`,
    });
    edges.push({
      id: `e_eval_${sectionLower}_join`,
      source: `eval_${sectionLower}`,
      target: 'join',
    });
  });

  // Post-evaluation chain
  edges.push({ id: 'e_join_summarize', source: 'join', target: 'summarize' });
  edges.push({ id: 'e_summarize_score', source: 'summarize', target: 'calculate_score' });
  edges.push({ id: 'e_score_end', source: 'calculate_score', target: 'end' });

  return edges;
}

/**
 * Node labels for the evaluation workflow.
 */
export const EVAL_NODE_LABELS: Record<string, string> = {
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
