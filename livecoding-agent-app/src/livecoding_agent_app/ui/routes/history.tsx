import { useState, useEffect, useMemo } from "react";
import {
  History as HistoryIcon,
  Clock,
  CheckCircle,
  XCircle,
  ExternalLink,
  FileCode,
  GitBranch,
  X,
  Database,
  Loader2,
  RefreshCw,
  FolderOpen,
} from "lucide-react";

import { AppLayout } from "@/components/layout";
import { ReactFlowGraph, LogPanel, type AgentConfig, type NodeStatus, type StreamingEvent } from "@/components/workflow";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/select";

interface ExecutionHistory {
  id: string;
  timestamp: string;
  config: AgentConfig;
  status: "PENDING" | "RUNNING" | "COMPLETED" | "FAILED";
  duration_seconds: number | null;
  notebooks: Array<{ filename: string; is_solution: boolean }>;
  workspace_folder: string | null;
  error_message: string | null;
  logs: StreamingEvent[];
  node_statuses: Record<string, string>;
  node_logs: Record<string, StreamingEvent[]>;
}

function formatDuration(seconds: number): string {
  if (seconds < 60) return `${seconds}s`;
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}m ${secs}s`;
}

function formatTimestamp(timestamp: string): string {
  return new Date(timestamp).toLocaleString();
}

// Get a readable label for a node ID
function getNodeLabel(nodeId: string): string {
  const labels: Record<string, string> = {
    start: "Start",
    gen_dataset: "Generate Dataset",
    val_dataset: "Validate Dataset",
    check_dataset: "Check Dataset",
    fix_dataset: "Fix Dataset",
    fork: "Parallel Split",
    gen_sql: "Gen SQL",
    val_sql: "Validate SQL",
    check_sql: "Check SQL",
    fix_sql: "Fix SQL",
    export_sql: "Export SQL",
    gen_py: "Gen Python",
    val_py: "Validate Python",
    check_py: "Check Python",
    fix_py: "Fix Python",
    export_py: "Export Python",
    gen_spark: "Gen Spark",
    val_spark: "Validate Spark",
    check_spark: "Check Spark",
    fix_spark: "Fix Spark",
    export_spark: "Export Spark",
    consolidate: "Consolidate",
    end: "Finish",
  };
  
  // Handle question nodes like sql_q1, py_q2
  if (nodeId.match(/^(sql|py|spark)_q\d+$/)) {
    const [section, qNum] = nodeId.split('_q');
    const sectionName = section === 'py' ? 'Python' : section.charAt(0).toUpperCase() + section.slice(1);
    return `${sectionName} Question ${qNum}`;
  }
  
  return labels[nodeId] || nodeId;
}

export default function HistoryPage() {
  const [history, setHistory] = useState<ExecutionHistory[]>([]);
  const [selectedItem, setSelectedItem] = useState<ExecutionHistory | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>("start");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const fetchHistory = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch("/api/history?limit=50&offset=0");
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setHistory(data.items || []);
    } catch (err) {
      console.error("Failed to fetch history:", err);
      setError(err instanceof Error ? err.message : "Failed to fetch history");
      setHistory([]);
    } finally {
      setIsLoading(false);
    }
  };
  
  useEffect(() => {
    fetchHistory();
  }, []);

  // Get node statuses for the selected item (convert string statuses to NodeStatus type)
  const selectedNodeStatuses = useMemo((): Record<string, NodeStatus> => {
    if (!selectedItem) return {};
    
    const statuses: Record<string, NodeStatus> = {};
    const nodeStatuses = selectedItem.node_statuses || {};
    
    for (const [nodeId, status] of Object.entries(nodeStatuses)) {
      // Map backend status strings to frontend NodeStatus type
      const mappedStatus = status as NodeStatus;
      if (['idle', 'running', 'success', 'error', 'retrying'].includes(status)) {
        statuses[nodeId] = mappedStatus;
      } else {
        statuses[nodeId] = 'idle';
      }
    }
    
    return statuses;
  }, [selectedItem]);

  // Get logs for the selected node
  const selectedNodeLogs = useMemo((): StreamingEvent[] => {
    if (!selectedItem || !selectedNodeId) return [];
    return selectedItem.node_logs?.[selectedNodeId] || [];
  }, [selectedItem, selectedNodeId]);

  // Handle node click in the graph
  const handleNodeClick = (nodeId: string) => {
    setSelectedNodeId(nodeId);
  };
  
  return (
    <AppLayout
      title="Execution History"
      icon={<HistoryIcon size={20} />}
      actions={
        <Button variant="outline" size="sm" onClick={fetchHistory} disabled={isLoading}>
          <RefreshCw size={14} className={isLoading ? "animate-spin mr-2" : "mr-2"} />
          Refresh
        </Button>
      }
    >
      <div className="h-full p-6 overflow-auto">
        {isLoading ? (
          <div className="flex items-center justify-center h-full">
            <Loader2 size={32} className="animate-spin text-primary" />
          </div>
        ) : error ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
            <Database size={48} className="mb-4 opacity-50" />
            <p className="text-lg">Could not load history</p>
            <p className="text-sm text-destructive">{error}</p>
            <Button variant="outline" className="mt-4" onClick={fetchHistory}>
              <RefreshCw size={14} className="mr-2" />
              Try Again
            </Button>
          </div>
        ) : history.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
            <Database size={48} className="mb-4 opacity-50" />
            <p className="text-lg">No execution history found.</p>
            <p className="text-sm">Run a generation workflow to see records here.</p>
            <p className="text-xs mt-4 text-muted-foreground/60">
              History is stored in the configured storage path.
            </p>
          </div>
        ) : (
          <div className="max-w-5xl mx-auto space-y-4">
            {history.map((item) => (
              <Card key={item.id} className="hover:border-primary/50 transition-colors">
                <CardContent className="p-5">
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <div className="flex items-center gap-3 mb-1">
                        <span className="text-primary font-mono text-sm">
                          #{item.id.slice(-8)}
                        </span>
                        <span className="text-muted-foreground text-xs flex items-center gap-1">
                          <Clock size={12} />
                          {formatTimestamp(item.timestamp)}
                        </span>
                        {item.duration_seconds && (
                          <span className="text-muted-foreground text-xs">
                            Duration: {formatDuration(item.duration_seconds)}
                          </span>
                        )}
                      </div>
                      <h3 className="font-semibold">
                        {item.config.dataset.domain} - {item.config.dataset.description.slice(0, 50)}...
                      </h3>
                    </div>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => {
                          setSelectedItem(item);
                          setSelectedNodeId("start");
                        }}
                      >
                        <GitBranch size={14} className="mr-1" />
                        View Graph
                      </Button>
                      <Badge
                        variant={item.status === "COMPLETED" ? "success" : item.status === "FAILED" ? "destructive" : "secondary"}
                        className="flex items-center gap-1"
                      >
                        {item.status === "COMPLETED" ? (
                          <CheckCircle size={12} />
                        ) : item.status === "FAILED" ? (
                          <XCircle size={12} />
                        ) : (
                          <Loader2 size={12} className="animate-spin" />
                        )}
                        {item.status}
                      </Badge>
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 text-sm text-muted-foreground mb-4">
                    <div>
                      <span className="text-xs uppercase tracking-wide">Stats</span>
                      <p>Large Table: {item.config.dataset.large_table_rows.toLocaleString()} rows</p>
                    </div>
                    <div>
                      <span className="text-xs uppercase tracking-wide">Questions</span>
                      <p>
                        SQL: {item.config.sql_questions.difficulties.length} |
                        Python: {item.config.python_questions.difficulties.length} |
                        Spark: {item.config.spark_questions.difficulties.length}
                      </p>
                    </div>
                  </div>
                  
                  {item.notebooks && item.notebooks.length > 0 && (
                    <div className="border-t pt-4">
                      <span className="text-xs uppercase tracking-wide text-muted-foreground block mb-2">
                        Generated Artifacts ({item.notebooks.length})
                      </span>
                      <div className="flex items-center gap-2">
                        <div className="flex items-center gap-2">
                          <FileCode size={14} className="text-muted-foreground" />
                          <Select
                            className="w-[300px]"
                            defaultValue=""
                            onChange={(e) => {
                              const value = e.target.value;
                              if (!value) return;
                              
                              if (value === "__workspace_folder__") {
                                if (item.workspace_folder) {
                                  window.open(item.workspace_folder, '_blank');
                                }
                              } else {
                                const nb = item.notebooks[parseInt(value)];
                                if (nb) {
                                  if (nb.workspace_url) {
                                    window.open(nb.workspace_url, '_blank');
                                  } else if (item.workspace_folder) {
                                    window.open(item.workspace_folder, '_blank');
                                  }
                                }
                              }
                              // Reset selection after opening
                              e.target.value = "";
                            }}
                          >
                            <option value="" disabled>Select artifact to open...</option>
                            {item.workspace_folder && (
                              <option value="__workspace_folder__">📁 Open Workspace Folder</option>
                            )}
                            {item.notebooks.map((nb, idx) => (
                              <option key={idx} value={idx.toString()}>
                                {nb.is_solution ? "✅ " : "📄 "}{nb.filename.split("/").pop()}
                              </option>
                            ))}
                          </Select>
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          className="text-xs"
                          onClick={() => {
                            if (item.workspace_folder) {
                              window.open(item.workspace_folder, '_blank');
                            }
                          }}
                          disabled={!item.workspace_folder}
                        >
                          <FolderOpen size={12} className="mr-1" />
                          Open Folder
                          <ExternalLink size={10} className="ml-1 opacity-50" />
                        </Button>
                      </div>
                    </div>
                  )}
                  
                  {item.status === "FAILED" && item.error_message && (
                    <div className="border-t pt-4 mt-4">
                      <span className="text-xs uppercase tracking-wide text-destructive block mb-1">
                        Error
                      </span>
                      <p className="text-sm text-destructive">
                        {item.error_message}
                      </p>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
      
      {/* Graph Modal with Log Panel */}
      {selectedItem && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4 animate-in fade-in duration-200">
          <div className="bg-card w-full max-w-[95vw] h-[90vh] rounded-xl border flex flex-col shadow-2xl relative animate-in zoom-in-95 duration-200">
            <Button
              variant="ghost"
              size="icon"
              className="absolute top-4 right-4 z-10"
              onClick={() => {
                setSelectedItem(null);
                setSelectedNodeId(null);
              }}
            >
              <X size={20} />
            </Button>
            
            <CardHeader className="border-b py-3">
              <CardTitle className="flex items-center gap-2">
                <GitBranch className="text-primary" />
                Workflow: <span className="text-primary font-mono">#{selectedItem.id.slice(-8)}</span>
                <Badge
                  variant={selectedItem.status === "COMPLETED" ? "success" : selectedItem.status === "FAILED" ? "destructive" : "secondary"}
                  className="ml-2"
                >
                  {selectedItem.status}
                </Badge>
              </CardTitle>
              <p className="text-sm text-muted-foreground">
                Executed on {formatTimestamp(selectedItem.timestamp)} •
                Duration: {selectedItem.duration_seconds ? formatDuration(selectedItem.duration_seconds) : "N/A"} •
                Click on a node to view its logs
              </p>
            </CardHeader>
            
            <div className="flex-1 flex overflow-hidden">
              {/* Log Panel */}
              <div className="w-[400px] border-r flex-shrink-0">
                <LogPanel
                  nodeId={selectedNodeId || "start"}
                  nodeLabel={getNodeLabel(selectedNodeId || "start")}
                  nodeStatus={selectedNodeStatuses[selectedNodeId || "start"] || "idle"}
                  logs={selectedNodeLogs}
                  onClose={() => {}}
                />
              </div>
              
              {/* Graph */}
              <div className="flex-1 overflow-hidden">
                <ReactFlowGraph
                  config={selectedItem.config}
                  nodeStatuses={selectedNodeStatuses}
                  selectedNodeId={selectedNodeId}
                  onNodeClick={handleNodeClick}
                />
              </div>
            </div>
            
            <div className="p-3 border-t flex justify-between items-center">
              <p className="text-xs text-muted-foreground">
                Total events: {selectedItem.logs?.length || 0} • 
                Nodes with logs: {Object.keys(selectedItem.node_logs || {}).length}
              </p>
              <Button variant="outline" size="sm" onClick={() => {
                setSelectedItem(null);
                setSelectedNodeId(null);
              }}>
                Close Viewer
              </Button>
            </div>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
