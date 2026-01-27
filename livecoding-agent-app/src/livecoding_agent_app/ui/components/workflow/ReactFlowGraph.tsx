/**
 * React Flow based workflow graph visualization.
 * Features: Task nodes, Decision diamonds, small Fix nodes, animated edges.
 * 
 * Note: Uses React.memo and stable references to prevent unnecessary re-renders
 * that can cause the graph to disappear.
 */

import React, { useMemo, useCallback, useEffect, useRef, memo } from 'react';
import ReactFlow, {
  Handle,
  Position,
  NodeProps,
  Background,
  Controls,
  Node,
  Edge,
  useReactFlow,
  ReactFlowProvider,
} from 'reactflow';
import 'reactflow/dist/style.css';
import {
  Loader2,
  HelpCircle,
  Wrench,
  Play,
  Database,
  CheckCircle,
  GitBranch,
  GitMerge,
  Code,
  Zap,
  Server,
  CheckCircle2,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import type { AgentConfig, NodeStatus } from './types';

// ============================================================================
// Custom Node Components (memoized to prevent unnecessary re-renders)
// ============================================================================

// 1. Task Node (Rectangle with progress bar)
const TaskNode = memo(({ data, selected }: NodeProps) => {
  const statusColors: Record<string, string> = {
    idle: 'bg-card border-border text-muted-foreground',
    running: 'bg-primary/10 border-primary text-primary ring-2 ring-primary/20',
    success: 'bg-success/10 border-success text-success',
    error: 'bg-destructive/10 border-destructive text-destructive',
    retrying: 'bg-warning/10 border-warning text-warning',
  };

  const Icon = data.icon || HelpCircle;

  return (
    <div
      className={cn(
        'relative px-4 py-3 rounded-xl shadow-md border-2 min-w-[160px] transition-all duration-300 flex items-center gap-3 overflow-hidden',
        statusColors[data.status] || statusColors.idle,
        selected && 'ring-2 ring-primary border-primary shadow-xl'
      )}
    >
      <Handle type="target" position={Position.Top} className="!bg-muted-foreground !w-3 !h-3" />

      <div
        className={cn(
          'p-2 rounded-lg transition-colors shrink-0',
          data.status === 'running' ? 'bg-primary/20' : 'bg-muted/50'
        )}
      >
        {data.status === 'running' ? (
          <Loader2 size={18} className="animate-spin" />
        ) : (
          <Icon size={18} />
        )}
      </div>
      <div className="flex flex-col z-10">
        <span className="text-[10px] font-bold uppercase tracking-wider opacity-70 leading-tight">
          {data.status === 'idle' ? 'Pending' : data.status}
        </span>
        <span className="font-semibold text-sm leading-tight">{data.label}</span>
        {data.difficulty && (
          <span className="text-[9px] opacity-70">
            {data.difficulty} • {data.points}pts
          </span>
        )}
      </div>

      {/* Progress Bar */}
      {data.status === 'running' && (
        <div className="absolute bottom-0 left-0 h-1 bg-primary/20 w-full">
          <div className="h-full bg-primary animate-progress origin-left"></div>
        </div>
      )}

      <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-3 !h-3" />
    </div>
  );
});
TaskNode.displayName = 'TaskNode';

// 2. Decision Node (Diamond)
const DecisionNode = memo(({ data, selected }: NodeProps) => {
  const statusColors: Record<string, string> = {
    idle: 'bg-card border-border text-muted-foreground',
    running: 'bg-primary/10 border-primary text-primary',
    success: 'bg-success/10 border-success text-success',
    error: 'bg-destructive/10 border-destructive text-destructive',
    retrying: 'bg-warning/10 border-warning text-warning',
  };

  const Icon = data.icon || GitMerge;

  return (
    <div className="relative w-14 h-14 flex items-center justify-center">
      <Handle type="target" position={Position.Top} className="!bg-muted-foreground !w-2 !h-2 !-mt-2" />

      <div
        className={cn(
          'absolute inset-0 transform rotate-45 border-2 shadow-md transition-all duration-300',
          statusColors[data.status] || statusColors.idle,
          selected && 'ring-2 ring-primary border-primary'
        )}
      />

      <div className="relative z-10">
        {data.status === 'running' ? (
          <Loader2 size={18} className="animate-spin" />
        ) : (
          <Icon size={18} />
        )}
      </div>

      {/* Label */}
      <div className="absolute top-full mt-2 w-24 text-center pointer-events-none">
        <span className="text-[10px] font-bold text-muted-foreground bg-card/90 px-2 py-0.5 rounded shadow-sm border border-border">
          {data.label}
        </span>
      </div>

      <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-2 !h-2 !-mb-2" />

      {/* Side handles for Fail paths */}
      <Handle type="source" position={Position.Left} id="left" className="!bg-muted-foreground !w-2 !h-2 !-ml-2" />
      <Handle type="source" position={Position.Right} id="right" className="!bg-muted-foreground !w-2 !h-2 !-mr-2" />
    </div>
  );
});
DecisionNode.displayName = 'DecisionNode';

// 3. Fix Node (Small Box)
const FixNode = memo(({ data, selected }: NodeProps) => {
  const statusColors: Record<string, string> = {
    idle: 'bg-card border-border text-muted-foreground',
    running: 'bg-warning/10 border-warning text-warning',
    success: 'bg-success/10 border-success text-success',
    error: 'bg-destructive/10 border-destructive text-destructive',
    retrying: 'bg-warning/10 border-warning text-warning',
  };

  const Icon = data.icon || Wrench;

  return (
    <div
      className={cn(
        'relative w-10 h-10 rounded-lg border-2 shadow-sm transition-all duration-300 flex items-center justify-center',
        statusColors[data.status] || statusColors.idle,
        selected && 'ring-2 ring-primary border-primary shadow-md scale-110'
      )}
    >
      {/* Handles on all sides */}
      <Handle type="target" position={Position.Top} className="!bg-muted-foreground !w-2 !h-2" />
      <Handle type="target" position={Position.Left} id="t-l" className="!bg-muted-foreground !w-2 !h-2" />
      <Handle type="target" position={Position.Right} id="t-r" className="!bg-muted-foreground !w-2 !h-2" />

      <div className="p-1">
        {data.status === 'running' ? (
          <Loader2 size={16} className="animate-spin" />
        ) : (
          <Icon size={16} />
        )}
      </div>

      <Handle type="source" position={Position.Top} id="s-t" className="!bg-muted-foreground !w-2 !h-2" />
      <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-2 !h-2" />
    </div>
  );
});
FixNode.displayName = 'FixNode';

// ============================================================================
// Node & Edge Generation
// ============================================================================

// Increased spacing to prevent overlaps with many questions
const Y_GAP = 140;  // Vertical gap between nodes (increased for better separation)
const X_GAP = 400;  // Horizontal gap between parallel branches (increased for more room)
const FIX_OFFSET_X = 140; // Horizontal offset for fix nodes from decision nodes
const FIX_OFFSET_Y = -40; // Vertical offset for fix nodes (above decision node level)

const ICON_MAP: Record<string, React.ComponentType<{ size?: number }>> = {
  start: Play,
  gen_dataset: Database,
  val_dataset: CheckCircle,
  check_dataset: GitMerge,
  fix_dataset: Wrench,
  fork: GitBranch,
  gen_sql: Database,
  val_sql: CheckCircle,
  check_sql: GitMerge,
  fix_sql: Wrench,
  gen_py: Code,
  val_py: CheckCircle,
  check_py: GitMerge,
  fix_py: Wrench,
  gen_spark: Zap,
  val_spark: CheckCircle,
  check_spark: GitMerge,
  fix_spark: Wrench,
  consolidate: Server,
  export_notebooks: Code,
  end: CheckCircle2,
};

/**
 * Get icon for a node, handling dynamic question nodes
 */
function getNodeIcon(nodeId: string): React.ComponentType<{ size?: number }> {
  // Check static map first
  if (ICON_MAP[nodeId]) return ICON_MAP[nodeId];
  
  // Handle question nodes dynamically
  if (nodeId.startsWith('sql_q')) return Database;
  if (nodeId.startsWith('py_q')) return Code;
  if (nodeId.startsWith('spark_q')) return Zap;
  
  return HelpCircle;
}

export function generateReactFlowNodes(config: AgentConfig): Node[] {
  const nodes: Node[] = [];

  // Center offset to position task nodes (which are ~160px wide) properly
  const TASK_CENTER_OFFSET = -80;
  const DECISION_CENTER_OFFSET = -28; // Decision nodes are 56px wide

  // Helper to create a node
  const addNode = (
    id: string,
    type: 'task' | 'decision' | 'fix',
    x: number,
    y: number,
    label: string,
    extra?: { difficulty?: string; points?: number }
  ) => {
    // Apply center offset based on node type
    const offsetX = type === 'task' ? TASK_CENTER_OFFSET : type === 'decision' ? DECISION_CENTER_OFFSET : 0;
    nodes.push({
      id,
      type,
      position: { x: x + offsetX, y },
      data: {
        label,
        icon: getNodeIcon(id),
        status: 'idle',
        ...extra,
      },
    });
  };

  // === TRUNK (centered at x=0) ===
  let y = 0;
  addNode('start', 'task', 0, y, 'Start');
  y += Y_GAP;
  addNode('gen_dataset', 'task', 0, y, 'Generate Dataset');
  y += Y_GAP;
  addNode('val_dataset', 'task', 0, y, 'Validate Dataset');
  y += Y_GAP;
  const checkDatasetY = y;
  addNode('check_dataset', 'decision', 0, checkDatasetY, 'Valid?');
  // Fix node positioned to the right of decision, between validate and decision
  addNode('fix_dataset', 'fix', FIX_OFFSET_X + 40, checkDatasetY + FIX_OFFSET_Y, 'Fix');
  y += Y_GAP;
  addNode('fork', 'task', 0, y, 'Parallel Split');
  
  const branchStartY = y + Y_GAP;

  // Determine which branches exist
  const sqlCount = config.sql_questions.difficulties.length;
  const pyCount = config.python_questions.difficulties.length;
  const sparkCount = config.spark_questions.difficulties.length;
  
  // Calculate active branches for dynamic positioning
  const activeBranches: Array<'sql' | 'python' | 'spark'> = [];
  if (sqlCount > 0) activeBranches.push('sql');
  if (pyCount > 0) activeBranches.push('python');
  if (sparkCount > 0) activeBranches.push('spark');
  
  // Calculate X positions dynamically based on number of active branches
  const getBranchX = (branchIndex: number): number => {
    const totalBranches = activeBranches.length;
    if (totalBranches === 1) return 0; // Center if only one branch
    if (totalBranches === 2) {
      return branchIndex === 0 ? -X_GAP / 2 : X_GAP / 2;
    }
    // 3 branches: left, center, right
    return (branchIndex - 1) * X_GAP;
  };
  
  // Vertical spacing for question rows within a branch
  const QUESTION_Y_GAP = 100; // Gap between question nodes (increased for clarity)
  
  // Place branches based on active order
  activeBranches.forEach((branch, index) => {
    const branchX = getBranchX(index);
    const isLeftMost = index === 0 && activeBranches.length > 1;
    
    // Determine fix node position (left for leftmost branch, right otherwise)
    const fixOffsetDir = isLeftMost ? -1 : 1;
    const fixX = branchX + fixOffsetDir * (FIX_OFFSET_X + 40);
    
    if (branch === 'sql') {
      // Generate node
      addNode('gen_sql', 'task', branchX, branchStartY, 'Gen SQL');
      
      // Individual question nodes
      const questionStartY = branchStartY + Y_GAP;
      config.sql_questions.difficulties.forEach((q, qIndex) => {
        const qY = questionStartY + qIndex * QUESTION_Y_GAP;
        const qNum = qIndex + 1;
        addNode(`sql_q${qNum}`, 'task', branchX, qY, `SQL Q${qNum}`, {
          difficulty: q.level,
          points: q.points,
        });
      });
      
      // Validation, check, fix nodes after all questions (no export node per branch)
      const afterQuestionsY = questionStartY + sqlCount * QUESTION_Y_GAP;
      addNode('val_sql', 'task', branchX, afterQuestionsY, 'Validate SQL');
      const checkSqlY = afterQuestionsY + Y_GAP;
      addNode('check_sql', 'decision', branchX, checkSqlY, 'Valid?');
      addNode('fix_sql', 'fix', fixX, checkSqlY + FIX_OFFSET_Y, 'Fix');
      
    } else if (branch === 'python') {
      // Generate node
      addNode('gen_py', 'task', branchX, branchStartY, 'Gen Python');
      
      // Individual question nodes
      const questionStartY = branchStartY + Y_GAP;
      config.python_questions.difficulties.forEach((q, qIndex) => {
        const qY = questionStartY + qIndex * QUESTION_Y_GAP;
        const qNum = qIndex + 1;
        addNode(`py_q${qNum}`, 'task', branchX, qY, `Python Q${qNum}`, {
          difficulty: q.level,
          points: q.points,
        });
      });
      
      // Validation, check, fix nodes after all questions (no export node per branch)
      const afterQuestionsY = questionStartY + pyCount * QUESTION_Y_GAP;
      addNode('val_py', 'task', branchX, afterQuestionsY, 'Validate Python');
      const checkPyY = afterQuestionsY + Y_GAP;
      addNode('check_py', 'decision', branchX, checkPyY, 'Valid?');
      addNode('fix_py', 'fix', fixX, checkPyY + FIX_OFFSET_Y, 'Fix');
      
    } else if (branch === 'spark') {
      // Generate node
      addNode('gen_spark', 'task', branchX, branchStartY, 'Gen Spark');
      
      // Individual question nodes
      const questionStartY = branchStartY + Y_GAP;
      config.spark_questions.difficulties.forEach((q, qIndex) => {
        const qY = questionStartY + qIndex * QUESTION_Y_GAP;
        const qNum = qIndex + 1;
        addNode(`spark_q${qNum}`, 'task', branchX, qY, `Spark Q${qNum}`, {
          difficulty: q.level,
          points: q.points,
        });
      });
      
      // Validation, check, fix nodes after all questions (no export node per branch)
      const afterQuestionsY = questionStartY + sparkCount * QUESTION_Y_GAP;
      addNode('val_spark', 'task', branchX, afterQuestionsY, 'Validate Spark');
      const checkSparkY = afterQuestionsY + Y_GAP;
      addNode('check_spark', 'decision', branchX, checkSparkY, 'Valid?');
      addNode('fix_spark', 'fix', fixX, checkSparkY + FIX_OFFSET_Y, 'Fix');
    }
  });

  // === CONSOLIDATE, EXPORT & END ===
  // Calculate the maximum Y position needed based on the branch with most questions
  // Branch height = gen node + questions + validate + check (no more per-branch export)
  const maxBranchHeight = Math.max(
    sqlCount > 0 ? Y_GAP + sqlCount * QUESTION_Y_GAP + Y_GAP : 0,
    pyCount > 0 ? Y_GAP + pyCount * QUESTION_Y_GAP + Y_GAP : 0,
    sparkCount > 0 ? Y_GAP + sparkCount * QUESTION_Y_GAP + Y_GAP : 0
  );
  const consolidateY = branchStartY + maxBranchHeight + 60;
  addNode('consolidate', 'task', 0, consolidateY, 'Consolidate');
  addNode('export_notebooks', 'task', 0, consolidateY + Y_GAP, 'Export Notebooks');
  addNode('end', 'task', 0, consolidateY + Y_GAP * 2, 'Finish');

  return nodes;
}

export function generateReactFlowEdges(config: AgentConfig): Edge[] {
  const edges: Edge[] = [];

  const edgeType = 'smoothstep';
  // Use direct color values for React Flow edges (CSS variables don't work in SVG)
  const defaultStyle = { stroke: '#64748b', strokeWidth: 2 };
  const passStyle = { stroke: '#22c55e', strokeWidth: 2 };
  const failStyle = { stroke: '#ef4444', strokeWidth: 2, strokeDasharray: '5' };
  const retryStyle = { stroke: '#f59e0b', strokeWidth: 2 };

  // Trunk
  edges.push({ id: 'e1', source: 'start', target: 'gen_dataset', type: edgeType, style: defaultStyle });
  edges.push({ id: 'e2', source: 'gen_dataset', target: 'val_dataset', type: edgeType, style: defaultStyle });
  edges.push({ id: 'e3', source: 'val_dataset', target: 'check_dataset', type: edgeType, style: defaultStyle });

  // Dataset Fix Loop
  edges.push({
    id: 'e_ds_fail',
    source: 'check_dataset',
    target: 'fix_dataset',
    sourceHandle: 'right',
    targetHandle: 't-l',
    type: edgeType,
    label: 'Fail',
    labelStyle: { fill: '#ef4444', fontWeight: 700, fontSize: 10 },
    style: failStyle,
    animated: true,
  });
  edges.push({
    id: 'e_ds_retry',
    source: 'fix_dataset',
    target: 'val_dataset',
    sourceHandle: 's-t',
    type: edgeType,
    label: 'Retry',
    labelStyle: { fill: '#f59e0b', fontWeight: 700, fontSize: 10 },
    style: retryStyle,
  });
  edges.push({
    id: 'e_ds_pass',
    source: 'check_dataset',
    target: 'fork',
    type: edgeType,
    label: 'Pass',
    labelStyle: { fill: '#22c55e', fontWeight: 700, fontSize: 10 },
    style: passStyle,
  });

  const sqlCount = config.sql_questions.difficulties.length;
  const pyCount = config.python_questions.difficulties.length;
  const sparkCount = config.spark_questions.difficulties.length;

  // Determine active branches for dynamic edge handle direction
  const activeBranches: Array<'sql' | 'python' | 'spark'> = [];
  if (sqlCount > 0) activeBranches.push('sql');
  if (pyCount > 0) activeBranches.push('python');
  if (sparkCount > 0) activeBranches.push('spark');

  // Helper to determine fail edge direction based on branch position
  const getFailHandles = (branch: 'sql' | 'python' | 'spark') => {
    const index = activeBranches.indexOf(branch);
    const isLeftMost = index === 0 && activeBranches.length > 1;
    // Left-most branch: fail goes left, others: fail goes right
    if (isLeftMost) {
      return { sourceHandle: 'left', targetHandle: 't-r' };
    }
    return { sourceHandle: 'right', targetHandle: 't-l' };
  };

  // Split edges
  if (sqlCount > 0) edges.push({ id: 'e_split_sql', source: 'fork', target: 'gen_sql', type: edgeType, style: defaultStyle });
  if (pyCount > 0) edges.push({ id: 'e_split_py', source: 'fork', target: 'gen_py', type: edgeType, style: defaultStyle });
  if (sparkCount > 0) edges.push({ id: 'e_split_spark', source: 'fork', target: 'gen_spark', type: edgeType, style: defaultStyle });

  // SQL Branch
  if (sqlCount > 0) {
    const handles = getFailHandles('sql');
    
    // gen_sql -> first question
    edges.push({ id: 'e_sql_gen_q1', source: 'gen_sql', target: 'sql_q1', type: edgeType, style: defaultStyle });
    
    // Chain question nodes
    for (let i = 1; i < sqlCount; i++) {
      edges.push({ 
        id: `e_sql_q${i}_q${i+1}`, 
        source: `sql_q${i}`, 
        target: `sql_q${i+1}`, 
        type: edgeType, 
        style: defaultStyle 
      });
    }
    
    // Last question -> validate
    edges.push({ id: 'e_sql_qlast_val', source: `sql_q${sqlCount}`, target: 'val_sql', type: edgeType, style: defaultStyle });
    
    edges.push({ id: 'e_sql_val_check', source: 'val_sql', target: 'check_sql', type: edgeType, style: defaultStyle });
    edges.push({
      id: 'e_sql_fail',
      source: 'check_sql',
      target: 'fix_sql',
      sourceHandle: handles.sourceHandle,
      targetHandle: handles.targetHandle,
      type: edgeType,
      label: 'Fail',
      labelStyle: { fill: '#ef4444', fontWeight: 700, fontSize: 10 },
      style: failStyle,
      animated: true,
    });
    edges.push({
      id: 'e_sql_retry',
      source: 'fix_sql',
      target: 'val_sql',
      sourceHandle: 's-t',
      type: edgeType,
      label: 'Retry',
      labelStyle: { fill: '#f59e0b', fontWeight: 700, fontSize: 10 },
      style: retryStyle,
    });
    // Pass goes directly to consolidate
    edges.push({
      id: 'e_sql_pass',
      source: 'check_sql',
      target: 'consolidate',
      type: edgeType,
      label: 'Pass',
      labelStyle: { fill: '#22c55e', fontWeight: 700, fontSize: 10 },
      style: passStyle,
    });
  }

  // Python Branch
  if (pyCount > 0) {
    const handles = getFailHandles('python');
    
    // gen_py -> first question
    edges.push({ id: 'e_py_gen_q1', source: 'gen_py', target: 'py_q1', type: edgeType, style: defaultStyle });
    
    // Chain question nodes
    for (let i = 1; i < pyCount; i++) {
      edges.push({ 
        id: `e_py_q${i}_q${i+1}`, 
        source: `py_q${i}`, 
        target: `py_q${i+1}`, 
        type: edgeType, 
        style: defaultStyle 
      });
    }
    
    // Last question -> validate
    edges.push({ id: 'e_py_qlast_val', source: `py_q${pyCount}`, target: 'val_py', type: edgeType, style: defaultStyle });
    
    edges.push({ id: 'e_py_val_check', source: 'val_py', target: 'check_py', type: edgeType, style: defaultStyle });
    edges.push({
      id: 'e_py_fail',
      source: 'check_py',
      target: 'fix_py',
      sourceHandle: handles.sourceHandle,
      targetHandle: handles.targetHandle,
      type: edgeType,
      label: 'Fail',
      labelStyle: { fill: '#ef4444', fontWeight: 700, fontSize: 10 },
      style: failStyle,
      animated: true,
    });
    edges.push({
      id: 'e_py_retry',
      source: 'fix_py',
      target: 'val_py',
      sourceHandle: 's-t',
      type: edgeType,
      label: 'Retry',
      labelStyle: { fill: '#f59e0b', fontWeight: 700, fontSize: 10 },
      style: retryStyle,
    });
    // Pass goes directly to consolidate
    edges.push({
      id: 'e_py_pass',
      source: 'check_py',
      target: 'consolidate',
      type: edgeType,
      label: 'Pass',
      labelStyle: { fill: '#22c55e', fontWeight: 700, fontSize: 10 },
      style: passStyle,
    });
  }

  // Spark Branch
  if (sparkCount > 0) {
    const handles = getFailHandles('spark');
    
    // gen_spark -> first question
    edges.push({ id: 'e_spark_gen_q1', source: 'gen_spark', target: 'spark_q1', type: edgeType, style: defaultStyle });
    
    // Chain question nodes
    for (let i = 1; i < sparkCount; i++) {
      edges.push({ 
        id: `e_spark_q${i}_q${i+1}`, 
        source: `spark_q${i}`, 
        target: `spark_q${i+1}`, 
        type: edgeType, 
        style: defaultStyle 
      });
    }
    
    // Last question -> validate
    edges.push({ id: 'e_spark_qlast_val', source: `spark_q${sparkCount}`, target: 'val_spark', type: edgeType, style: defaultStyle });
    
    edges.push({ id: 'e_spark_val_check', source: 'val_spark', target: 'check_spark', type: edgeType, style: defaultStyle });
    edges.push({
      id: 'e_spark_fail',
      source: 'check_spark',
      target: 'fix_spark',
      sourceHandle: handles.sourceHandle,
      targetHandle: handles.targetHandle,
      type: edgeType,
      label: 'Fail',
      labelStyle: { fill: '#ef4444', fontWeight: 700, fontSize: 10 },
      style: failStyle,
      animated: true,
    });
    edges.push({
      id: 'e_spark_retry',
      source: 'fix_spark',
      target: 'val_spark',
      sourceHandle: 's-t',
      type: edgeType,
      label: 'Retry',
      labelStyle: { fill: '#f59e0b', fontWeight: 700, fontSize: 10 },
      style: retryStyle,
    });
    // Pass goes directly to consolidate
    edges.push({
      id: 'e_spark_pass',
      source: 'check_spark',
      target: 'consolidate',
      type: edgeType,
      label: 'Pass',
      labelStyle: { fill: '#22c55e', fontWeight: 700, fontSize: 10 },
      style: passStyle,
    });
  }

  // Consolidate -> Export -> End
  edges.push({ id: 'e_consolidate_export', source: 'consolidate', target: 'export_notebooks', type: edgeType, style: defaultStyle });
  edges.push({ id: 'e_final', source: 'export_notebooks', target: 'end', type: edgeType, style: defaultStyle });

  return edges;
}

// ============================================================================
// Map SSE events to node IDs
// Maps actual streaming log node_name values to React Flow graph node IDs
// ============================================================================

// Mapping from actual streaming event node names to graph node IDs
const NODE_NAME_TO_ID: Record<string, string> = {
  // Dataset generation & validation
  generate_dataset: 'gen_dataset',
  dataset_validation: 'val_dataset',
  validate_dataset: 'val_dataset',
  check_dataset: 'check_dataset',
  fix_dataset: 'fix_dataset',
  
  // Parallel split
  parallel_split: 'fork',
  
  // SQL Branch - covers branch, generate, and validation
  run_sql_branch: 'gen_sql',
  generate_sql: 'gen_sql',
  sql_validation: 'val_sql',
  validate_sql: 'val_sql',
  condition_sql: 'check_sql',
  check_sql: 'check_sql',
  fix_sql: 'fix_sql',
  
  // Python Branch
  run_python_branch: 'gen_py',
  generate_python: 'gen_py',
  python_validation: 'val_py',
  validate_python: 'val_py',
  condition_python: 'check_py',
  check_python: 'check_py',
  fix_python: 'fix_py',
  
  // Spark Branch
  run_spark_branch: 'gen_spark',
  generate_spark: 'gen_spark',
  spark_validation: 'val_spark',
  validate_spark: 'val_spark',
  condition_spark: 'check_spark',
  check_spark: 'check_spark',
  fix_spark: 'fix_spark',
  
  // Final stages - single export_notebooks node after consolidate
  consolidate: 'consolidate',
  export_notebooks: 'export_notebooks',
};

// Reverse mapping: graph node ID to list of possible streaming node names
export const NODE_ID_TO_NAMES: Record<string, string[]> = {
  start: ['workflow_start'],
  gen_dataset: ['generate_dataset'],
  val_dataset: ['dataset_validation', 'validate_dataset'],
  check_dataset: ['check_dataset'],
  fix_dataset: ['fix_dataset'],
  fork: ['parallel_split'],
  gen_sql: ['run_sql_branch', 'generate_sql'],
  val_sql: ['sql_validation', 'validate_sql'],
  check_sql: ['condition_sql', 'check_sql'],
  fix_sql: ['fix_sql'],
  gen_py: ['run_python_branch', 'generate_python'],
  val_py: ['python_validation', 'validate_python'],
  check_py: ['condition_python', 'check_python'],
  fix_py: ['fix_python'],
  gen_spark: ['run_spark_branch', 'generate_spark'],
  val_spark: ['spark_validation', 'validate_spark'],
  check_spark: ['condition_spark', 'check_spark'],
  fix_spark: ['fix_spark'],
  consolidate: ['consolidate', 'sql', 'python', 'spark'], // section_complete events
  export_notebooks: ['export_notebooks'],
  end: ['workflow_end'],
};

export function mapEventToReactFlowNodeId(nodeName: string | null): string | null {
  if (!nodeName) return null;
  return NODE_NAME_TO_ID[nodeName] || null;
}

// ============================================================================
// Node Types (defined outside component to prevent re-creation)
// ============================================================================

// IMPORTANT: Define nodeTypes outside the component to prevent React Flow
// from re-initializing on every render, which causes the graph to disappear
const nodeTypes = {
  task: TaskNode,
  decision: DecisionNode,
  fix: FixNode,
};

// Default edge options (also defined outside for stability)
const defaultEdgeOptions = { type: 'smoothstep' as const };

// ============================================================================
// Main Component
// ============================================================================

interface ReactFlowGraphProps {
  config: AgentConfig;
  nodeStatuses: Record<string, NodeStatus>;
  selectedNodeId: string | null;
  onNodeClick: (nodeId: string) => void;
}

/**
 * Inner component that uses React Flow hooks.
 * Must be wrapped in ReactFlowProvider.
 */
function ReactFlowGraphInner({
  config,
  nodeStatuses,
  selectedNodeId,
  onNodeClick,
}: ReactFlowGraphProps) {
  const reactFlowInstance = useReactFlow();
  const hasInitialFit = useRef(false);

  const baseNodes = useMemo(() => generateReactFlowNodes(config), [config]);
  const edges = useMemo(() => generateReactFlowEdges(config), [config]);

  // Apply status updates and selection
  const nodes = useMemo(() => {
    return baseNodes.map((node) => ({
      ...node,
      selected: node.id === selectedNodeId,
      data: {
        ...node.data,
        status: nodeStatuses[node.id] || 'idle',
      },
    }));
  }, [baseNodes, nodeStatuses, selectedNodeId]);

  // Center view on initial load without forcing fit
  // This allows the graph to extend beyond the viewport and be scrollable
  useEffect(() => {
    if (nodes.length > 0 && !hasInitialFit.current) {
      // Small delay to ensure React Flow has rendered
      const timer = setTimeout(() => {
        // Use fitView with a higher maxZoom to prevent over-zooming out
        // and allow the graph to be scrollable when it's large
        reactFlowInstance.fitView({ 
          padding: 0.2,
          maxZoom: 0.85, // Don't zoom out too much, allow scrolling instead
          minZoom: 0.3,
        });
        hasInitialFit.current = true;
      }, 100);
      return () => clearTimeout(timer);
    }
  }, [nodes.length, reactFlowInstance]);

  const handleNodeClick = useCallback(
    (_: React.MouseEvent, node: Node) => {
      onNodeClick(node.id);
    },
    [onNodeClick]
  );

  const handlePaneClick = useCallback(() => {
    onNodeClick('');
  }, [onNodeClick]);

  return (
    <ReactFlow
      nodes={nodes}
      edges={edges}
      nodeTypes={nodeTypes}
      onNodeClick={handleNodeClick}
      onPaneClick={handlePaneClick}
      minZoom={0.2}
      maxZoom={1.5}
      nodesDraggable={false}
      nodesConnectable={false}
      elementsSelectable={true}
      defaultEdgeOptions={defaultEdgeOptions}
      attributionPosition="bottom-right"
      proOptions={{ hideAttribution: true }}
      panOnScroll={true}
      panOnScrollSpeed={1.5}
      zoomOnScroll={true}
    >
      <Background color="hsl(var(--muted-foreground))" gap={20} size={1} />
      <Controls className="!bg-card !border-border !text-foreground shadow-sm" showInteractive={false} />
    </ReactFlow>
  );
}

/**
 * Main ReactFlowGraph component.
 * Wraps the inner component with ReactFlowProvider for proper context.
 */
export function ReactFlowGraph(props: ReactFlowGraphProps) {
  return (
    <div className="w-full h-full bg-background/50">
      <ReactFlowProvider>
        <ReactFlowGraphInner {...props} />
      </ReactFlowProvider>

      <style>{`
        @keyframes progress {
          0% { width: 0%; }
          100% { width: 100%; }
        }
        .animate-progress {
          animation: progress 2s linear infinite;
        }
        .react-flow__attribution {
          display: none;
        }
      `}</style>
    </div>
  );
}

export default ReactFlowGraph;
