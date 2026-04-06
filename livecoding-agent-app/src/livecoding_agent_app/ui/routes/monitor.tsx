import { useState, useCallback, useRef, useEffect } from "react";
import { useNavigate, Link } from "react-router-dom";
import { Activity, StopCircle, Home, Download, FolderOpen, ExternalLink, GripVertical, CheckCircle2, History } from "lucide-react";
import { toast } from "sonner";

import { AppLayout } from "@/components/layout";
import { ReactFlowGraph, LogPanel } from "@/components/workflow";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useGeneration } from "@/context/GenerationContext";
import { getNodeLabel } from "@/lib/utils";

export default function MonitorPage() {
  const navigate = useNavigate();
  const {
    isGenerating,
    config,
    events,
    nodeStatuses,
    notebooks,
    error,
    stopGeneration,
    clearGeneration,
    getNodeLogs,
  } = useGeneration();

  const [selectedNodeId, setSelectedNodeId] = useState<string | null>("start");
  
  // Resizable panel state
  const [panelWidth, setPanelWidth] = useState(450);
  const isResizing = useRef(false);
  const minPanelWidth = 350;
  const maxPanelWidth = 800;

  // Handle mouse down on resize handle
  const handleResizeStart = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    isResizing.current = true;
    document.body.style.cursor = 'col-resize';
    document.body.style.userSelect = 'none';
  }, []);

  // Handle mouse move for resizing
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizing.current) return;
      
      // Calculate new width based on mouse position from right edge
      const newWidth = window.innerWidth - e.clientX;
      setPanelWidth(Math.min(maxPanelWidth, Math.max(minPanelWidth, newWidth)));
    };

    const handleMouseUp = () => {
      if (isResizing.current) {
        isResizing.current = false;
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
      }
    };

    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
  }, []);

  // Get the label for the selected node
  const selectedNodeLabel = selectedNodeId ? getNodeLabel(selectedNodeId) : '';
  
  // Get the status for the selected node
  const selectedNodeStatus = selectedNodeId ? (nodeStatuses[selectedNodeId] || 'idle') : 'idle';
  
  // Get the pre-filtered logs for the selected node
  const selectedNodeLogs = selectedNodeId ? getNodeLogs(selectedNodeId) : [];

  const isComplete = nodeStatuses['end'] === 'success';
  const isCancelled = error === 'Execution cancelled by user';
  const isFailed = (nodeStatuses['end'] === 'error' || error !== null) && !isCancelled;

  const handleStopGeneration = async () => {
    await stopGeneration();
    toast.warning("Generation cancelled");
  };

  const handleNewGeneration = () => {
    clearGeneration();
    navigate("/");
  };

  if (!config && !isGenerating && events.length === 0) {
    return (
      <AppLayout
        title="Monitor"
        icon={<Activity size={20} />}
        isRunning={isGenerating}
      >
        <div className="h-full flex items-center justify-center">
          <Card className="max-w-md">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Activity size={24} className="text-muted-foreground" />
                No Active Process
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-muted-foreground mb-4">
                There is no generation process running. Start a new generation from the Homepage.
              </p>
              <Button onClick={() => navigate("/")}>
                <Home size={16} className="mr-2" />
                Go to Homepage
              </Button>
            </CardContent>
          </Card>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout
      title="Monitor"
      icon={<Activity size={20} />}
      isRunning={isGenerating}
      actions={
        <div className="flex items-center gap-2">
          {isGenerating ? (
            <>
              <Badge variant="info" className="animate-pulse">
                Running...
              </Badge>
              <Button variant="destructive" size="sm" onClick={handleStopGeneration}>
                <StopCircle size={16} className="mr-2" />
                Cancel
              </Button>
            </>
          ) : isComplete ? (
            <>
              <Badge variant="success">Completed</Badge>
              <Button variant="outline" size="sm" onClick={handleNewGeneration}>
                <Home size={16} className="mr-2" />
                New Generation
              </Button>
            </>
          ) : isCancelled ? (
            <>
              <Badge variant="warning">Cancelled</Badge>
              <Button variant="outline" size="sm" onClick={handleNewGeneration}>
                <Home size={16} className="mr-2" />
                New Generation
              </Button>
            </>
          ) : isFailed ? (
            <>
              <Badge variant="destructive">Failed</Badge>
              <Button variant="outline" size="sm" onClick={handleNewGeneration}>
                <Home size={16} className="mr-2" />
                Try Again
              </Button>
            </>
          ) : null}
        </div>
      }
    >
      <div className="h-full flex">
        {/* Main graph area - takes full width, log panel overlays from right */}
        <div className="flex-1 relative">
          {config && (
            <ReactFlowGraph
              config={config}
              nodeStatuses={nodeStatuses}
              selectedNodeId={selectedNodeId}
              onNodeClick={(id) => setSelectedNodeId(id || null)}
            />
          )}

          {isComplete && !isGenerating && (
            <div className="absolute bottom-4 left-4 right-4 bg-success/10 border border-success rounded-lg p-4 flex items-center justify-between z-10">
              <div className="flex items-center gap-3 text-success">
                <CheckCircle2 size={20} />
                <span className="font-medium text-sm">Generation completed successfully.</span>
              </div>
              <Link
                to="/history"
                className="flex items-center gap-1.5 text-sm font-medium text-success hover:underline"
              >
                <History size={14} />
                Check results in history
              </Link>
            </div>
          )}

          {error && !isCancelled && (
            <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-destructive/90 text-destructive-foreground px-4 py-2 rounded-lg shadow-lg max-w-md text-center">
              Error: {error}
            </div>
          )}
          
          {isCancelled && (
            <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-warning/90 text-warning-foreground px-4 py-2 rounded-lg shadow-lg max-w-md text-center">
              Generation was cancelled
            </div>
          )}

          {/* Info overlay when no node selected and notebooks available */}
          {!selectedNodeId && notebooks.length > 0 && (
            <div className="absolute top-4 left-4 z-10">
              <Card className="max-w-xs shadow-lg">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm flex items-center gap-2">
                    <Download size={16} />
                    Generated Notebooks ({notebooks.length})
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 max-h-[200px] overflow-auto">
                  {notebooks.slice(0, 5).map((nb, idx) => (
                    <div
                      key={idx}
                      className={`flex items-center justify-between p-2 bg-muted/50 rounded text-sm ${
                        nb.workspace_url ? 'cursor-pointer hover:bg-muted transition-colors' : ''
                      }`}
                      onClick={() => {
                        if (nb.workspace_url) {
                          window.open(nb.workspace_url, '_blank');
                        }
                      }}
                    >
                      <div className="flex items-center gap-2 truncate flex-1">
                        {nb.workspace_url && <ExternalLink size={12} className="shrink-0 text-primary" />}
                        <span className="truncate text-xs">{nb.filename}</span>
                      </div>
                      {nb.is_solution && (
                        <Badge variant="outline" className="ml-2 text-[10px] shrink-0">
                          Solution
                        </Badge>
                      )}
                    </div>
                  ))}
                  {notebooks.length > 5 && (
                    <div className="text-xs text-muted-foreground text-center">
                      +{notebooks.length - 5} more...
                    </div>
                  )}

                  {(() => {
                    // Derive folder URL from a notebook's workspace_url
                    // Format: https://host/#workspace/path/to/notebook -> https://host/#workspace/path/to/folder
                    const notebookWithUrl = notebooks.find(nb => nb.workspace_url);
                    if (notebookWithUrl?.workspace_url) {
                      // Get folder URL by removing the filename from the path
                      const url = notebookWithUrl.workspace_url;
                      const folderUrl = url.substring(0, url.lastIndexOf('/'));
                      return (
                        <Button
                          variant="outline"
                          size="sm"
                          className="w-full mt-2"
                          onClick={() => window.open(folderUrl, '_blank')}
                        >
                          <FolderOpen size={14} className="mr-2" />
                          Open Folder
                          <ExternalLink size={12} className="ml-2" />
                        </Button>
                      );
                    }
                    return null;
                  })()}
                </CardContent>
              </Card>
            </div>
          )}
        </div>

        {/* Log panel - slides in from right when a node is selected, horizontally resizable */}
        {selectedNodeId && (
          <div 
            className="border-l flex flex-col overflow-hidden relative"
            style={{ width: `${panelWidth}px`, minWidth: `${minPanelWidth}px`, maxWidth: `${maxPanelWidth}px` }}
          >
            {/* Resize handle */}
            <div
              className="absolute left-0 top-0 bottom-0 w-1 cursor-col-resize hover:bg-primary/50 active:bg-primary z-10 group flex items-center justify-center"
              onMouseDown={handleResizeStart}
            >
              <div className="absolute left-0 w-4 h-full" /> {/* Larger hit area */}
              <GripVertical 
                size={12} 
                className="text-muted-foreground/50 group-hover:text-primary transition-colors absolute -left-1.5" 
              />
            </div>
            <LogPanel
              nodeId={selectedNodeId}
              nodeLabel={selectedNodeLabel}
              nodeStatus={selectedNodeStatus}
              logs={selectedNodeLogs}
              onClose={() => setSelectedNodeId(null)}
            />
          </div>
        )}
      </div>
    </AppLayout>
  );
}
