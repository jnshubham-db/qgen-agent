/**
 * Edge component for connecting workflow nodes.
 */

import type { GraphNode, GraphEdge } from './types';

interface WorkflowEdgeProps {
  edge: GraphEdge;
  sourceNode?: GraphNode;
  targetNode?: GraphNode;
}

export function WorkflowEdge({ edge, sourceNode, targetNode }: WorkflowEdgeProps) {
  if (!sourceNode || !targetNode) return null;
  
  const startX = sourceNode.x;
  const startY = sourceNode.y + 28; // Bottom of source
  const endX = targetNode.x;
  const endY = targetNode.y - 28; // Top of target
  
  // Determine if this is a curved horizontal edge (for fix loops)
  const isSideConnection = Math.abs(startX - endX) > 100 && Math.abs(startY - endY) < 50;
  const isRetryLoop = edge.type === 'retry';
  
  let pathData: string;
  
  if (isRetryLoop) {
    // Curved loop back to validate node
    const controlOffset = 60;
    pathData = `M ${startX} ${startY} C ${startX + controlOffset} ${startY + controlOffset}, ${endX + controlOffset} ${endY + controlOffset}, ${endX} ${endY}`;
  } else if (isSideConnection) {
    // Horizontal connection with curve
    const midX = (startX + endX) / 2;
    pathData = `M ${startX} ${startY} C ${midX} ${startY}, ${midX} ${endY}, ${endX} ${endY}`;
  } else {
    // Standard vertical bezier curve
    const midY = (startY + endY) / 2;
    pathData = `M ${startX} ${startY} C ${startX} ${midY}, ${endX} ${midY}, ${endX} ${endY}`;
  }
  
  // Determine edge state based on node statuses
  const isActive = sourceNode.status === 'success' || sourceNode.status === 'running';
  const isDone = sourceNode.status === 'success' && 
    (targetNode.status === 'running' || targetNode.status === 'success');
  
  // Edge styling based on type and state
  let strokeColor = 'var(--muted)';
  let strokeWidth = 2;
  let strokeDasharray = '';
  let markerEnd = '';
  
  if (edge.type === 'fail') {
    strokeColor = 'var(--destructive)';
    strokeDasharray = '4,4';
    strokeWidth = 1.5;
  } else if (edge.type === 'retry') {
    strokeColor = 'var(--warning)';
    strokeDasharray = '4,4';
    strokeWidth = 1.5;
  } else if (isDone) {
    strokeColor = 'var(--success)';
  } else if (isActive) {
    strokeColor = 'var(--primary)';
    strokeDasharray = '6,3';
  }
  
  return (
    <g>
      <path
        d={pathData}
        stroke={strokeColor}
        strokeWidth={strokeWidth}
        fill="none"
        className="transition-all duration-500"
        strokeDasharray={strokeDasharray}
        markerEnd={markerEnd}
      />
      {/* Arrow head for fail/retry edges */}
      {(edge.type === 'fail' || edge.type === 'retry') && (
        <circle
          cx={endX}
          cy={endY - 4}
          r={3}
          fill={strokeColor}
        />
      )}
    </g>
  );
}
