/**
 * Main workflow graph component with dynamic node generation.
 */

import { useMemo, useState } from 'react';
import { ZoomIn, ZoomOut, Maximize2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import type { AgentConfig, GraphNode, GraphEdge, NodeStatus } from './types';
import { generateGraphNodes, generateGraphEdges } from './graph-utils';
import { WorkflowNode } from './WorkflowNode';
import { WorkflowEdge } from './WorkflowEdge';

interface WorkflowGraphProps {
  config: AgentConfig;
  nodeStatuses?: Record<string, NodeStatus>;
  selectedNodeId: string | null;
  onNodeClick: (id: string) => void;
  className?: string;
}

export function WorkflowGraph({
  config,
  nodeStatuses = {},
  selectedNodeId,
  onNodeClick,
  className,
}: WorkflowGraphProps) {
  const [scale, setScale] = useState(0.9);
  
  // Generate nodes and edges based on config
  const { nodes, edges, graphHeight } = useMemo(() => {
    const generatedNodes = generateGraphNodes(config);
    const generatedEdges = generateGraphEdges(generatedNodes, config);
    
    // Calculate graph dimensions
    const maxY = Math.max(...generatedNodes.map(n => n.y));
    const height = maxY + 100;
    
    // Apply node statuses
    const nodesWithStatus = generatedNodes.map(node => ({
      ...node,
      status: nodeStatuses[node.id] || node.status,
    }));
    
    return {
      nodes: nodesWithStatus,
      edges: generatedEdges,
      graphHeight: height,
    };
  }, [config, nodeStatuses]);
  
  const handleZoomIn = () => setScale(s => Math.min(s + 0.1, 1.5));
  const handleZoomOut = () => setScale(s => Math.max(s - 0.1, 0.5));
  const handleResetZoom = () => setScale(0.9);
  
  return (
    <div
      className={cn(
        'w-full h-full overflow-auto bg-muted/30 relative',
        className
      )}
      onClick={() => onNodeClick('')}
    >
      <div
        className="relative mx-auto mt-8 origin-top"
        style={{
          transform: `scale(${scale})`,
          minWidth: '800px',
          minHeight: `${graphHeight}px`,
        }}
      >
        {/* SVG Layer for Edges */}
        <svg
          className="absolute top-0 left-0 w-full h-full pointer-events-none z-0"
          style={{ minHeight: `${graphHeight}px` }}
        >
          {edges.map(edge => {
            const source = nodes.find(n => n.id === edge.source);
            const target = nodes.find(n => n.id === edge.target);
            return (
              <WorkflowEdge
                key={edge.id}
                edge={edge}
                sourceNode={source}
                targetNode={target}
              />
            );
          })}
        </svg>
        
        {/* HTML Layer for Nodes */}
        {nodes.map(node => (
          <WorkflowNode
            key={node.id}
            node={node}
            isSelected={selectedNodeId === node.id}
            onClick={onNodeClick}
          />
        ))}
      </div>
      
      {/* Zoom Controls */}
      <div className="absolute bottom-6 left-6 bg-card p-1 rounded-lg border shadow-sm flex gap-1">
        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8"
          onClick={handleZoomIn}
        >
          <ZoomIn size={16} />
        </Button>
        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8"
          onClick={handleZoomOut}
        >
          <ZoomOut size={16} />
        </Button>
        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8"
          onClick={handleResetZoom}
        >
          <Maximize2 size={16} />
        </Button>
      </div>
      
      {/* Info tooltip */}
      {!selectedNodeId && (
        <div className="absolute top-4 left-1/2 -translate-x-1/2 bg-card/80 backdrop-blur px-4 py-2 rounded-full border text-xs text-muted-foreground shadow-sm pointer-events-none">
          Select a node to view detailed logs
        </div>
      )}
    </div>
  );
}

export default WorkflowGraph;
