import { useState, useEffect, useRef, useCallback } from 'react';
import {
  History as HistoryIcon,
  Clock,
  CheckCircle,
  XCircle,
  Loader2,
  RefreshCw,
  Trash2,
  ChevronLeft,
  ChevronRight,
  X,
  Download,
  GitBranch,
  Award,
  TrendingUp,
  TrendingDown,
  MessageSquare,
  FileText,
  Database,
  Code,
  Zap,
  GripVertical,
  Pencil,
  Save,
  Check,
} from 'lucide-react';

import { AppLayout } from '@/components/layout';
import { EvalReactFlowGraph } from '@/components/eval-workflow';
import { LogPanel } from '@/components/workflow';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/tabs';
import { Separator } from '@/components/ui/separator';
import { getEvalNodeLabel } from '@/components/eval-workflow';
import type { StreamingEvent, NodeStatus } from '@/components/workflow/types';

interface RubricItem {
  questionNumber: number;
  MaxPoints: number;
  ObtainedPoints: number;
  LLMScore?: number;
  gradingCriteria: string;
  Comments: string;
  UserComments?: string;
}

interface SectionEvalData {
  rubric_result: RubricItem[];
  evaluation_result: {
    'Overall feedback'?: string;
    'Pros/Strengths'?: string;
    'Cons/Weaknesses'?: string;
  };
  total_obtained: number;
  total_max: number;
  score: number;
  judge_valid: boolean;
  judge_attempts: number;
}

interface EvalResult {
  success?: boolean;
  final_score?: number;
  section_results?: Record<string, number>;
  section_evaluations?: Record<string, SectionEvalData>;
  summary?: {
    'Overall feedback'?: string;
    'Pros/Strengths'?: string;
    'Cons/Weaknesses'?: string;
  };
  interviewer_email?: string;
}

interface EvalExecution {
  id: string;
  timestamp: string;
  config: Record<string, unknown>;
  status: 'PENDING' | 'RUNNING' | 'COMPLETED' | 'FAILED';
  duration_seconds: number | null;
  error_message: string | null;
  logs: StreamingEvent[];
  node_statuses: Record<string, string>;
  node_logs: Record<string, StreamingEvent[]>;
  result: EvalResult | null;
}

const SECTION_ICONS: Record<string, React.ComponentType<{ size?: number; className?: string }>> = {
  SQL: Database,
  Python: Code,
  Scala: Code,
  Spark: Zap,
};

const SECTION_WEIGHTS: Record<string, number> = {
  SQL: 0.3,
  Python: 0.3,
  Spark: 0.4,
};

function computeWeightedFinalScore(sections: Record<string, SectionEvalData>): number {
  let score = 0;
  for (const [name, data] of Object.entries(sections)) {
    const weight = SECTION_WEIGHTS[name];
    if (weight != null) {
      score += Math.min(data.total_obtained, 100) * weight;
    }
  }
  return Math.round(score);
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

function ScoreRing({ score, size = 80 }: { score: number; size?: number }) {
  const radius = (size - 8) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;
  const color = score >= 70 ? 'text-success' : score >= 40 ? 'text-warning' : 'text-destructive';
  const strokeColor = score >= 70 ? 'stroke-success' : score >= 40 ? 'stroke-warning' : 'stroke-destructive';

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg className="transform -rotate-90" width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="currentColor" className="text-muted/30" strokeWidth={4} />
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" className={strokeColor} strokeWidth={4} strokeDasharray={circumference} strokeDashoffset={offset} strokeLinecap="round" style={{ transition: 'stroke-dashoffset 0.5s ease' }} />
      </svg>
      <span className={`absolute text-lg font-bold ${color}`}>{score}%</span>
    </div>
  );
}

function SectionScoreBar({ label, obtained, max, icon: Icon }: { label: string; obtained: number; max: number; icon: React.ComponentType<{ size?: number; className?: string }> }) {
  const pct = max > 0 ? Math.min((obtained / max) * 100, 100) : 0;
  const color = pct >= 70 ? 'bg-success' : pct >= 40 ? 'bg-warning' : 'bg-destructive';

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-sm">
        <div className="flex items-center gap-2 font-medium">
          <Icon size={14} className="text-muted-foreground" />
          {label}
        </div>
        <span className="text-muted-foreground">{obtained}/{max} pts</span>
      </div>
      <div className="h-2 rounded-full bg-muted overflow-hidden">
        <div className={`h-full rounded-full ${color} transition-all duration-500`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// EditableText — inline editable text field with pencil icon
// ---------------------------------------------------------------------------

function EditableText({
  value,
  onChange,
  multiline = true,
  className = '',
}: {
  value: string;
  onChange: (v: string) => void;
  multiline?: boolean;
  className?: string;
}) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(value);
  const ref = useRef<HTMLTextAreaElement | HTMLInputElement>(null);

  const startEdit = () => {
    setDraft(value);
    setEditing(true);
    setTimeout(() => ref.current?.focus(), 0);
  };

  const commit = () => {
    setEditing(false);
    if (draft !== value) onChange(draft);
  };

  const cancel = () => {
    setEditing(false);
    setDraft(value);
  };

  if (editing) {
    return (
      <div className="flex items-start gap-1.5">
        {multiline ? (
          <textarea
            ref={ref as React.RefObject<HTMLTextAreaElement>}
            className={`flex-1 rounded-md border border-primary/40 bg-background px-2 py-1 text-sm leading-relaxed focus:outline-none focus:ring-1 focus:ring-primary resize-y min-h-[60px] ${className}`}
            value={draft}
            onChange={e => setDraft(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Escape') cancel();
            }}
            rows={3}
          />
        ) : (
          <input
            ref={ref as React.RefObject<HTMLInputElement>}
            className={`flex-1 rounded-md border border-primary/40 bg-background px-2 py-1 text-sm focus:outline-none focus:ring-1 focus:ring-primary ${className}`}
            value={draft}
            onChange={e => setDraft(e.target.value)}
            onKeyDown={e => {
              if (e.key === 'Enter') commit();
              if (e.key === 'Escape') cancel();
            }}
          />
        )}
        <Button variant="ghost" size="sm" className="h-7 w-7 p-0 shrink-0 text-success" onClick={commit} title="Confirm">
          <Check size={14} />
        </Button>
        <Button variant="ghost" size="sm" className="h-7 w-7 p-0 shrink-0 text-muted-foreground" onClick={cancel} title="Cancel">
          <X size={14} />
        </Button>
      </div>
    );
  }

  return (
    <div className="group flex items-start gap-1.5 cursor-pointer" onClick={startEdit}>
      <span className={`flex-1 text-sm leading-relaxed ${className}`}>{value || <span className="italic text-muted-foreground">Click to add text...</span>}</span>
      <Pencil size={12} className="shrink-0 mt-1 text-muted-foreground/0 group-hover:text-muted-foreground transition-colors" />
    </div>
  );
}


// ---------------------------------------------------------------------------
// EditablePoints — inline editable numeric field for obtained points
// ---------------------------------------------------------------------------

function EditablePoints({
  obtained,
  max,
  onChange,
  llmScore,
}: {
  obtained: number;
  max: number;
  onChange: (v: number) => void;
  llmScore?: number;
}) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(String(obtained));
  const inputRef = useRef<HTMLInputElement>(null);

  const isEdited = llmScore !== undefined;

  const startEdit = () => {
    setDraft(String(obtained));
    setEditing(true);
    setTimeout(() => { inputRef.current?.focus(); inputRef.current?.select(); }, 0);
  };

  const commit = () => {
    setEditing(false);
    const parsed = parseInt(draft, 10);
    if (!isNaN(parsed) && parsed !== obtained) {
      onChange(Math.max(0, Math.min(parsed, max)));
    }
  };

  if (editing) {
    return (
      <div className="flex flex-col items-center gap-1">
        <span className="inline-flex items-center gap-0.5 justify-center">
          <input
            ref={inputRef}
            type="number"
            min={0}
            max={max}
            className="w-10 rounded border border-primary/40 bg-background px-1 py-0.5 text-center text-sm font-semibold focus:outline-none focus:ring-1 focus:ring-primary [appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none"
            step={1}
            value={draft}
            onChange={e => setDraft(e.target.value.replace(/[^0-9]/g, ''))}
            onKeyDown={e => {
              if (e.key === '.' || e.key === 'e' || e.key === '+' || e.key === '-') e.preventDefault();
              if (e.key === 'Enter') commit();
              if (e.key === 'Escape') setEditing(false);
            }}
            onBlur={commit}
          />
          <span className="text-muted-foreground font-normal">/{max}</span>
        </span>
        {isEdited && (
          <span className="text-[10px] text-muted-foreground/60">LLM: {llmScore}/{max}</span>
        )}
      </div>
    );
  }

  if (isEdited) {
    return (
      <div className="flex flex-col items-center gap-0.5">
        <span className="group inline-flex items-center gap-1 cursor-pointer" onClick={startEdit} title="User score (click to edit)">
          <span>{obtained}/{max}</span>
          <Pencil size={10} className="text-muted-foreground/0 group-hover:text-muted-foreground transition-colors" />
        </span>
        <span className="text-[10px] text-muted-foreground/50">LLM: {llmScore}/{max}</span>
      </div>
    );
  }

  return (
    <span className="group inline-flex items-center gap-1 cursor-pointer" onClick={startEdit}>
      <span>{obtained}/{max}</span>
      <Pencil size={10} className="text-muted-foreground/0 group-hover:text-muted-foreground transition-colors" />
    </span>
  );
}


// ---------------------------------------------------------------------------
// PDF generation (uses the result snapshot, not draft state)
// ---------------------------------------------------------------------------

function generatePdfContent(exec: EvalExecution): string {
  const result = exec.result;
  if (!result) return '';

  const candidate = String(exec.config?.candidate_name || 'Unknown');
  const interviewer = result.interviewer_email || String(exec.config?.interviewer_email || '');
  const date = formatTimestamp(exec.timestamp);
  const score = result.final_score ?? 0;
  const summary = result.summary;
  const sections = result.section_evaluations || {};

  let html = `
<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>Evaluation Report - ${candidate}</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #1a1a2e; padding: 40px; line-height: 1.6; }
  .header { text-align: center; margin-bottom: 32px; padding-bottom: 24px; border-bottom: 3px solid #6366f1; }
  .header h1 { font-size: 28px; color: #1a1a2e; margin-bottom: 4px; }
  .header .subtitle { color: #64748b; font-size: 14px; }
  .score-box { text-align: center; margin: 24px 0; padding: 20px; background: #f8fafc; border-radius: 12px; border: 1px solid #e2e8f0; }
  .score-box .score { font-size: 48px; font-weight: 700; color: ${score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444'}; }
  .score-box .label { color: #64748b; font-size: 14px; text-transform: uppercase; letter-spacing: 1px; }
  .summary-section { margin: 24px 0; padding: 20px; background: #f0fdf4; border-radius: 12px; border: 1px solid #bbf7d0; }
  .summary-section h2 { font-size: 18px; margin-bottom: 12px; color: #166534; }
  .summary-item { margin-bottom: 12px; }
  .summary-item h3 { font-size: 13px; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }
  .summary-item p { font-size: 14px; }
  .section { margin: 28px 0; page-break-inside: avoid; }
  .section h2 { font-size: 20px; padding: 10px 16px; background: #6366f1; color: white; border-radius: 8px 8px 0 0; display: flex; justify-content: space-between; align-items: center; }
  .section h2 .score-badge { font-size: 14px; background: rgba(255,255,255,0.2); padding: 2px 10px; border-radius: 12px; }
  .section-feedback { padding: 16px; background: #f8fafc; border: 1px solid #e2e8f0; border-top: none; }
  .section-feedback h3 { font-size: 13px; color: #64748b; text-transform: uppercase; margin-bottom: 4px; }
  .section-feedback p { font-size: 14px; margin-bottom: 10px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { background: #f1f5f9; padding: 10px 12px; text-align: left; font-weight: 600; border: 1px solid #e2e8f0; }
  td { padding: 10px 12px; border: 1px solid #e2e8f0; vertical-align: top; }
  tr:nth-child(even) td { background: #f8fafc; }
  .pts { text-align: center; white-space: nowrap; }
  .pts-good { color: #22c55e; font-weight: 600; }
  .pts-partial { color: #f59e0b; font-weight: 600; }
  .pts-poor { color: #ef4444; font-weight: 600; }
  .footer { text-align: center; margin-top: 32px; padding-top: 16px; border-top: 1px solid #e2e8f0; color: #94a3b8; font-size: 12px; }
  @media print { body { padding: 20px; } .section { page-break-inside: avoid; } }
</style></head><body>
<div class="header">
  <h1>Candidate Evaluation Report</h1>
  <div class="subtitle"><strong>${candidate}</strong> &middot; ${date}${exec.duration_seconds ? ` &middot; Duration: ${formatDuration(exec.duration_seconds)}` : ''}${interviewer ? ` &middot; Interviewer: ${interviewer}` : ''}</div>
</div>
<div class="score-box">
  <div class="label">Final Score</div>
  <div class="score">${score}%</div>
</div>`;

  if (summary) {
    html += `<div class="summary-section"><h2>Overall Summary</h2>`;
    if (summary['Overall feedback']) html += `<div class="summary-item"><h3>Overall Feedback</h3><p>${summary['Overall feedback']}</p></div>`;
    if (summary['Pros/Strengths']) html += `<div class="summary-item"><h3>Strengths</h3><p>${summary['Pros/Strengths']}</p></div>`;
    if (summary['Cons/Weaknesses']) html += `<div class="summary-item"><h3>Weaknesses</h3><p>${summary['Cons/Weaknesses']}</p></div>`;
    html += `</div>`;
  }

  for (const [sectionName, data] of Object.entries(sections)) {
    const pct = data.total_max > 0 ? Math.round((data.total_obtained / data.total_max) * 100) : 0;
    html += `<div class="section"><h2>${sectionName} <span class="score-badge">${data.total_obtained}/${data.total_max} (${pct}%)</span></h2>`;

    const evalResult = data.evaluation_result;
    if (evalResult && (evalResult['Overall feedback'] || evalResult['Pros/Strengths'] || evalResult['Cons/Weaknesses'])) {
      html += `<div class="section-feedback">`;
      if (evalResult['Overall feedback']) html += `<h3>Feedback</h3><p>${evalResult['Overall feedback']}</p>`;
      if (evalResult['Pros/Strengths']) html += `<h3>Strengths</h3><p>${evalResult['Pros/Strengths']}</p>`;
      if (evalResult['Cons/Weaknesses']) html += `<h3>Weaknesses</h3><p>${evalResult['Cons/Weaknesses']}</p>`;
      html += `</div>`;
    }

    if (data.rubric_result && data.rubric_result.length > 0) {
      const hasUserEdits = data.rubric_result.some(ri => ri.LLMScore !== undefined);
      html += `<table><thead><tr><th class="pts">Q#</th><th>Grading Criteria</th>`;
      if (hasUserEdits) {
        html += `<th class="pts">LLM Score</th><th class="pts">User Score</th><th>LLM Comments</th><th>User Comments</th>`;
      } else {
        html += `<th class="pts">Points</th><th>Comments</th>`;
      }
      html += `</tr></thead><tbody>`;
      for (const ri of data.rubric_result) {
        const effectiveScore = ri.ObtainedPoints;
        const ratio = ri.MaxPoints > 0 ? effectiveScore / ri.MaxPoints : 0;
        const cls = ratio >= 0.7 ? 'pts-good' : ratio >= 0.4 ? 'pts-partial' : 'pts-poor';
        html += `<tr><td class="pts">${ri.questionNumber}</td><td>${ri.gradingCriteria}</td>`;
        if (hasUserEdits) {
          const llmRatio = ri.MaxPoints > 0 ? (ri.LLMScore ?? ri.ObtainedPoints) / ri.MaxPoints : 0;
          const llmCls = llmRatio >= 0.7 ? 'pts-good' : llmRatio >= 0.4 ? 'pts-partial' : 'pts-poor';
          html += `<td class="pts ${llmCls}">${ri.LLMScore ?? ri.ObtainedPoints}/${ri.MaxPoints}</td>`;
          html += `<td class="pts ${cls}">${ri.ObtainedPoints}/${ri.MaxPoints}</td>`;
          html += `<td>${ri.Comments}</td>`;
          html += `<td>${ri.UserComments || '-'}</td>`;
        } else {
          html += `<td class="pts ${cls}">${ri.ObtainedPoints}/${ri.MaxPoints}</td><td>${ri.Comments}</td>`;
        }
        html += `</tr>`;
      }
      html += `</tbody></table>`;
    }
    html += `</div>`;
  }

  html += `<div class="footer">Generated by Evaluation Agent &middot; ${new Date().toLocaleDateString()}</div></body></html>`;
  return html;
}

function handleExportPdf(exec: EvalExecution) {
  const html = generatePdfContent(exec);
  const printWindow = window.open('', '_blank');
  if (!printWindow) return;
  printWindow.document.write(html);
  printWindow.document.close();
  printWindow.focus();
  setTimeout(() => printWindow.print(), 300);
}


// ============================================================================
// Detail View
// ============================================================================

function EvalDetailView({ exec: initialExec, onBack }: { exec: EvalExecution; onBack: () => void }) {
  const [exec, setExec] = useState<EvalExecution>(initialExec);
  const [showGraph, setShowGraph] = useState(false);
  const [selectedNodeId, setSelectedNodeId] = useState('');
  const [logPanelWidth, setLogPanelWidth] = useState(400);
  const isResizingRef = useRef(false);
  const [isDirty, setIsDirty] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);

  const result = exec.result;
  const summary = result?.summary;
  const sections = result?.section_evaluations || {};
  const sectionNames = Object.keys(sections);
  const finalScore = result?.final_score ?? 0;

  // ---- mutation helpers (produce a new exec with updated result) ----

  const updateSummaryField = (field: string, value: string) => {
    setExec(prev => {
      const r = { ...prev.result! };
      r.summary = { ...(r.summary || {}), [field]: value };
      return { ...prev, result: r };
    });
    setIsDirty(true);
  };

  const updateSectionEvalField = (sectionName: string, field: string, value: string) => {
    setExec(prev => {
      const r = { ...prev.result! };
      const secs = { ...(r.section_evaluations || {}) };
      const sec = { ...secs[sectionName] };
      sec.evaluation_result = { ...(sec.evaluation_result || {}), [field]: value };
      secs[sectionName] = sec;
      r.section_evaluations = secs;
      return { ...prev, result: r };
    });
    setIsDirty(true);
  };

  const updateRubricPoints = (sectionName: string, idx: number, points: number) => {
    setExec(prev => {
      const r = { ...prev.result! };
      const secs = { ...(r.section_evaluations || {}) };
      const sec = { ...secs[sectionName] };
      const items = [...(sec.rubric_result || [])];
      const item = { ...items[idx] };
      const clamped = Math.max(0, Math.min(points, item.MaxPoints));
      if (item.LLMScore === undefined) {
        item.LLMScore = item.ObtainedPoints;
      }
      item.ObtainedPoints = clamped;
      items[idx] = item;
      sec.rubric_result = items;
      sec.total_obtained = items.reduce((s, it) => s + it.ObtainedPoints, 0);
      sec.score = sec.total_max > 0 ? Math.round((sec.total_obtained / sec.total_max) * 100) : 0;
      secs[sectionName] = sec;
      r.section_evaluations = secs;
      r.final_score = computeWeightedFinalScore(secs);
      return { ...prev, result: r };
    });
    setIsDirty(true);
  };

  const updateRubricUserComment = (sectionName: string, idx: number, comment: string) => {
    setExec(prev => {
      const r = { ...prev.result! };
      const secs = { ...(r.section_evaluations || {}) };
      const sec = { ...secs[sectionName] };
      const items = [...(sec.rubric_result || [])];
      items[idx] = { ...items[idx], UserComments: comment };
      sec.rubric_result = items;
      secs[sectionName] = sec;
      r.section_evaluations = secs;
      return { ...prev, result: r };
    });
    setIsDirty(true);
  };

  // ---- save ----

  const handleSave = async () => {
    if (!exec.result) return;
    setIsSaving(true);
    setSaveMessage(null);
    try {
      const res = await fetch(`/api/eval/history/${exec.id}/result`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ result: exec.result }),
      });
      if (!res.ok) throw new Error(`Save failed: ${res.status}`);
      setIsDirty(false);
      setSaveMessage('Saved');
      setTimeout(() => setSaveMessage(null), 2000);
    } catch (err) {
      console.error('Failed to save result:', err);
      setSaveMessage('Save failed');
    } finally {
      setIsSaving(false);
    }
  };

  const handleResizeStart = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    isResizingRef.current = true;
    const startX = e.clientX;
    const startWidth = logPanelWidth;
    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizingRef.current) return;
      const delta = startX - e.clientX;
      setLogPanelWidth(Math.max(300, Math.min(800, startWidth + delta)));
    };
    const handleMouseUp = () => {
      isResizingRef.current = false;
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  }, [logPanelWidth]);

  if (showGraph) {
    const logs = selectedNodeId ? (exec.node_logs?.[selectedNodeId] || []) : [];
    return (
      <AppLayout
        title="Evaluation History"
        icon={<HistoryIcon size={20} />}
        actions={
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" onClick={() => { setShowGraph(false); setSelectedNodeId(''); }}>
              <X size={14} className="mr-1" />
              Close Graph
            </Button>
            <Button variant="outline" size="sm" onClick={onBack}>
              <ChevronLeft size={14} className="mr-1" />
              Back to List
            </Button>
          </div>
        }
      >
        <div className="h-full flex">
          <div className="flex-1 h-full">
            <EvalReactFlowGraph
              nodeStatuses={exec.node_statuses as Record<string, NodeStatus>}
              onNodeClick={setSelectedNodeId}
            />
          </div>
          {selectedNodeId && (
            <>
              <div className="w-1.5 cursor-col-resize bg-border hover:bg-primary/50 transition-colors flex items-center justify-center group" onMouseDown={handleResizeStart}>
                <GripVertical size={12} className="text-muted-foreground group-hover:text-primary" />
              </div>
              <div style={{ width: logPanelWidth }} className="h-full border-l shrink-0">
                <LogPanel
                  nodeId={selectedNodeId}
                  nodeLabel={getEvalNodeLabel(selectedNodeId)}
                  nodeStatus={(exec.node_statuses?.[selectedNodeId] || 'idle') as NodeStatus}
                  logs={logs}
                  onClose={() => setSelectedNodeId('')}
                />
              </div>
            </>
          )}
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout
      title="Evaluation History"
      icon={<HistoryIcon size={20} />}
      actions={
        <div className="flex items-center gap-2">
          {saveMessage && (
            <span className={`text-xs font-medium ${saveMessage === 'Saved' ? 'text-success' : 'text-destructive'}`}>
              {saveMessage}
            </span>
          )}
          {isDirty && (
            <Button variant="default" size="sm" onClick={handleSave} disabled={isSaving} className="gap-1.5">
              {isSaving ? <Loader2 size={14} className="animate-spin" /> : <Save size={14} />}
              Save Changes
            </Button>
          )}
          {result && (
            <Button variant="outline" size="sm" onClick={() => handleExportPdf(exec)} className="gap-1.5">
              <Download size={14} />
              Export PDF
            </Button>
          )}
          <Button variant="outline" size="sm" onClick={() => setShowGraph(true)} className="gap-1.5">
            <GitBranch size={14} />
            View Graph
          </Button>
          <Button variant="outline" size="sm" onClick={onBack}>
            <ChevronLeft size={14} className="mr-1" />
            Back to List
          </Button>
        </div>
      }
    >
      <div className="h-full overflow-auto">
        <div className="max-w-5xl mx-auto p-6 space-y-6">
          {/* Header Card */}
          <Card>
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div className="space-y-2">
                  <div className="flex items-center gap-3">
                    <Badge variant={exec.status === 'COMPLETED' ? 'default' : 'destructive'} className="text-xs">
                      {exec.status}
                    </Badge>
                    <span className="text-sm text-muted-foreground">{formatTimestamp(exec.timestamp)}</span>
                    {exec.duration_seconds != null && (
                      <span className="text-sm text-muted-foreground">({formatDuration(exec.duration_seconds)})</span>
                    )}
                  </div>
                  <h2 className="text-xl font-semibold">
                    {String(exec.config?.candidate_name || 'Unknown Candidate')}
                  </h2>
                  <p className="text-sm text-muted-foreground">
                    Rubric: {String(exec.config?.rubric_set_name || 'N/A')}
                  </p>
                  {(result?.interviewer_email || String(exec.config?.interviewer_email || '')) && (
                    <p className="text-sm text-muted-foreground">
                      Interviewer: {result?.interviewer_email || String(exec.config?.interviewer_email || '')}
                    </p>
                  )}
                </div>
                {result && <ScoreRing score={finalScore} size={90} />}
              </div>

              {sectionNames.length > 0 && (
                <div className="mt-6 space-y-3">
                  {sectionNames.map(name => {
                    const data = sections[name];
                    const Icon = SECTION_ICONS[name] || FileText;
                    return <SectionScoreBar key={name} label={name} obtained={data.total_obtained} max={data.total_max} icon={Icon} />;
                  })}
                </div>
              )}
            </CardContent>
          </Card>

          {exec.error_message && (
            <Card className="border-destructive">
              <CardContent className="p-4">
                <p className="text-sm text-destructive"><strong>Error:</strong> {exec.error_message}</p>
              </CardContent>
            </Card>
          )}

          {!result?.section_evaluations && (
            <Card>
              <CardContent className="py-12 text-center text-muted-foreground">
                <p>Detailed evaluation results are not available for this execution.</p>
                <p className="text-xs mt-1">Try viewing the workflow graph for execution logs.</p>
              </CardContent>
            </Card>
          )}

          {/* Summary */}
          {summary && (
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-base">
                  <Award size={18} className="text-primary" />
                  Overall Summary
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {(summary['Overall feedback'] !== undefined) && (
                  <div>
                    <div className="flex items-center gap-1.5 text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-1">
                      <MessageSquare size={12} /> Overall Feedback
                    </div>
                    <EditableText
                      value={summary['Overall feedback'] || ''}
                      onChange={v => updateSummaryField('Overall feedback', v)}
                    />
                  </div>
                )}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {(summary['Pros/Strengths'] !== undefined) && (
                    <div className="p-3 rounded-lg bg-success/5 border border-success/20">
                      <div className="flex items-center gap-1.5 text-xs font-semibold text-success uppercase tracking-wider mb-1">
                        <TrendingUp size={12} /> Strengths
                      </div>
                      <EditableText
                        value={summary['Pros/Strengths'] || ''}
                        onChange={v => updateSummaryField('Pros/Strengths', v)}
                      />
                    </div>
                  )}
                  {(summary['Cons/Weaknesses'] !== undefined) && (
                    <div className="p-3 rounded-lg bg-destructive/5 border border-destructive/20">
                      <div className="flex items-center gap-1.5 text-xs font-semibold text-destructive uppercase tracking-wider mb-1">
                        <TrendingDown size={12} /> Weaknesses
                      </div>
                      <EditableText
                        value={summary['Cons/Weaknesses'] || ''}
                        onChange={v => updateSummaryField('Cons/Weaknesses', v)}
                      />
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Section Details */}
          {sectionNames.length > 0 && (
            <Tabs defaultValue={sectionNames[0]}>
              <TabsList className="w-full justify-start">
                {sectionNames.map(name => {
                  const data = sections[name];
                  const pct = data.total_max > 0 ? Math.round((data.total_obtained / data.total_max) * 100) : 0;
                  return (
                    <TabsTrigger key={name} value={name} className="gap-1.5">
                      {(() => { const Icon = SECTION_ICONS[name] || FileText; return <Icon size={14} />; })()}
                      {name}
                      <Badge variant="secondary" className="ml-1 text-[10px] px-1.5 py-0">{pct}%</Badge>
                    </TabsTrigger>
                  );
                })}
              </TabsList>

              {sectionNames.map(name => {
                const data = sections[name];
                const evalResult = data.evaluation_result;
                return (
                  <TabsContent key={name} value={name}>
                    <Card>
                      <CardContent className="p-6 space-y-5">
                        {evalResult && (evalResult['Overall feedback'] !== undefined || evalResult['Pros/Strengths'] !== undefined || evalResult['Cons/Weaknesses'] !== undefined) && (
                          <div className="space-y-3">
                            {evalResult['Overall feedback'] !== undefined && (
                              <div>
                                <div className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-1">Section Feedback</div>
                                <EditableText
                                  value={evalResult['Overall feedback'] || ''}
                                  onChange={v => updateSectionEvalField(name, 'Overall feedback', v)}
                                />
                              </div>
                            )}
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                              {evalResult['Pros/Strengths'] !== undefined && (
                                <div className="p-3 rounded-lg bg-success/5 border border-success/20">
                                  <div className="flex items-center gap-1 text-xs font-semibold text-success uppercase tracking-wider mb-1"><TrendingUp size={11} /> Strengths</div>
                                  <EditableText
                                    value={evalResult['Pros/Strengths'] || ''}
                                    onChange={v => updateSectionEvalField(name, 'Pros/Strengths', v)}
                                  />
                                </div>
                              )}
                              {evalResult['Cons/Weaknesses'] !== undefined && (
                                <div className="p-3 rounded-lg bg-destructive/5 border border-destructive/20">
                                  <div className="flex items-center gap-1 text-xs font-semibold text-destructive uppercase tracking-wider mb-1"><TrendingDown size={11} /> Weaknesses</div>
                                  <EditableText
                                    value={evalResult['Cons/Weaknesses'] || ''}
                                    onChange={v => updateSectionEvalField(name, 'Cons/Weaknesses', v)}
                                  />
                                </div>
                              )}
                            </div>
                            <Separator />
                          </div>
                        )}

                        {data.rubric_result && data.rubric_result.length > 0 ? (
                          <div className="rounded-lg border overflow-hidden">
                            <table className="w-full text-sm">
                              <thead>
                                <tr className="bg-muted/50">
                                  <th className="py-2.5 px-3 text-left font-semibold text-muted-foreground w-12">Q#</th>
                                  <th className="py-2.5 px-3 text-left font-semibold text-muted-foreground">Grading Criteria</th>
                                  <th className="py-2.5 px-3 text-center font-semibold text-muted-foreground w-24">Points</th>
                                  <th className="py-2.5 px-3 text-left font-semibold text-muted-foreground">Comments</th>
                                </tr>
                              </thead>
                              <tbody>
                                {data.rubric_result.map((ri, idx) => {
                                  const ratio = ri.MaxPoints > 0 ? ri.ObtainedPoints / ri.MaxPoints : 0;
                                  const pointsColor = ratio >= 0.7 ? 'text-success' : ratio >= 0.4 ? 'text-warning' : 'text-destructive';
                                  return (
                                    <tr key={idx} className="border-t border-border hover:bg-muted/30 transition-colors">
                                      <td className="py-3 px-3 font-medium text-muted-foreground">{ri.questionNumber}</td>
                                      <td className="py-3 px-3 text-xs leading-relaxed max-w-[200px]">{ri.gradingCriteria}</td>
                                      <td className={`py-3 px-3 text-center font-semibold ${pointsColor}`}>
                                        <EditablePoints
                                          obtained={ri.ObtainedPoints}
                                          max={ri.MaxPoints}
                                          onChange={v => updateRubricPoints(name, idx, v)}
                                          llmScore={ri.LLMScore}
                                        />
                                      </td>
                                      <td className="py-3 px-3 text-xs leading-relaxed text-muted-foreground">
                                        <div className="space-y-2">
                                          <div>
                                            {ri.LLMScore !== undefined && (
                                              <span className="inline-block text-[10px] font-medium text-muted-foreground/50 uppercase tracking-wider mb-0.5">LLM Comments</span>
                                            )}
                                            <span className="text-xs text-muted-foreground leading-relaxed">{ri.Comments || <span className="italic text-muted-foreground/50">No comments</span>}</span>
                                          </div>
                                          {ri.LLMScore !== undefined && (
                                            <div className="border-t border-dashed border-primary/20 pt-1.5">
                                              <span className="inline-block text-[10px] font-medium text-primary/60 uppercase tracking-wider mb-0.5">User Comments</span>
                                              <EditableText
                                                value={ri.UserComments || ''}
                                                onChange={v => updateRubricUserComment(name, idx, v)}
                                                className="text-xs"
                                              />
                                            </div>
                                          )}
                                        </div>
                                      </td>
                                    </tr>
                                  );
                                })}
                              </tbody>
                              <tfoot>
                                <tr className="border-t-2 border-border bg-muted/30">
                                  <td className="py-2.5 px-3 font-semibold" colSpan={2}>Total</td>
                                  <td className="py-2.5 px-3 text-center font-bold">
                                    {data.total_obtained}/{data.total_max}
                                    {(() => {
                                      const hasEdits = data.rubric_result.some(ri => ri.LLMScore !== undefined);
                                      if (!hasEdits) return null;
                                      const llmTotal = data.rubric_result.reduce((s, ri) => s + (ri.LLMScore ?? ri.ObtainedPoints), 0);
                                      if (llmTotal === data.total_obtained) return null;
                                      return <div className="text-[10px] font-normal text-muted-foreground/50">LLM: {llmTotal}/{data.total_max}</div>;
                                    })()}
                                  </td>
                                  <td className="py-2.5 px-3 text-xs text-muted-foreground">
                                    Judge: {data.judge_valid ? 'Accepted' : 'Rejected'} ({data.judge_attempts} attempt{data.judge_attempts !== 1 ? 's' : ''})
                                  </td>
                                </tr>
                              </tfoot>
                            </table>
                          </div>
                        ) : (
                          <p className="text-sm text-muted-foreground text-center py-4">No rubric results available for this section.</p>
                        )}
                      </CardContent>
                    </Card>
                  </TabsContent>
                );
              })}
            </Tabs>
          )}
        </div>
      </div>
    </AppLayout>
  );
}


// ============================================================================
// List View
// ============================================================================

export default function EvalHistoryPage() {
  const [executions, setExecutions] = useState<EvalExecution[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [page, setPage] = useState(0);
  const [selectedExecution, setSelectedExecution] = useState<EvalExecution | null>(null);
  const pageSize = 5;

  const fetchExecutions = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/eval/history?limit=${pageSize}&offset=${page * pageSize}`);
      if (response.ok) {
        const data = await response.json();
        setExecutions(data.items || []);
        setTotal(data.total || 0);
      }
    } catch (err) {
      console.error('Failed to fetch eval history:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => { fetchExecutions(); }, [page]);

  const handleDelete = async (id: string) => {
    try {
      const response = await fetch(`/api/eval/history/${id}`, { method: 'DELETE' });
      if (response.ok) {
        fetchExecutions();
        if (selectedExecution?.id === id) setSelectedExecution(null);
      }
    } catch (err) {
      console.error('Failed to delete execution:', err);
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  if (selectedExecution) {
    return <EvalDetailView exec={selectedExecution} onBack={() => setSelectedExecution(null)} />;
  }

  return (
    <AppLayout
      title="Evaluation History"
      icon={<HistoryIcon size={20} />}
      actions={
        <Button variant="outline" size="sm" onClick={fetchExecutions} className="gap-1">
          <RefreshCw size={14} />
          Refresh
        </Button>
      }
    >
      <div className="h-full overflow-auto p-6">
        <div className="max-w-4xl mx-auto">
          {isLoading ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="animate-spin text-muted-foreground" size={24} />
            </div>
          ) : executions.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center text-muted-foreground">
                No evaluation executions found.
              </CardContent>
            </Card>
          ) : (
            <div className="space-y-3">
              {executions.map(exec => {
                const score = exec.result?.final_score;
                return (
                  <Card
                    key={exec.id}
                    className="cursor-pointer hover:shadow-md transition-shadow"
                    onClick={() => setSelectedExecution(exec)}
                  >
                    <CardContent className="py-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          {exec.status === 'COMPLETED' ? (
                            <CheckCircle size={20} className="text-success" />
                          ) : exec.status === 'FAILED' ? (
                            <XCircle size={20} className="text-destructive" />
                          ) : (
                            <Clock size={20} className="text-muted-foreground" />
                          )}
                          <div>
                            <div className="font-medium">
                              {String(exec.config?.candidate_name || 'Unknown Candidate')}
                            </div>
                            <div className="text-sm text-muted-foreground flex items-center gap-2">
                              <span>{formatTimestamp(exec.timestamp)}</span>
                              {exec.duration_seconds != null && (
                                <span>({formatDuration(exec.duration_seconds)})</span>
                              )}
                              <Badge variant="secondary" className="text-xs">
                                {String(exec.config?.rubric_set_name || 'N/A')}
                              </Badge>
                            </div>
                          </div>
                        </div>

                        <div className="flex items-center gap-3">
                          {score != null && (
                            <span className={`text-lg font-bold ${score >= 70 ? 'text-success' : score >= 40 ? 'text-warning' : 'text-destructive'}`}>
                              {score}%
                            </span>
                          )}
                          <Badge variant={exec.status === 'COMPLETED' ? 'default' : exec.status === 'FAILED' ? 'destructive' : 'secondary'}>
                            {exec.status}
                          </Badge>
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={e => { e.stopPropagation(); handleDelete(exec.id); }}
                          >
                            <Trash2 size={14} />
                          </Button>
                        </div>
                      </div>
                      {exec.error_message && (
                        <p className="text-sm text-destructive mt-2">{exec.error_message}</p>
                      )}
                    </CardContent>
                  </Card>
                );
              })}

              {totalPages > 1 && (
                <div className="flex items-center justify-center gap-2 pt-4">
                  <Button variant="outline" size="sm" disabled={page === 0} onClick={() => setPage(p => p - 1)}>
                    <ChevronLeft size={14} />
                  </Button>
                  <span className="text-sm text-muted-foreground">Page {page + 1} of {totalPages}</span>
                  <Button variant="outline" size="sm" disabled={page >= totalPages - 1} onClick={() => setPage(p => p + 1)}>
                    <ChevronRight size={14} />
                  </Button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
