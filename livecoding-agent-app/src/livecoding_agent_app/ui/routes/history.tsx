import { useState, useEffect, useMemo, useCallback, useRef } from "react";
import {
  History as HistoryIcon,
  Clock,
  CheckCircle,
  XCircle,
  ExternalLink,
  FileCode,
  GitBranch,
  Database,
  Loader2,
  RefreshCw,
  FolderOpen,
  ChevronLeft,
  ChevronRight,
  Trash2,
  FileText,
  ArrowLeft,
  Download,
  Code,
  Zap,
  GripVertical,
  Mail,
  FileJson,
  Archive,
} from "lucide-react";

import { AppLayout } from "@/components/layout";
import { ReactFlowGraph, LogPanel, type AgentConfig, type NodeStatus, type StreamingEvent } from "@/components/workflow";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface NotebookEntry {
  filename: string;
  path?: string;
  is_solution: boolean;
  workspace_url?: string;
}

interface ExecutionHistory {
  id: string;
  timestamp: string;
  config: AgentConfig & { interviewer_email?: string };
  status: "PENDING" | "RUNNING" | "COMPLETED" | "FAILED" | "CANCELLED";
  duration_seconds: number | null;
  notebooks: NotebookEntry[];
  workspace_folder: string | null;
  rubric_url: string | null;
  rubric_filename: string | null;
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

  if (nodeId.match(/^(sql|py|spark)_q\d+$/)) {
    const [section, qNum] = nodeId.split('_q');
    const sectionName = section === 'py' ? 'Python' : section.charAt(0).toUpperCase() + section.slice(1);
    return `${sectionName} Question ${qNum}`;
  }

  return labels[nodeId] || nodeId;
}

const SECTION_META: Record<string, { label: string; icon: React.ComponentType<{ size?: number; className?: string }>; color: string }> = {
  sql: { label: "SQL", icon: Database, color: "text-blue-500" },
  python: { label: "Python", icon: Code, color: "text-green-500" },
  spark: { label: "Spark", icon: Zap, color: "text-orange-500" },
};

function getDatasetDescription(config: AgentConfig): string {
  const ds = config?.dataset as Record<string, unknown> | undefined;
  return String(ds?.description || ds?.dataset_description || '');
}

function getSectionCounts(config: AgentConfig): Record<string, number> {
  return {
    sql: config?.sql_questions?.difficulties?.length ?? 0,
    python: config?.python_questions?.difficulties?.length ?? 0,
    spark: config?.spark_questions?.difficulties?.length ?? 0,
  };
}

function generatePdfContent(item: ExecutionHistory): string {
  const domain = item.config?.dataset?.domain || 'Unknown';
  const description = getDatasetDescription(item.config);
  const interviewer = item.config?.interviewer_email || '';
  const date = formatTimestamp(item.timestamp);
  const duration = item.duration_seconds ? formatDuration(item.duration_seconds) : 'N/A';
  const questionNbs = item.notebooks.filter(nb => !nb.is_solution);
  const solutionNbs = item.notebooks.filter(nb => nb.is_solution);
  const counts = getSectionCounts(item.config);

  let html = `<!DOCTYPE html><html><head><meta charset="utf-8">
<title>Generation Report - ${domain}</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #1a1a2e; padding: 40px; line-height: 1.6; }
  .header { text-align: center; margin-bottom: 32px; padding-bottom: 24px; border-bottom: 3px solid #6366f1; }
  .header h1 { font-size: 28px; color: #1a1a2e; margin-bottom: 4px; }
  .header .subtitle { color: #64748b; font-size: 14px; }
  .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 24px 0; }
  .info-item { padding: 12px 16px; background: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; }
  .info-item .label { font-size: 11px; text-transform: uppercase; letter-spacing: 1px; color: #64748b; margin-bottom: 4px; }
  .info-item .value { font-size: 15px; font-weight: 600; }
  .status-badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }
  .status-completed { background: #dcfce7; color: #166534; }
  .status-failed { background: #fef2f2; color: #991b1b; }
  .section { margin: 28px 0; page-break-inside: avoid; }
  .section h2 { font-size: 20px; padding: 10px 16px; background: #6366f1; color: white; border-radius: 8px 8px 0 0; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { background: #f1f5f9; padding: 10px 12px; text-align: left; font-weight: 600; border: 1px solid #e2e8f0; }
  td { padding: 10px 12px; border: 1px solid #e2e8f0; vertical-align: top; }
  tr:nth-child(even) td { background: #f8fafc; }
  .footer { margin-top: 40px; padding-top: 16px; border-top: 1px solid #e2e8f0; text-align: center; font-size: 12px; color: #94a3b8; }
  @media print { body { padding: 20px; } .section { page-break-inside: avoid; } }
</style></head><body>`;

  html += `<div class="header"><h1>Notebook Generation Report</h1>`;
  html += `<div class="subtitle">${domain}${description ? ` — ${description.slice(0, 80)}` : ''}</div></div>`;

  html += `<div class="info-grid">`;
  html += `<div class="info-item"><div class="label">Date</div><div class="value">${date}</div></div>`;
  html += `<div class="info-item"><div class="label">Duration</div><div class="value">${duration}</div></div>`;
  html += `<div class="info-item"><div class="label">Status</div><div class="value"><span class="status-badge status-${item.status.toLowerCase()}">${item.status}</span></div></div>`;
  html += `<div class="info-item"><div class="label">Questions</div><div class="value">SQL: ${counts.sql} | Python: ${counts.python} | Spark: ${counts.spark}</div></div>`;
  if (interviewer) {
    html += `<div class="info-item"><div class="label">Interviewer</div><div class="value">${interviewer}</div></div>`;
  }
  html += `</div>`;

  if (questionNbs.length > 0) {
    html += `<div class="section"><h2>Question Notebooks</h2>`;
    html += `<table><tr><th>#</th><th>Filename</th><th>Path</th></tr>`;
    questionNbs.forEach((nb, i) => {
      html += `<tr><td>${i + 1}</td><td>${nb.filename}</td><td>${nb.path || '—'}</td></tr>`;
    });
    html += `</table></div>`;
  }

  if (solutionNbs.length > 0) {
    html += `<div class="section"><h2>Solution Notebooks</h2>`;
    html += `<table><tr><th>#</th><th>Filename</th><th>Path</th></tr>`;
    solutionNbs.forEach((nb, i) => {
      html += `<tr><td>${i + 1}</td><td>${nb.filename}</td><td>${nb.path || '—'}</td></tr>`;
    });
    html += `</table></div>`;
  }

  html += `<div class="footer">Generated by LiveCoding Agent</div>`;
  html += `</body></html>`;
  return html;
}

function handleExportPdf(item: ExecutionHistory) {
  const html = generatePdfContent(item);
  const win = window.open('', '_blank');
  if (!win) return;
  win.document.write(html);
  win.document.close();
  setTimeout(() => win.print(), 500);
}


function DetailView({ item, onBack }: { item: ExecutionHistory; onBack: () => void }) {
  const [showGraph, setShowGraph] = useState(false);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>("start");
  const [panelWidth, setPanelWidth] = useState(400);
  const isResizing = useRef(false);
  const [downloadingRubric, setDownloadingRubric] = useState(false);
  const [downloadingDbc, setDownloadingDbc] = useState(false);

  const handleDownloadRubric = async () => {
    setDownloadingRubric(true);
    try {
      const res = await fetch(`/api/history/${item.id}/rubric`);
      if (!res.ok) throw new Error(await res.text());
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "rubric.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error("Failed to download rubric:", err);
      alert("Failed to download rubric. It may not have been generated for this run.");
    } finally {
      setDownloadingRubric(false);
    }
  };

  const handleExportDbc = async () => {
    setDownloadingDbc(true);
    try {
      const res = await fetch(`/api/history/${item.id}/export-dbc`);
      if (!res.ok) throw new Error(await res.text());
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const domain = item.config?.dataset?.domain || "notebooks";
      const a = document.createElement("a");
      a.href = url;
      a.download = `${domain}.dbc`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error("Failed to export DBC:", err);
      alert("Failed to export DBC archive. The workspace folder may not be accessible.");
    } finally {
      setDownloadingDbc(false);
    }
  };

  const handleResizeStart = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    isResizing.current = true;
    document.body.style.cursor = 'col-resize';
    document.body.style.userSelect = 'none';
  }, []);

  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (!isResizing.current) return;
      const w = window.innerWidth - e.clientX;
      setPanelWidth(Math.min(800, Math.max(350, w)));
    };
    const onUp = () => {
      if (isResizing.current) {
        isResizing.current = false;
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
      }
    };
    document.addEventListener('mousemove', onMove);
    document.addEventListener('mouseup', onUp);
    return () => { document.removeEventListener('mousemove', onMove); document.removeEventListener('mouseup', onUp); };
  }, []);

  const nodeStatuses = useMemo((): Record<string, NodeStatus> => {
    const statuses: Record<string, NodeStatus> = {};
    for (const [id, status] of Object.entries(item.node_statuses || {})) {
      statuses[id] = (['idle', 'running', 'success', 'error', 'retrying'].includes(status) ? status : 'idle') as NodeStatus;
    }
    return statuses;
  }, [item]);

  const selectedNodeLogs = useMemo((): StreamingEvent[] => {
    if (!selectedNodeId) return [];
    return item.node_logs?.[selectedNodeId] || [];
  }, [item, selectedNodeId]);

  const domain = item.config?.dataset?.domain || "Unknown";
  const description = getDatasetDescription(item.config) || "No description";
  const interviewerEmail = item.config?.interviewer_email || '';
  const questionNbs = item.notebooks.filter(nb => !nb.is_solution);
  const solutionNbs = item.notebooks.filter(nb => nb.is_solution);
  const counts = getSectionCounts(item.config);

  if (showGraph) {
    return (
      <div className="h-full flex flex-col">
        <div className="flex items-center justify-between border-b px-4 py-3">
          <div className="flex items-center gap-3">
            <Button variant="ghost" size="sm" onClick={() => setShowGraph(false)}>
              <ArrowLeft size={14} className="mr-1" /> Back to Results
            </Button>
            <span className="text-sm text-muted-foreground">
              Workflow Graph — <span className="font-mono text-primary">#{item.id.slice(-8)}</span>
            </span>
          </div>
          <Badge
            variant={item.status === "COMPLETED" ? "success" : item.status === "FAILED" ? "destructive" : "secondary"}
          >
            {item.status}
          </Badge>
        </div>
        <div className="flex-1 flex overflow-hidden">
          <div className="flex-1 overflow-hidden">
            <ReactFlowGraph
              config={item.config}
              nodeStatuses={nodeStatuses}
              selectedNodeId={selectedNodeId}
              onNodeClick={(id) => setSelectedNodeId(id || null)}
            />
          </div>
          {selectedNodeId && (
            <div
              className="border-l flex flex-col overflow-hidden relative"
              style={{ width: `${panelWidth}px`, minWidth: '350px', maxWidth: '800px' }}
            >
              <div
                className="absolute left-0 top-0 bottom-0 w-1 cursor-col-resize hover:bg-primary/50 active:bg-primary z-10 group flex items-center justify-center"
                onMouseDown={handleResizeStart}
              >
                <div className="absolute left-0 w-4 h-full" />
                <GripVertical size={12} className="text-muted-foreground/50 group-hover:text-primary transition-colors absolute -left-1.5" />
              </div>
              <LogPanel
                nodeId={selectedNodeId}
                nodeLabel={getNodeLabel(selectedNodeId)}
                nodeStatus={nodeStatuses[selectedNodeId] || "idle"}
                logs={selectedNodeLogs}
                onClose={() => setSelectedNodeId(null)}
              />
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between border-b px-4 py-3">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" onClick={onBack}>
            <ArrowLeft size={14} className="mr-1" /> Back
          </Button>
          <h2 className="font-semibold text-lg">{domain}</h2>
          <Badge
            variant={item.status === "COMPLETED" ? "success" : item.status === "FAILED" ? "destructive" : "secondary"}
            className="flex items-center gap-1"
          >
            {item.status === "COMPLETED" ? <CheckCircle size={12} /> : item.status === "FAILED" ? <XCircle size={12} /> : null}
            {item.status}
          </Badge>
        </div>
        <div className="flex items-center gap-2">
          {item.status === "COMPLETED" && item.workspace_folder && (
            <>
              <Button variant="outline" size="sm" onClick={handleDownloadRubric} disabled={downloadingRubric}>
                {downloadingRubric ? <Loader2 size={14} className="mr-1 animate-spin" /> : <FileJson size={14} className="mr-1" />}
                Rubric
              </Button>
              <Button variant="outline" size="sm" onClick={handleExportDbc} disabled={downloadingDbc}>
                {downloadingDbc ? <Loader2 size={14} className="mr-1 animate-spin" /> : <Archive size={14} className="mr-1" />}
                Export DBC
              </Button>
            </>
          )}
          <Button variant="outline" size="sm" onClick={() => handleExportPdf(item)}>
            <Download size={14} className="mr-1" /> Export PDF
          </Button>
          <Button variant="outline" size="sm" onClick={() => setShowGraph(true)}>
            <GitBranch size={14} className="mr-1" /> View Graph
          </Button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-6">
        <div className="max-w-4xl mx-auto space-y-6">
          {/* Summary Card */}
          <Card>
            <CardContent className="p-6">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Domain</p>
                  <p className="font-semibold">{domain}</p>
                  {description && <p className="text-xs text-muted-foreground mt-0.5 truncate">{description}</p>}
                </div>
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Date</p>
                  <p className="font-semibold text-sm">{formatTimestamp(item.timestamp)}</p>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Duration</p>
                  <p className="font-semibold">{item.duration_seconds ? formatDuration(item.duration_seconds) : "N/A"}</p>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Questions</p>
                  <div className="flex items-center gap-2 text-sm font-semibold">
                    <span className="text-blue-500">SQL: {counts.sql}</span>
                    <span className="text-green-500">Py: {counts.python}</span>
                    <span className="text-orange-500">Spark: {counts.spark}</span>
                  </div>
                </div>
              </div>
              {interviewerEmail && (
                <div className="mt-4 pt-4 border-t flex items-center gap-2 text-sm text-muted-foreground">
                  <Mail size={14} />
                  <span>Interviewer:</span>
                  <span className="font-medium text-foreground">{interviewerEmail}</span>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Error Card */}
          {item.status === "FAILED" && item.error_message && (
            <Card className="border-destructive/50">
              <CardContent className="p-4">
                <div className="flex items-start gap-3">
                  <XCircle size={18} className="text-destructive mt-0.5 shrink-0" />
                  <div>
                    <p className="font-medium text-destructive mb-1">Generation Failed</p>
                    <p className="text-sm text-muted-foreground">{item.error_message}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Notebooks Generated */}
          {item.notebooks.length > 0 && (
            <>
              {/* Question Notebooks */}
              {questionNbs.length > 0 && (
                <Card>
                  <CardHeader className="pb-3">
                    <CardTitle className="text-base flex items-center gap-2">
                      <FileCode size={18} className="text-primary" />
                      Question Notebooks ({questionNbs.length})
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="pt-0">
                    <div className="border rounded-lg overflow-hidden">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="bg-muted/50">
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground w-10">#</th>
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground">Filename</th>
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground">Section</th>
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground">Path</th>
                            <th className="text-right px-4 py-2.5 font-medium text-muted-foreground w-20"></th>
                          </tr>
                        </thead>
                        <tbody>
                          {questionNbs.map((nb, idx) => {
                            const name = nb.filename.split('/').pop() || nb.filename;
                            const section = name.includes('SQL') ? 'sql' : name.includes('Python') ? 'python' : name.includes('Spark') ? 'spark' : name.includes('Dataset') ? 'dataset' : '';
                            const meta = section && section !== 'dataset' ? SECTION_META[section] : null;
                            return (
                              <tr key={idx} className="border-t hover:bg-muted/30 transition-colors">
                                <td className="px-4 py-2.5 text-muted-foreground">{idx + 1}</td>
                                <td className="px-4 py-2.5 font-medium font-mono text-xs">{name}</td>
                                <td className="px-4 py-2.5">
                                  {meta ? (
                                    <div className="flex items-center gap-1.5">
                                      <meta.icon size={13} className={meta.color} />
                                      <span className="text-xs">{meta.label}</span>
                                    </div>
                                  ) : section === 'dataset' ? (
                                    <div className="flex items-center gap-1.5">
                                      <Database size={13} className="text-purple-500" />
                                      <span className="text-xs">Dataset</span>
                                    </div>
                                  ) : (
                                    <span className="text-xs text-muted-foreground">—</span>
                                  )}
                                </td>
                                <td className="px-4 py-2.5 text-xs text-muted-foreground font-mono truncate max-w-[250px]">
                                  {nb.path || '—'}
                                </td>
                                <td className="px-4 py-2.5 text-right">
                                  {nb.workspace_url && (
                                    <Button variant="ghost" size="sm" className="h-7 px-2" onClick={() => window.open(nb.workspace_url, '_blank')}>
                                      <ExternalLink size={12} />
                                    </Button>
                                  )}
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Solution Notebooks */}
              {solutionNbs.length > 0 && (
                <Card>
                  <CardHeader className="pb-3">
                    <CardTitle className="text-base flex items-center gap-2">
                      <CheckCircle size={18} className="text-success" />
                      Solution Notebooks ({solutionNbs.length})
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="pt-0">
                    <div className="border rounded-lg overflow-hidden">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="bg-muted/50">
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground w-10">#</th>
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground">Filename</th>
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground">Section</th>
                            <th className="text-left px-4 py-2.5 font-medium text-muted-foreground">Path</th>
                            <th className="text-right px-4 py-2.5 font-medium text-muted-foreground w-20"></th>
                          </tr>
                        </thead>
                        <tbody>
                          {solutionNbs.map((nb, idx) => {
                            const name = nb.filename.split('/').pop() || nb.filename;
                            const section = name.includes('SQL') ? 'sql' : name.includes('Python') ? 'python' : name.includes('Spark') ? 'spark' : '';
                            const meta = section ? SECTION_META[section] : null;
                            return (
                              <tr key={idx} className="border-t hover:bg-muted/30 transition-colors">
                                <td className="px-4 py-2.5 text-muted-foreground">{idx + 1}</td>
                                <td className="px-4 py-2.5 font-medium font-mono text-xs">{name}</td>
                                <td className="px-4 py-2.5">
                                  {meta ? (
                                    <div className="flex items-center gap-1.5">
                                      <meta.icon size={13} className={meta.color} />
                                      <span className="text-xs">{meta.label}</span>
                                    </div>
                                  ) : (
                                    <span className="text-xs text-muted-foreground">—</span>
                                  )}
                                </td>
                                <td className="px-4 py-2.5 text-xs text-muted-foreground font-mono truncate max-w-[250px]">
                                  {nb.path || '—'}
                                </td>
                                <td className="px-4 py-2.5 text-right">
                                  {nb.workspace_url && (
                                    <Button variant="ghost" size="sm" className="h-7 px-2" onClick={() => window.open(nb.workspace_url, '_blank')}>
                                      <ExternalLink size={12} />
                                    </Button>
                                  )}
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </CardContent>
                </Card>
              )}
            </>
          )}

          {/* Workspace Folder & Rubric Links */}
          {item.workspace_folder && (
            <Card>
              <CardContent className="p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <FolderOpen size={18} className="text-primary" />
                    <div>
                      <p className="text-sm font-medium">Workspace Folder</p>
                      <p className="text-xs text-muted-foreground font-mono">
                        {item.workspace_folder.includes('#workspace') ? item.workspace_folder.split('#workspace').pop() : item.workspace_folder}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button variant="outline" size="sm" onClick={() => window.open(item.workspace_folder!, '_blank')}>
                      Open Folder <ExternalLink size={12} className="ml-1" />
                    </Button>
                  </div>
                </div>
                {item.status === "COMPLETED" && (item.rubric_url || item.rubric_filename) && (
                  <div className="flex items-center justify-between pt-2 border-t">
                    <div className="flex items-center gap-3">
                      <FileJson size={18} className="text-amber-500" />
                      <div>
                        <p className="text-sm font-medium">Generated Rubric</p>
                        <p className="text-xs text-muted-foreground font-mono">{item.rubric_filename || "rubric.json"}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      {item.rubric_url && (
                        <Button variant="outline" size="sm" onClick={() => window.open(item.rubric_url!, '_blank')}>
                          Open <ExternalLink size={12} className="ml-1" />
                        </Button>
                      )}
                      <Button variant="outline" size="sm" onClick={handleDownloadRubric} disabled={downloadingRubric}>
                        {downloadingRubric ? <Loader2 size={14} className="mr-1 animate-spin" /> : <Download size={14} className="mr-1" />}
                        Download
                      </Button>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Config details */}
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <FileText size={18} className="text-muted-foreground" />
                Configuration
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Large Table Rows</p>
                  <p className="font-medium">{(item.config?.dataset?.large_table_rows ?? 0).toLocaleString()}</p>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Small Table Rows</p>
                  <p className="font-medium">{(item.config?.dataset?.small_table_rows ?? 0).toLocaleString()}</p>
                </div>
                {item.config?.dataset?.complex_dataset !== undefined && (
                  <div>
                    <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Complex Dataset</p>
                    <p className="font-medium">{item.config.dataset.complex_dataset ? 'Yes' : 'No'}</p>
                  </div>
                )}
                {item.config?.dataset?.generate_third_table !== undefined && (
                  <div>
                    <p className="text-xs uppercase tracking-wide text-muted-foreground mb-1">Third Table</p>
                    <p className="font-medium">{item.config.dataset.generate_third_table ? 'Yes' : 'No'}</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}


const PAGE_SIZE = 5;

export default function HistoryPage() {
  const [history, setHistory] = useState<ExecutionHistory[]>([]);
  const [selectedItem, setSelectedItem] = useState<ExecutionHistory | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const totalPages = Math.ceil(totalItems / PAGE_SIZE);

  const fetchHistory = async (page: number = currentPage) => {
    setIsLoading(true);
    setError(null);
    const offset = (page - 1) * PAGE_SIZE;
    try {
      const response = await fetch(`/api/history?limit=${PAGE_SIZE}&offset=${offset}`);
      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      const data = await response.json();
      setHistory(data.items || []);
      setTotalItems(data.total || 0);
    } catch (err) {
      console.error("Failed to fetch history:", err);
      setError(err instanceof Error ? err.message : "Failed to fetch history");
      setHistory([]);
      setTotalItems(0);
    } finally {
      setIsLoading(false);
    }
  };

  const goToPage = (page: number) => {
    if (page >= 1 && page <= totalPages) {
      setCurrentPage(page);
      fetchHistory(page);
    }
  };

  const deleteExecution = async (executionId: string) => {
    if (!confirm("Are you sure you want to delete this execution? This action cannot be undone.")) return;
    setDeletingId(executionId);
    try {
      const response = await fetch(`/api/history/${executionId}`, { method: "DELETE" });
      if (!response.ok) throw new Error(`Failed to delete: ${response.status}`);
      fetchHistory(currentPage);
    } catch (err) {
      console.error("Failed to delete execution:", err);
      alert(err instanceof Error ? err.message : "Failed to delete execution");
    } finally {
      setDeletingId(null);
    }
  };

  useEffect(() => { fetchHistory(1); }, []);

  if (selectedItem) {
    return (
      <AppLayout
        title="Execution History"
        icon={<HistoryIcon size={20} />}
      >
        <DetailView item={selectedItem} onBack={() => setSelectedItem(null)} />
      </AppLayout>
    );
  }

  return (
    <AppLayout
      title="Execution History"
      icon={<HistoryIcon size={20} />}
      actions={
        <Button variant="outline" size="sm" onClick={() => { setCurrentPage(1); fetchHistory(1); }} disabled={isLoading}>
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
            <Button variant="outline" className="mt-4" onClick={() => fetchHistory()}>
              <RefreshCw size={14} className="mr-2" /> Try Again
            </Button>
          </div>
        ) : history.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
            <Database size={48} className="mb-4 opacity-50" />
            <p className="text-lg">No execution history found.</p>
            <p className="text-sm">Run a generation workflow to see records here.</p>
          </div>
        ) : (
          <div className="max-w-5xl mx-auto space-y-4">
            {/* Pagination header */}
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm text-muted-foreground">
                Showing {((currentPage - 1) * PAGE_SIZE) + 1} - {Math.min(currentPage * PAGE_SIZE, totalItems)} of {totalItems} executions
              </p>
              <div className="flex items-center gap-2">
                <Button variant="outline" size="sm" onClick={() => goToPage(currentPage - 1)} disabled={currentPage === 1 || isLoading}>
                  <ChevronLeft size={14} className="mr-1" /> Previous
                </Button>
                <span className="text-sm text-muted-foreground px-2">
                  Page {currentPage} of {totalPages || 1}
                </span>
                <Button variant="outline" size="sm" onClick={() => goToPage(currentPage + 1)} disabled={currentPage >= totalPages || isLoading}>
                  Next <ChevronRight size={14} className="ml-1" />
                </Button>
              </div>
            </div>

            {history.map((item) => {
              const counts = getSectionCounts(item.config);
              return (
                <Card
                  key={item.id}
                  className="hover:border-primary/50 transition-colors cursor-pointer"
                  onClick={() => setSelectedItem(item)}
                >
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between mb-3">
                      <div>
                        <div className="flex items-center gap-3 mb-1">
                          <span className="text-primary font-mono text-sm">#{item.id.slice(-8)}</span>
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
                          {item.config?.dataset?.domain || "Unknown"} — {getDatasetDescription(item.config).slice(0, 60) || "No description"}
                        </h3>
                      </div>
                      <div className="flex gap-2 items-center" onClick={(e) => e.stopPropagation()}>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => deleteExecution(item.id)}
                          disabled={deletingId === item.id}
                          className="text-destructive hover:text-destructive hover:bg-destructive/10"
                        >
                          {deletingId === item.id ? <Loader2 size={14} className="animate-spin" /> : <Trash2 size={14} />}
                        </Button>
                        <Badge
                          variant={item.status === "COMPLETED" ? "success" : item.status === "FAILED" ? "destructive" : "secondary"}
                          className="flex items-center gap-1"
                        >
                          {item.status === "COMPLETED" ? <CheckCircle size={12} /> : item.status === "FAILED" ? <XCircle size={12} /> : <Loader2 size={12} className="animate-spin" />}
                          {item.status}
                        </Badge>
                      </div>
                    </div>

                    <div className="flex items-center gap-4 text-sm text-muted-foreground">
                      <span>SQL: {counts.sql}</span>
                      <span>Python: {counts.python}</span>
                      <span>Spark: {counts.spark}</span>
                      {item.notebooks.length > 0 && (
                        <>
                          <span className="mx-1">•</span>
                          <span className="flex items-center gap-1">
                            <FileCode size={12} />
                            {item.notebooks.length} notebooks
                          </span>
                        </>
                      )}
                    </div>
                  </CardContent>
                </Card>
              );
            })}

            {/* Pagination footer */}
            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-2 mt-6 pt-4 border-t">
                <Button variant="outline" size="sm" onClick={() => goToPage(currentPage - 1)} disabled={currentPage === 1 || isLoading}>
                  <ChevronLeft size={14} className="mr-1" /> Previous
                </Button>
                <div className="flex items-center gap-1">
                  {Array.from({ length: totalPages }, (_, i) => i + 1).map((page) => (
                    <Button key={page} variant={page === currentPage ? "default" : "outline"} size="sm" className="w-8 h-8 p-0" onClick={() => goToPage(page)} disabled={isLoading}>
                      {page}
                    </Button>
                  ))}
                </div>
                <Button variant="outline" size="sm" onClick={() => goToPage(currentPage + 1)} disabled={currentPage >= totalPages || isLoading}>
                  Next <ChevronRight size={14} className="ml-1" />
                </Button>
              </div>
            )}
          </div>
        )}
      </div>
    </AppLayout>
  );
}
