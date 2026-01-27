/**
 * Utility functions for generating dynamic workflow graphs.
 * 
 * Graph structure:
 * - Dataset Generation
 * - Validation
 * - Parallel Split into 3 branches (SQL, Python, Spark)
 * - Each branch has: sequential questions → validate → conditional diamond → fix loop or export
 * - Consolidate
 * - Generate Rubric
 * - End
 */

import type { AgentConfig, GraphNode, GraphEdge } from './types';

const NODE_WIDTH = 160;
const NODE_HEIGHT = 56;
const HORIZONTAL_GAP = 40;
const VERTICAL_GAP = 60;
const BRANCH_GAP = 280;

// Points per difficulty level
export const DIFFICULTY_POINTS: Record<string, number> = {
  easy: 20,
  medium: 30,
  hard: 40,
};

/**
 * Generate graph nodes based on agent configuration.
 * Creates a workflow with sequential questions per branch, diamond conditionals, and fix loops.
 */
export function generateGraphNodes(config: AgentConfig): GraphNode[] {
  const nodes: GraphNode[] = [];
  
  const sqlCount = config.sql_questions.difficulties.length;
  const pythonCount = config.python_questions.difficulties.length;
  const sparkCount = config.spark_questions.difficulties.length;
  
  // Calculate branch count for positioning
  const activeBranches = [sqlCount > 0, pythonCount > 0, sparkCount > 0].filter(Boolean).length;
  const centerX = 600;
  
  let currentY = 50;
  
  // ==================== MAIN PIPELINE ====================
  
  // Start node
  nodes.push({
    id: 'start',
    label: 'Start',
    type: 'start',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Generate Dataset
  nodes.push({
    id: 'generate_dataset',
    label: 'Generate Dataset',
    type: 'dataset',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Validate Dataset
  nodes.push({
    id: 'validate_dataset',
    label: 'Validate Dataset',
    type: 'validation',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Parallel Split
  nodes.push({
    id: 'parallel_split',
    label: 'Parallel Split',
    type: 'split',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // ==================== BRANCH GENERATION ====================
  
  const branchStartY = currentY;
  let maxBranchHeight = 0;
  
  // Calculate branch X positions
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
  
  let branchIndex = 0;
  
  // SQL Branch
  if (sqlCount > 0) {
    const branchX = branchXPositions[branchIndex++];
    const branchNodes = generateBranchNodes(
      'sql',
      'SQL',
      config.sql_questions.difficulties,
      branchX,
      branchStartY
    );
    nodes.push(...branchNodes);
    const branchHeight = branchNodes.length * (VERTICAL_GAP + NODE_HEIGHT);
    maxBranchHeight = Math.max(maxBranchHeight, branchHeight);
  }
  
  // Python Branch
  if (pythonCount > 0) {
    const branchX = branchXPositions[branchIndex++];
    const branchNodes = generateBranchNodes(
      'python',
      'Python',
      config.python_questions.difficulties,
      branchX,
      branchStartY
    );
    nodes.push(...branchNodes);
    const branchHeight = branchNodes.length * (VERTICAL_GAP + NODE_HEIGHT);
    maxBranchHeight = Math.max(maxBranchHeight, branchHeight);
  }
  
  // Spark Branch
  if (sparkCount > 0) {
    const branchX = branchXPositions[branchIndex++];
    const branchNodes = generateBranchNodes(
      'spark',
      'Spark',
      config.spark_questions.difficulties,
      branchX,
      branchStartY
    );
    nodes.push(...branchNodes);
    const branchHeight = branchNodes.length * (VERTICAL_GAP + NODE_HEIGHT);
    maxBranchHeight = Math.max(maxBranchHeight, branchHeight);
  }
  
  currentY = branchStartY + maxBranchHeight + VERTICAL_GAP;
  
  // ==================== POST-BRANCH NODES ====================
  
  // Consolidate
  nodes.push({
    id: 'consolidate',
    label: 'Consolidate',
    type: 'consolidate',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Generate Rubric
  nodes.push({
    id: 'generate_rubric',
    label: 'Generate Rubric',
    type: 'dataset',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // End
  nodes.push({
    id: 'end',
    label: 'Finish',
    type: 'end',
    status: 'idle',
    x: centerX,
    y: currentY,
  });
  
  return nodes;
}

/**
 * Generate nodes for a single branch (SQL/Python/Spark).
 * Structure: sequential questions → validate → conditional → (fix loop) → export
 */
function generateBranchNodes(
  branchId: string,
  branchLabel: string,
  difficulties: Array<{ level: string; points: number }>,
  x: number,
  startY: number
): GraphNode[] {
  const nodes: GraphNode[] = [];
  let currentY = startY;
  
  // Branch header
  nodes.push({
    id: `run_${branchId}_branch`,
    label: `${branchLabel} Branch`,
    type: branchId as GraphNode['type'],
    status: 'idle',
    x,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Sequential question nodes
  for (let i = 0; i < difficulties.length; i++) {
    const diff = difficulties[i];
    nodes.push({
      id: `${branchId}_q${i + 1}`,
      label: `${branchLabel} Q${i + 1}`,
      type: branchId as GraphNode['type'],
      status: 'idle',
      x,
      y: currentY,
      questionNum: i + 1,
      difficulty: diff.level,
    });
    currentY += VERTICAL_GAP + NODE_HEIGHT;
  }
  
  // Validate node
  nodes.push({
    id: `validate_${branchId}`,
    label: `Validate ${branchLabel}`,
    type: 'validation',
    status: 'idle',
    x,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Conditional diamond node
  nodes.push({
    id: `condition_${branchId}`,
    label: 'Check',
    type: 'condition',
    status: 'idle',
    x,
    y: currentY,
  });
  currentY += VERTICAL_GAP + NODE_HEIGHT;
  
  // Fix node (to the side)
  nodes.push({
    id: `fix_${branchId}`,
    label: `Fix ${branchLabel}`,
    type: 'fix',
    status: 'idle',
    x: x + 180,
    y: currentY - (VERTICAL_GAP + NODE_HEIGHT) / 2,
  });
  
  // Export node
  nodes.push({
    id: `export_${branchId}`,
    label: `Export ${branchLabel}`,
    type: 'dataset',
    status: 'idle',
    x,
    y: currentY,
  });
  
  return nodes;
}

/**
 * Generate graph edges based on nodes.
 */
export function generateGraphEdges(nodes: GraphNode[], config: AgentConfig): GraphEdge[] {
  const edges: GraphEdge[] = [];
  
  const sqlCount = config.sql_questions.difficulties.length;
  const pythonCount = config.python_questions.difficulties.length;
  const sparkCount = config.spark_questions.difficulties.length;
  
  // Main pipeline edges
  edges.push({ id: 'e_start_dataset', source: 'start', target: 'generate_dataset' });
  edges.push({ id: 'e_dataset_validate', source: 'generate_dataset', target: 'validate_dataset' });
  edges.push({ id: 'e_validate_split', source: 'validate_dataset', target: 'parallel_split' });
  
  // Branch edges
  const branches = [
    { id: 'sql', count: sqlCount },
    { id: 'python', count: pythonCount },
    { id: 'spark', count: sparkCount },
  ].filter(b => b.count > 0);
  
  for (const branch of branches) {
    const branchId = branch.id;
    const count = branch.count;
    
    // Split to branch
    edges.push({
      id: `e_split_${branchId}`,
      source: 'parallel_split',
      target: `run_${branchId}_branch`,
    });
    
    // Branch to first question
    edges.push({
      id: `e_${branchId}_branch_q1`,
      source: `run_${branchId}_branch`,
      target: `${branchId}_q1`,
    });
    
    // Sequential questions
    for (let i = 1; i < count; i++) {
      edges.push({
        id: `e_${branchId}_q${i}_q${i + 1}`,
        source: `${branchId}_q${i}`,
        target: `${branchId}_q${i + 1}`,
      });
    }
    
    // Last question to validate
    edges.push({
      id: `e_${branchId}_q${count}_validate`,
      source: `${branchId}_q${count}`,
      target: `validate_${branchId}`,
    });
    
    // Validate to condition
    edges.push({
      id: `e_${branchId}_validate_condition`,
      source: `validate_${branchId}`,
      target: `condition_${branchId}`,
    });
    
    // Condition to fix (failure path)
    edges.push({
      id: `e_${branchId}_condition_fix`,
      source: `condition_${branchId}`,
      target: `fix_${branchId}`,
      type: 'fail',
    });
    
    // Fix back to validate (retry loop)
    edges.push({
      id: `e_${branchId}_fix_validate`,
      source: `fix_${branchId}`,
      target: `validate_${branchId}`,
      type: 'retry',
    });
    
    // Condition to export (success path)
    edges.push({
      id: `e_${branchId}_condition_export`,
      source: `condition_${branchId}`,
      target: `export_${branchId}`,
    });
    
    // Export to consolidate
    edges.push({
      id: `e_${branchId}_export_consolidate`,
      source: `export_${branchId}`,
      target: 'consolidate',
    });
  }
  
  // Post-branch edges
  edges.push({ id: 'e_consolidate_rubric', source: 'consolidate', target: 'generate_rubric' });
  edges.push({ id: 'e_rubric_end', source: 'generate_rubric', target: 'end' });
  
  return edges;
}

/**
 * Map SSE event node names to graph node IDs.
 */
export function mapEventToNodeId(nodeName: string | null): string | null {
  if (!nodeName) return null;
  
  // Direct mappings
  const directMappings: Record<string, string> = {
    'generate_dataset': 'generate_dataset',
    'validate_dataset': 'validate_dataset',
    'parallel_split': 'parallel_split',
    'consolidate': 'consolidate',
    'generate_rubric': 'generate_rubric',
    'export_notebooks': 'generate_rubric',
    'run_sql_branch': 'run_sql_branch',
    'run_python_branch': 'run_python_branch',
    'run_spark_branch': 'run_spark_branch',
    'validate_sql': 'validate_sql',
    'validate_python': 'validate_python',
    'validate_spark': 'validate_spark',
    'fix_sql': 'fix_sql',
    'fix_python': 'fix_python',
    'fix_spark': 'fix_spark',
    'export_sql': 'export_sql',
    'export_python': 'export_python',
    'export_spark': 'export_spark',
    'condition_sql': 'condition_sql',
    'condition_python': 'condition_python',
    'condition_spark': 'condition_spark',
  };
  
  if (directMappings[nodeName]) {
    return directMappings[nodeName];
  }
  
  // Pattern-based mappings for question nodes
  const questionPattern = /^(sql|python|spark)_q(\d+)$/;
  const match = nodeName.match(questionPattern);
  if (match) {
    return nodeName;
  }
  
  return null;
}

/**
 * Get the icon name for a node type.
 */
export function getNodeIconName(type: GraphNode['type']): string {
  const icons: Record<GraphNode['type'], string> = {
    start: 'Play',
    dataset: 'Database',
    validation: 'CheckCircle',
    split: 'GitBranch',
    sql: 'Database',
    python: 'Code',
    spark: 'Zap',
    consolidate: 'Package',
    end: 'CheckCircle2',
    condition: 'GitMerge',
    fix: 'RefreshCw',
  };
  return icons[type] || 'Circle';
}

/**
 * Get status-based colors for nodes.
 */
export function getNodeStatusColors(status: GraphNode['status']): {
  bg: string;
  border: string;
  text: string;
  ring?: string;
} {
  switch (status) {
    case 'running':
      return {
        bg: 'bg-primary/10',
        border: 'border-primary',
        text: 'text-primary',
        ring: 'ring-4 ring-primary/20',
      };
    case 'success':
      return {
        bg: 'bg-success/10',
        border: 'border-success',
        text: 'text-success',
      };
    case 'error':
      return {
        bg: 'bg-destructive/10',
        border: 'border-destructive',
        text: 'text-destructive',
      };
    case 'retrying':
      return {
        bg: 'bg-warning/10',
        border: 'border-warning',
        text: 'text-warning',
        ring: 'ring-2 ring-warning/30',
      };
    default:
      return {
        bg: 'bg-card',
        border: 'border-border',
        text: 'text-muted-foreground',
      };
  }
}
