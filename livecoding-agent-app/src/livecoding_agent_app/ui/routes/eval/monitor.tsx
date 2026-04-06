import { useState, useCallback, useRef, useMemo } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Activity, StopCircle, Home, GripVertical, ClipboardCheck, PlayCircle, CheckCircle2, History } from 'lucide-react';
import { toast } from 'sonner';

import { AppLayout } from '@/components/layout';
import { EvalReactFlowGraph } from '@/components/eval-workflow';
import { LogPanel } from '@/components/workflow';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { useEvaluation } from '@/context/EvaluationContext';
import { getEvalNodeLabel } from '@/components/eval-workflow';

export default function EvalMonitorPage() {
  const navigate = useNavigate();
  const {
    isEvaluating,
    nodeStatuses,
    error,
    stopEvaluation,
    clearEvaluation,
    getNodeLogs,
  } = useEvaluation();

  const [selectedNodeId, setSelectedNodeId] = useState<string>('');
  const [logPanelWidth, setLogPanelWidth] = useState(400);
  const isResizingRef = useRef(false);

  const hasRunData = Object.keys(nodeStatuses).length > 0;

  const handleNodeClick = useCallback((nodeId: string) => {
    setSelectedNodeId(nodeId);
  }, []);

  const handleCancel = useCallback(async () => {
    try {
      await stopEvaluation();
      toast.info('Evaluation cancelled');
    } catch {
      toast.error('Failed to cancel evaluation');
    }
  }, [stopEvaluation]);

  const handleNewEvaluation = useCallback(() => {
    clearEvaluation();
    navigate('/eval');
  }, [clearEvaluation, navigate]);

  const handleResizeStart = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    isResizingRef.current = true;

    const startX = e.clientX;
    const startWidth = logPanelWidth;

    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizingRef.current) return;
      const delta = startX - e.clientX;
      const newWidth = Math.max(300, Math.min(800, startWidth + delta));
      setLogPanelWidth(newWidth);
    };

    const handleMouseUp = () => {
      isResizingRef.current = false;
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };

    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  }, [logPanelWidth]);

  const selectedLogs = selectedNodeId ? getNodeLogs(selectedNodeId) : [];

  const forkSubtitle = useMemo(() => {
    const forkLogs = getNodeLogs('fork');
    for (const log of forkLogs) {
      if (log.metadata?.llm_endpoint) {
        return String(log.metadata.llm_endpoint);
      }
    }
    return undefined;
  }, [getNodeLogs]);

  return (
    <AppLayout
      title="Evaluation Monitor"
      icon={<Activity size={20} />}
      isRunning={isEvaluating}
      actions={
        <div className="flex items-center gap-2">
          {isEvaluating ? (
            <>
              <Badge variant="info" className="animate-pulse">Running</Badge>
              <Button variant="destructive" size="sm" onClick={handleCancel} className="gap-1">
                <StopCircle size={14} />
                Cancel
              </Button>
            </>
          ) : (
            <Button variant="outline" size="sm" onClick={handleNewEvaluation} className="gap-1">
              <Home size={14} />
              New Evaluation
            </Button>
          )}
        </div>
      }
    >
      {!hasRunData ? (
        <div className="h-full flex items-center justify-center">
          <div className="text-center max-w-md space-y-6">
            <div className="mx-auto w-20 h-20 rounded-2xl bg-muted/60 border-2 border-dashed border-border flex items-center justify-center">
              <ClipboardCheck size={36} className="text-muted-foreground" />
            </div>
            <div className="space-y-2">
              <h2 className="text-xl font-semibold text-foreground">No Evaluation Running</h2>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Start an evaluation from the configuration page to see the workflow graph and live logs here.
              </p>
            </div>
            <Button
              variant="default"
              size="lg"
              onClick={() => navigate('/eval')}
              className="gap-2"
            >
              <PlayCircle size={18} />
              Start Evaluation
            </Button>
          </div>
        </div>
      ) : (
        <div className="h-full flex">
          {/* Graph */}
          <div className="flex-1 h-full relative">
            <EvalReactFlowGraph
              nodeStatuses={nodeStatuses}
              onNodeClick={handleNodeClick}
              forkSubtitle={forkSubtitle}
            />

            {!isEvaluating && !error && nodeStatuses['end'] === 'success' && (
              <div className="absolute bottom-4 left-4 right-4 bg-success/10 border border-success rounded-lg p-4 flex items-center justify-between">
                <div className="flex items-center gap-3 text-success">
                  <CheckCircle2 size={20} />
                  <span className="font-medium text-sm">Evaluation completed successfully.</span>
                </div>
                <Link
                  to="/eval/history"
                  className="flex items-center gap-1.5 text-sm font-medium text-success hover:underline"
                >
                  <History size={14} />
                  Check results in history
                </Link>
              </div>
            )}

            {error && (
              <div className="absolute bottom-4 left-4 right-4 bg-destructive/10 border border-destructive rounded-lg p-3 text-destructive text-sm">
                <strong>Error:</strong> {error}
              </div>
            )}
          </div>

          {/* Resize Handle + Log Panel */}
          {selectedNodeId && (
            <>
              <div
                className="w-1.5 cursor-col-resize bg-border hover:bg-primary/50 transition-colors flex items-center justify-center group"
                onMouseDown={handleResizeStart}
              >
                <GripVertical size={12} className="text-muted-foreground group-hover:text-primary" />
              </div>

              <div style={{ width: logPanelWidth }} className="h-full border-l border-border shrink-0">
                <LogPanel
                  title="Live Eval Agent Logs"
                  nodeId={selectedNodeId}
                  nodeLabel={getEvalNodeLabel(selectedNodeId)}
                  nodeStatus={nodeStatuses[selectedNodeId] || 'idle'}
                  logs={selectedLogs}
                  onClose={() => setSelectedNodeId('')}
                />
              </div>
            </>
          )}
        </div>
      )}
    </AppLayout>
  );
}
