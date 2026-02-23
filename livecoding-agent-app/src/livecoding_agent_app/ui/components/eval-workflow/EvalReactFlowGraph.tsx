/**
 * React Flow based evaluation workflow graph visualization.
 *
 * Each evaluation section (SQL, Python, Spark) is expanded into:
 *   Evaluate -> Judge (diamond) -> [Pass -> Join] or [Retry -> Evaluate]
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
  Play,
  Upload,
  Map,
  BookOpen,
  GitBranch,
  GitMerge,
  Database,
  Code,
  Zap,
  FileText,
  Calculator,
  CheckCircle2,
  Scale,
  RefreshCw,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import type { NodeStatus } from '@/components/workflow/types';

// ============================================================================
// Custom Node Components
// ============================================================================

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
        'relative px-4 py-3 rounded-xl shadow-md border-2 min-w-[140px] transition-all duration-300 flex items-center gap-3 overflow-hidden',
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
        {data.subtitle && (
          <span className="text-[9px] opacity-70">{data.subtitle}</span>
        )}
      </div>

      {data.status === 'running' && (
        <div className="absolute bottom-0 left-0 h-1 bg-primary/20 w-full">
          <div className="h-full bg-primary animate-progress origin-left"></div>
        </div>
      )}

      <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-3 !h-3" />
    </div>
  );
});
TaskNode.displayName = 'EvalTaskNode';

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

      <div className="absolute top-full mt-2 w-24 text-center pointer-events-none">
        <span className="text-[10px] font-bold text-muted-foreground bg-card/90 px-2 py-0.5 rounded shadow-sm border border-border">
          {data.label}
        </span>
      </div>

      <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-2 !h-2 !-mb-2" />
      <Handle type="source" position={Position.Left} id="left" className="!bg-muted-foreground !w-2 !h-2 !-ml-2" />
      <Handle type="source" position={Position.Right} id="right" className="!bg-muted-foreground !w-2 !h-2 !-mr-2" />
    </div>
  );
});
DecisionNode.displayName = 'EvalDecisionNode';

const RetryNode = memo(({ data, selected }: NodeProps) => {
  const statusColors: Record<string, string> = {
    idle: 'bg-card border-border text-muted-foreground',
    running: 'bg-warning/10 border-warning text-warning',
    success: 'bg-success/10 border-success text-success',
    error: 'bg-destructive/10 border-destructive text-destructive',
    retrying: 'bg-warning/10 border-warning text-warning',
  };

  const Icon = data.icon || RefreshCw;

  return (
    <div
      className={cn(
        'relative w-10 h-10 rounded-lg border-2 shadow-sm transition-all duration-300 flex items-center justify-center',
        statusColors[data.status] || statusColors.idle,
        selected && 'ring-2 ring-primary border-primary shadow-md scale-110'
      )}
    >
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
RetryNode.displayName = 'EvalRetryNode';

const ForkNode = memo(({ data, selected }: NodeProps) => {
  const statusColors: Record<string, string> = {
    idle: 'bg-card border-border text-muted-foreground',
    running: 'bg-primary/10 border-primary text-primary',
    success: 'bg-success/10 border-success text-success',
    error: 'bg-destructive/10 border-destructive text-destructive',
  };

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
          <GitBranch size={18} />
        )}
      </div>
      <div className="absolute top-full mt-2 w-max text-center pointer-events-none flex flex-col items-center gap-0.5">
        <span className="text-[10px] font-bold text-muted-foreground bg-card/90 px-2 py-0.5 rounded shadow-sm border border-border">
          {data.label}
        </span>
        {data.subtitle && (
          <span className="text-[9px] text-muted-foreground/70 bg-card/80 px-1.5 py-0.5 rounded border border-border/50 max-w-[200px] truncate">
            {data.subtitle}
          </span>
        )}
      </div>
      <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-2 !h-2 !-mb-2" />
    </div>
  );
});
ForkNode.displayName = 'EvalForkNode';

const StartEndNode = memo(({ data, selected }: NodeProps) => {
  const isStart = data.nodeType === 'start';
  const statusColors: Record<string, string> = {
    idle: 'bg-card border-border text-muted-foreground',
    running: 'bg-primary/10 border-primary text-primary',
    success: 'bg-success/10 border-success text-success',
    error: 'bg-destructive/10 border-destructive text-destructive',
  };

  const Icon = isStart ? Play : CheckCircle2;

  return (
    <div
      className={cn(
        'relative px-5 py-3 rounded-full shadow-md border-2 min-w-[100px] flex items-center justify-center gap-2 transition-all duration-300',
        statusColors[data.status] || statusColors.idle,
        selected && 'ring-2 ring-primary border-primary shadow-xl'
      )}
    >
      {!isStart && <Handle type="target" position={Position.Top} className="!bg-muted-foreground !w-3 !h-3" />}
      <Icon size={16} />
      <span className="font-semibold text-sm">{data.label}</span>
      {isStart && <Handle type="source" position={Position.Bottom} className="!bg-muted-foreground !w-3 !h-3" />}
    </div>
  );
});
StartEndNode.displayName = 'EvalStartEndNode';

// ============================================================================
// Node Types
// ============================================================================

const nodeTypes = {
  task: TaskNode,
  decision: DecisionNode,
  retry: RetryNode,
  fork: ForkNode,
  startEnd: StartEndNode,
};

const EVAL_ICON_MAP: Record<string, React.ComponentType<{ size?: number }>> = {
  start: Play,
  upload_dbc: Upload,
  map_notebooks: Map,
  read_notebooks: BookOpen,
  fork: GitBranch,
  join: GitBranch,
  summarize: FileText,
  calculate_score: Calculator,
  end: CheckCircle2,
};

const SECTION_ICONS: Record<string, React.ComponentType<{ size?: number }>> = {
  sql: Database,
  python: Code,
  spark: Zap,
};

// ============================================================================
// Graph Layout Constants
// ============================================================================

const Y_GAP = 120;
const BRANCH_X_GAP = 340;
const JUDGE_Y_OFFSET = Y_GAP;
const RETRY_X_OFFSET = 140;
const RETRY_Y_OFFSET = -40;

// ============================================================================
// Graph Generation
// ============================================================================

function generateNodes(nodeStatuses: Record<string, NodeStatus>, forkSubtitle?: string): Node[] {
  const centerX = 500;
  let y = 50;
  const nodes: Node[] = [];

  const addNode = (id: string, label: string, nodeType: string, rfType: string, x: number = centerX, icon?: React.ComponentType<{ size?: number }>) => {
    nodes.push({
      id,
      position: { x: x - 80, y },
      data: {
        label,
        status: nodeStatuses[id] || 'idle',
        nodeType,
        icon: icon || EVAL_ICON_MAP[id],
      },
      type: rfType,
    });
    y += Y_GAP;
  };

  // Preparation phase
  addNode('start', 'Start', 'start', 'startEnd');
  addNode('upload_dbc', 'Upload DBC', 'task', 'task');
  addNode('map_notebooks', 'Map Notebooks', 'task', 'task');
  addNode('read_notebooks', 'Read Notebooks', 'task', 'task');

  // Fork
  nodes.push({
    id: 'fork',
    position: { x: centerX - 28, y },
    data: { label: 'Fork', status: nodeStatuses['fork'] || 'idle', icon: GitBranch, subtitle: forkSubtitle },
    type: 'fork',
  });
  y += Y_GAP + 30;

  // Parallel evaluation branches: each has Evaluate -> Judge -> (Retry)
  const sections = ['sql', 'python', 'spark'];
  const branchXs = [centerX - BRANCH_X_GAP, centerX, centerX + BRANCH_X_GAP];

  const evalY = y;

  sections.forEach((section, idx) => {
    const sectionLabel = section.charAt(0).toUpperCase() + section.slice(1);
    const x = branchXs[idx];
    const evalId = `eval_${section}`;
    const judgeId = `judge_${section}`;
    const retryId = `retry_${section}`;
    const sectionIcon = SECTION_ICONS[section] || HelpCircle;

    // Evaluate node
    nodes.push({
      id: evalId,
      position: { x: x - 80, y: evalY },
      data: {
        label: `Evaluate ${sectionLabel}`,
        status: nodeStatuses[evalId] || 'idle',
        icon: sectionIcon,
      },
      type: 'task',
    });

    // Judge node (diamond)
    nodes.push({
      id: judgeId,
      position: { x: x - 28, y: evalY + JUDGE_Y_OFFSET },
      data: {
        label: `Judge`,
        status: nodeStatuses[judgeId] || nodeStatuses[evalId] || 'idle',
        icon: Scale,
      },
      type: 'decision',
    });

    // Retry node (small, to the right of judge)
    const isLeft = idx === 0;
    const retryX = isLeft ? x - RETRY_X_OFFSET : x + RETRY_X_OFFSET;
    nodes.push({
      id: retryId,
      position: { x: retryX - 20, y: evalY + JUDGE_Y_OFFSET + RETRY_Y_OFFSET },
      data: {
        label: 'Retry',
        status: nodeStatuses[retryId] || 'idle',
        icon: RefreshCw,
      },
      type: 'retry',
    });
  });

  // Join node
  y = evalY + JUDGE_Y_OFFSET + Y_GAP + 30;
  nodes.push({
    id: 'join',
    position: { x: centerX - 28, y },
    data: {
      label: 'Join',
      status: (() => {
        const joinStatus = nodeStatuses['join'];
        if (joinStatus) return joinStatus;
        if (nodeStatuses['summarize'] === 'running' || nodeStatuses['summarize'] === 'success') return 'success';
        return 'idle';
      })(),
      icon: GitBranch,
    },
    type: 'fork',
  });
  y += Y_GAP + 20;

  addNode('summarize', 'Summarize', 'task', 'task');
  addNode('calculate_score', 'Calculate Score', 'task', 'task');
  addNode('end', 'Finish', 'end', 'startEnd');

  return nodes;
}

function generateEdges(nodeStatuses: Record<string, NodeStatus>): Edge[] {
  const edgeType = 'smoothstep';
  const defaultStyle = { stroke: '#64748b', strokeWidth: 2 };
  const passStyle = { stroke: '#22c55e', strokeWidth: 2 };
  const failStyle = { stroke: '#ef4444', strokeWidth: 2, strokeDasharray: '5,5' };
  const retryStyle = { stroke: '#f59e0b', strokeWidth: 2, strokeDasharray: '5,5' };

  const edges: Edge[] = [];

  function getEdgeStyle(sourceId: string, targetId: string) {
    const sourceStatus = nodeStatuses[sourceId];
    const targetStatus = nodeStatuses[targetId];
    const isActive = sourceStatus === 'running' || targetStatus === 'running';
    const isDone = sourceStatus === 'success' && (targetStatus === 'success' || targetStatus === 'running');
    return {
      strokeWidth: 2,
      stroke: isDone ? '#22c55e' : isActive ? '#f59e0b' : '#64748b',
    };
  }

  // Preparation chain
  const prepChain = [
    ['start', 'upload_dbc'],
    ['upload_dbc', 'map_notebooks'],
    ['map_notebooks', 'read_notebooks'],
    ['read_notebooks', 'fork'],
  ];
  prepChain.forEach(([src, tgt]) => {
    edges.push({
      id: `e_${src}_${tgt}`,
      source: src,
      target: tgt,
      type: edgeType,
      style: getEdgeStyle(src, tgt),
      animated: nodeStatuses[src] === 'running' || nodeStatuses[tgt] === 'running',
    });
  });

  // Per-section: fork -> evaluate -> judge -> pass to join, retry loop
  const sections = ['sql', 'python', 'spark'];
  sections.forEach((section, idx) => {
    const evalId = `eval_${section}`;
    const judgeId = `judge_${section}`;
    const retryId = `retry_${section}`;
    const isLeft = idx === 0;

    // Fork -> Evaluate
    edges.push({
      id: `e_fork_${section}`,
      source: 'fork',
      target: evalId,
      type: edgeType,
      style: getEdgeStyle('fork', evalId),
      animated: nodeStatuses['fork'] === 'running' || nodeStatuses[evalId] === 'running',
    });

    // Evaluate -> Judge
    edges.push({
      id: `e_eval_judge_${section}`,
      source: evalId,
      target: judgeId,
      type: edgeType,
      style: getEdgeStyle(evalId, judgeId),
      animated: nodeStatuses[evalId] === 'running',
    });

    // Judge -> Join (Pass)
    edges.push({
      id: `e_judge_pass_${section}`,
      source: judgeId,
      target: 'join',
      type: edgeType,
      label: 'Pass',
      labelStyle: { fill: '#22c55e', fontWeight: 700, fontSize: 10 },
      style: nodeStatuses[judgeId] === 'success' ? passStyle : defaultStyle,
    });

    // Judge -> Retry (Fail) - goes to side
    const failHandle = isLeft ? 'left' : 'right';
    const retryTargetHandle = isLeft ? 't-r' : 't-l';
    edges.push({
      id: `e_judge_fail_${section}`,
      source: judgeId,
      sourceHandle: failHandle,
      target: retryId,
      targetHandle: retryTargetHandle,
      type: edgeType,
      label: 'Fail',
      labelStyle: { fill: '#ef4444', fontWeight: 700, fontSize: 10 },
      style: nodeStatuses[judgeId] === 'retrying' ? { ...failStyle, stroke: '#ef4444' } : failStyle,
      animated: nodeStatuses[judgeId] === 'retrying',
    });

    // Retry -> Evaluate (loop back)
    edges.push({
      id: `e_retry_eval_${section}`,
      source: retryId,
      sourceHandle: 's-t',
      target: evalId,
      type: edgeType,
      label: 'Retry',
      labelStyle: { fill: '#f59e0b', fontWeight: 700, fontSize: 10 },
      style: nodeStatuses[retryId] === 'running' ? { ...retryStyle, stroke: '#f59e0b' } : retryStyle,
      animated: nodeStatuses[retryId] === 'running',
    });
  });

  // Post-evaluation chain
  const postChain = [
    ['join', 'summarize'],
    ['summarize', 'calculate_score'],
    ['calculate_score', 'end'],
  ];
  postChain.forEach(([src, tgt]) => {
    edges.push({
      id: `e_${src}_${tgt}`,
      source: src,
      target: tgt,
      type: edgeType,
      style: getEdgeStyle(src, tgt),
      animated: nodeStatuses[src] === 'running' || nodeStatuses[tgt] === 'running',
    });
  });

  return edges;
}

// ============================================================================
// Component
// ============================================================================

interface EvalReactFlowGraphProps {
  nodeStatuses: Record<string, NodeStatus>;
  onNodeClick: (nodeId: string) => void;
  forkSubtitle?: string;
}

function EvalReactFlowGraphInner({ nodeStatuses, onNodeClick, forkSubtitle }: EvalReactFlowGraphProps) {
  const reactFlowInstance = useReactFlow();
  const hasInitialFit = useRef(false);

  const nodes = useMemo(() => generateNodes(nodeStatuses, forkSubtitle), [nodeStatuses, forkSubtitle]);
  const edges = useMemo(() => generateEdges(nodeStatuses), [nodeStatuses]);

  useEffect(() => {
    if (reactFlowInstance && nodes.length > 0 && !hasInitialFit.current) {
      const timer = setTimeout(() => {
        reactFlowInstance.fitView({ padding: 0.12, duration: 400 });
        hasInitialFit.current = true;
      }, 100);
      return () => clearTimeout(timer);
    }
  }, [nodes.length, reactFlowInstance]);

  const handleNodeClick = useCallback((_: React.MouseEvent, node: Node) => onNodeClick(node.id), [onNodeClick]);
  const handlePaneClick = useCallback(() => onNodeClick(''), [onNodeClick]);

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
      defaultEdgeOptions={{ style: { strokeWidth: 2, stroke: '#64748b' }, type: 'smoothstep' }}
      attributionPosition="bottom-right"
      proOptions={{ hideAttribution: true }}
      panOnScroll={true}
      zoomOnScroll={true}
    >
      <Background color="hsl(var(--muted-foreground))" gap={20} size={1} />
      <Controls className="!bg-card !border-border !text-foreground shadow-sm" showInteractive={false} />
    </ReactFlow>
  );
}

export function EvalReactFlowGraph(props: EvalReactFlowGraphProps) {
  return (
    <div className="w-full h-full bg-background/50">
      <ReactFlowProvider>
        <EvalReactFlowGraphInner {...props} />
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

export default EvalReactFlowGraph;
