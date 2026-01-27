/**
 * Individual node component for the workflow graph.
 */

import {
  Play,
  Database,
  CheckCircle,
  CheckCircle2,
  GitBranch,
  GitMerge,
  Code,
  Zap,
  Package,
  Loader2,
  RefreshCw,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import type { GraphNode, NodeStatus } from './types';
import { getNodeStatusColors, DIFFICULTY_POINTS } from './graph-utils';

interface WorkflowNodeProps {
  node: GraphNode;
  isSelected: boolean;
  onClick: (id: string) => void;
}

const iconMap: Record<GraphNode['type'], React.ComponentType<{ size?: number; className?: string }>> = {
  start: Play,
  dataset: Database,
  validation: CheckCircle,
  split: GitBranch,
  sql: Database,
  python: Code,
  spark: Zap,
  consolidate: Package,
  end: CheckCircle2,
  condition: GitMerge,
  fix: RefreshCw,
};

const typeColors: Record<GraphNode['type'], string> = {
  start: 'text-primary',
  dataset: 'text-primary',
  validation: 'text-success',
  split: 'text-muted-foreground',
  sql: 'text-blue-500',
  python: 'text-yellow-500',
  spark: 'text-orange-500',
  consolidate: 'text-primary',
  end: 'text-success',
  condition: 'text-amber-500',
  fix: 'text-warning',
};

export function WorkflowNode({ node, isSelected, onClick }: WorkflowNodeProps) {
  const Icon = iconMap[node.type] || Database;
  const colors = getNodeStatusColors(node.status);
  const typeColor = typeColors[node.type] || 'text-muted-foreground';
  
  // Diamond shape for condition nodes
  const isCondition = node.type === 'condition';
  
  // Get points for difficulty
  const points = node.difficulty ? DIFFICULTY_POINTS[node.difficulty] : null;
  
  if (isCondition) {
    return (
      <div
        onClick={(e) => {
          e.stopPropagation();
          onClick(node.id);
        }}
        className="absolute transform -translate-x-1/2 -translate-y-1/2 cursor-pointer"
        style={{ left: node.x, top: node.y }}
      >
        <div
          className={cn(
            'w-12 h-12 rotate-45 shadow-md border-2 flex items-center justify-center',
            'transition-all duration-300 hover:scale-110 active:scale-95',
            colors.bg,
            colors.border,
            colors.ring,
            isSelected && 'ring-2 ring-primary border-primary shadow-xl scale-110 z-20'
          )}
        >
          <div className="-rotate-45">
            {node.status === 'running' ? (
              <Loader2 size={16} className={cn('animate-spin', colors.text)} />
            ) : (
              <GitMerge size={16} className={cn(node.status === 'idle' ? typeColor : colors.text)} />
            )}
          </div>
        </div>
        {/* Label below diamond */}
        <div className="absolute top-14 left-1/2 -translate-x-1/2 text-[10px] text-center whitespace-nowrap">
          <span className={cn('font-semibold', colors.text)}>{node.label}</span>
        </div>
      </div>
    );
  }
  
  return (
    <div
      onClick={(e) => {
        e.stopPropagation();
        onClick(node.id);
      }}
      className={cn(
        'absolute transform -translate-x-1/2 -translate-y-1/2',
        'px-4 py-3 rounded-xl shadow-md border-2 min-w-[140px]',
        'transition-all duration-300 flex items-center gap-3',
        'cursor-pointer hover:scale-105 active:scale-95',
        colors.bg,
        colors.border,
        colors.ring,
        isSelected && 'ring-2 ring-primary border-primary shadow-xl scale-105 z-20'
      )}
      style={{ left: node.x, top: node.y }}
    >
      <div
        className={cn(
          'p-2 rounded-lg transition-colors shrink-0',
          node.status === 'running' ? 'bg-primary/20' : 'bg-muted/50'
        )}
      >
        {node.status === 'running' ? (
          <Loader2 size={16} className={cn('animate-spin', colors.text)} />
        ) : (
          <Icon size={16} className={cn(node.status === 'idle' ? typeColor : colors.text)} />
        )}
      </div>
      
      <div className="flex flex-col min-w-0">
        <span
          className={cn(
            'text-[9px] font-bold uppercase tracking-wider opacity-70 leading-tight',
            colors.text
          )}
        >
          {node.status === 'idle' ? 'Pending' : node.status}
        </span>
        <span className={cn('font-semibold text-xs leading-tight truncate', colors.text)}>
          {node.label}
        </span>
        {node.difficulty && (
          <span className="text-[9px] text-muted-foreground flex items-center gap-1">
            <span className="capitalize">{node.difficulty}</span>
            {points && <span className="text-primary font-medium">({points}pts)</span>}
          </span>
        )}
      </div>
      
      {/* Connector dots */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 w-2 h-2 bg-muted-foreground rounded-full" />
      <div className="absolute bottom-0 left-1/2 -translate-x-1/2 translate-y-1/2 w-2 h-2 bg-muted-foreground rounded-full" />
    </div>
  );
}
