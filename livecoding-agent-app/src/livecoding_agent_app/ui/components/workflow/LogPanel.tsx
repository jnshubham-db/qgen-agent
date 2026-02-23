/**
 * Log panel component for displaying SSE events per node.
 * Uses pre-accumulated logs from GenerationContext for efficient filtering.
 */

import { useMemo } from 'react';
import { X, Terminal, Loader2, ExternalLink, Code, Brain, CheckCircle, XCircle, AlertCircle, Play, Wrench, Clock, Zap } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';
import type { StreamingEvent, NodeStatus } from './types';

interface LogPanelProps {
  nodeId: string;
  nodeLabel: string;
  nodeStatus: NodeStatus;
  logs: StreamingEvent[];
  onClose: () => void;
  title?: string;
}

function getEventIcon(eventType: string) {
  if (eventType.includes('llm_thinking')) return Brain;
  if (eventType.includes('llm')) return Zap;
  if (eventType.includes('tool')) return Wrench;
  if (eventType.includes('question')) return Code;
  if (eventType.includes('error')) return XCircle;
  if (eventType.includes('success') || eventType.includes('end') || eventType.includes('complete')) return CheckCircle;
  if (eventType.includes('start')) return Play;
  if (eventType.includes('validation') || eventType.includes('running')) return Clock;
  return Terminal;
}

function getEventBadgeVariant(eventType: string): 'default' | 'success' | 'destructive' | 'warning' | 'info' | 'secondary' {
  if (eventType.includes('error')) return 'destructive';
  if (eventType.includes('end') || eventType.includes('complete') || eventType.includes('success')) return 'success';
  if (eventType.includes('start') || eventType.includes('running') || eventType.includes('call')) return 'info';
  if (eventType.includes('retry') || eventType.includes('fix') || eventType.includes('thinking')) return 'warning';
  if (eventType.includes('question') || eventType.includes('notebook') || eventType.includes('result')) return 'success';
  if (eventType.includes('response')) return 'default';
  return 'secondary';
}

function formatTimestamp(timestamp: string): string {
  try {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
    });
  } catch {
    return timestamp;
  }
}

/**
 * Format content string, handling \n characters as real newlines.
 */
function formatContent(content: string): string {
  // Replace escaped newlines with actual newlines
  return content.replace(/\\n/g, '\n');
}

/**
 * Format metadata value for display, handling nested objects and newlines.
 */
function formatMetadataValue(value: unknown): string {
  if (value === null || value === undefined) return 'null';
  if (typeof value === 'string') {
    return formatContent(value);
  }
  if (typeof value === 'object') {
    // For objects/arrays, stringify with indentation
    const str = JSON.stringify(value, null, 2);
    return formatContent(str);
  }
  return String(value);
}

/**
 * Get the main content for an event, handling newlines properly.
 */
function getEventContent(log: StreamingEvent): string {
  let content = log.content || 'Processing...';
  // Handle escaped newlines
  content = formatContent(content);
  return content;
}

/**
 * Threshold for making content collapsible
 */
const COLLAPSE_THRESHOLD = 500;

/**
 * Check if content should be collapsible based on length
 */
function shouldCollapse(content: string | null | undefined): boolean {
  if (!content) return false;
  return content.length > COLLAPSE_THRESHOLD;
}

/**
 * Get a summary label for collapsible content
 */
function getContentSummary(eventType: string, content: string): string {
  const charCount = content.length;
  const lineCount = content.split('\n').length;
  
  // Get appropriate emoji/label based on event type
  if (eventType.includes('thinking')) return `💭 Reasoning (${charCount} chars, ${lineCount} lines)`;
  if (eventType.includes('response')) return `📝 Response (${charCount} chars, ${lineCount} lines)`;
  if (eventType.includes('error')) return `❌ Error details (${charCount} chars)`;
  if (eventType.includes('code') || eventType.includes('fix')) return `💻 Code (${charCount} chars, ${lineCount} lines)`;
  if (eventType.includes('validation')) return `✓ Validation output (${charCount} chars)`;
  if (eventType.includes('tool')) return `🔧 Tool output (${charCount} chars)`;
  
  return `📄 Content (${charCount} chars, ${lineCount} lines)`;
}

/**
 * Fields to exclude from metadata display (shown elsewhere or not useful)
 * URL fields are rendered as clickable links separately
 */
const METADATA_EXCLUDE_FIELDS = ['run_url', 'workspace_url', 'event_id'];

/**
 * Get filtered metadata fields for display.
 */
function getDisplayableMetadata(metadata: Record<string, unknown> | undefined): [string, unknown][] {
  if (!metadata) return [];
  return Object.entries(metadata).filter(([key]) => !METADATA_EXCLUDE_FIELDS.includes(key));
}

export function LogPanel({ nodeId, nodeLabel, nodeStatus, logs, onClose, title }: LogPanelProps) {
  // Logs are pre-filtered by GenerationContext, just use them directly
  const filteredLogs = logs;
  
  // Count logs by type for summary
  const logCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    filteredLogs.forEach(log => {
      counts[log.event_type] = (counts[log.event_type] || 0) + 1;
    });
    return counts;
  }, [filteredLogs]);
  
  // Calculate duration if we have start and end events
  const duration = useMemo(() => {
    const startEvent = filteredLogs.find(l => l.event_type === 'node_start' || l.event_type === 'workflow_start');
    const endEvent = filteredLogs.find(l => l.event_type === 'node_end' || l.event_type === 'workflow_end');
    if (startEvent && endEvent) {
      const start = new Date(startEvent.timestamp).getTime();
      const end = new Date(endEvent.timestamp).getTime();
      const diff = (end - start) / 1000;
      if (diff < 60) return `${diff.toFixed(1)}s`;
      return `${Math.floor(diff / 60)}m ${Math.floor(diff % 60)}s`;
    }
    return null;
  }, [filteredLogs]);
  
  return (
    <div
      className={cn(
        'bg-card border-l transition-all duration-500 ease-in-out flex flex-col overflow-hidden',
        'w-full h-full animate-slide-in-right'
      )}
    >
      {/* Header */}
      <div className="p-4 border-b flex items-center justify-between bg-muted/50">
        <div className="flex items-center gap-2">
          <Terminal size={18} className="text-primary" />
          <span className="font-mono font-bold">{title || 'Live Coding Agent Logs'}</span>
        </div>
        <Button variant="ghost" size="icon" onClick={onClose}>
          <X size={18} />
        </Button>
      </div>
      
      {/* Node Info */}
      <div className="p-4 bg-muted/30 border-b">
        <h3 className="font-semibold flex items-center gap-2">
          {nodeLabel}
          <span className="text-xs text-muted-foreground font-mono">({nodeId})</span>
        </h3>
        <div className="mt-2 flex items-center gap-2 text-xs flex-wrap">
          <span className="text-muted-foreground">Status:</span>
          <Badge
            variant={
              nodeStatus === 'success' ? 'success' :
              nodeStatus === 'error' ? 'destructive' :
              nodeStatus === 'running' ? 'info' :
              nodeStatus === 'retrying' ? 'warning' :
              'secondary'
            }
          >
            {nodeStatus.toUpperCase()}
          </Badge>
          <span className="text-muted-foreground ml-2">Events:</span>
          <span className="font-mono">{filteredLogs.length}</span>
          {duration && (
            <>
              <span className="text-muted-foreground ml-2">Duration:</span>
              <span className="font-mono text-primary">{duration}</span>
            </>
          )}
        </div>
        
        {/* Quick stats */}
        {Object.keys(logCounts).length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1">
            {Object.entries(logCounts).slice(0, 6).map(([type, count]) => (
              <Badge key={type} variant="outline" className="text-[9px] px-1.5 py-0">
                {type.replace(/_/g, ' ')}: {count}
              </Badge>
            ))}
          </div>
        )}
      </div>
      
      {/* Logs */}
      <ScrollArea className="flex-1 p-4">
        <div className="space-y-3 font-mono text-xs">
          {filteredLogs.length === 0 ? (
            <div className="text-muted-foreground italic p-4 text-center">
              <Terminal size={32} className="mx-auto mb-2 opacity-30" />
              <p>No logs generated for this step yet...</p>
              <p className="text-[10px] mt-1">Logs will appear here as the agent runs.</p>
            </div>
          ) : (
            filteredLogs.map((log) => {
              const EventIcon = getEventIcon(log.event_type);
              const hasLink = log.metadata?.run_url;
              
              return (
                <div
                  key={log.event_id}
                  className="flex gap-3 animate-in fade-in slide-in-from-left-2 duration-300 pb-3 border-b border-border/30 last:border-0"
                >
                  <span className="text-muted-foreground shrink-0 tabular-nums">
                    {formatTimestamp(log.timestamp)}
                  </span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <Badge
                        variant={getEventBadgeVariant(log.event_type)}
                        className="text-[10px] shrink-0"
                      >
                        <EventIcon size={10} className="mr-1" />
                        {log.event_type.toUpperCase().replace(/_/g, ' ')}
                      </Badge>
                      {log.node_name && log.node_name !== nodeId && (
                        <span className="text-[9px] text-muted-foreground bg-muted px-1.5 py-0.5 rounded">
                          {log.node_name}
                        </span>
                      )}
                    </div>
                    
                    {/* Main content - collapsible for any content > 500 chars (full content shown, never truncated) */}
                    {shouldCollapse(log.content) ? (
                      <details className="mt-1.5" open={log.event_type === 'llm_thinking'}>
                        <summary className="text-muted-foreground cursor-pointer hover:text-foreground text-[10px] select-none">
                          {getContentSummary(log.event_type, log.content!)} - Click to expand
                        </summary>
                        <pre className="mt-1 p-2 bg-muted rounded text-[10px] whitespace-pre-wrap leading-relaxed overflow-x-auto max-h-[60vh] overflow-y-auto">
                          {getEventContent(log)}
                        </pre>
                      </details>
                    ) : (
                      <pre className="text-foreground/80 mt-1.5 break-words leading-relaxed whitespace-pre-wrap">
                        {getEventContent(log)}
                      </pre>
                    )}
                    
                    {/* Show Databricks links (job run URLs and workspace URLs) */}
                    {(hasLink || log.metadata?.workspace_url) && (
                      <div className="flex flex-wrap gap-2 mt-2">
                        {hasLink && (
                          <a
                            href={log.metadata.run_url as string}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-primary hover:underline text-[10px] bg-primary/10 px-2 py-1 rounded"
                          >
                            <ExternalLink size={10} />
                            View Job Run
                          </a>
                        )}
                        {log.metadata?.workspace_url && (
                          <a
                            href={log.metadata.workspace_url as string}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-primary hover:underline text-[10px] bg-primary/10 px-2 py-1 rounded"
                          >
                            <ExternalLink size={10} />
                            Open Notebook
                          </a>
                        )}
                      </div>
                    )}
                    
                    {/* Plain metadata display - formatted as readable key-value pairs */}
                    {(() => {
                      const displayableMetadata = getDisplayableMetadata(log.metadata);
                      if (displayableMetadata.length === 0) return null;
                      
                      return (
                        <div className="mt-2 space-y-1.5">
                          {displayableMetadata.map(([key, value]) => {
                            const formattedValue = formatMetadataValue(value);
                            const isMultiline = formattedValue.includes('\n');
                            const isLongValue = formattedValue.length > COLLAPSE_THRESHOLD;
                            const isMediumValue = formattedValue.length > 100;
                            
                            return (
                              <div key={key} className="text-[10px]">
                                <span className="text-muted-foreground font-medium">{key}:</span>
                                {isLongValue ? (
                                  // Long values (>500 chars) - collapsible
                                  <details className="mt-0.5">
                                    <summary className="text-muted-foreground cursor-pointer hover:text-foreground select-none">
                                      📎 {formattedValue.length} chars - Click to expand
                                    </summary>
                                    <pre className="mt-1 p-2 bg-muted/50 rounded whitespace-pre-wrap leading-relaxed text-foreground/80 overflow-x-auto max-h-[40vh] overflow-y-auto">
                                      {formattedValue}
                                    </pre>
                                  </details>
                                ) : isMultiline || isMediumValue ? (
                                  // Medium values or multiline - show in block but not collapsible
                                  <pre className="mt-0.5 p-2 bg-muted/50 rounded whitespace-pre-wrap leading-relaxed text-foreground/80 overflow-x-auto">
                                    {formattedValue}
                                  </pre>
                                ) : (
                                  // Short values - inline
                                  <span className="ml-1.5 text-foreground/80">{formattedValue}</span>
                                )}
                              </div>
                            );
                          })}
                        </div>
                      );
                    })()}
                  </div>
                </div>
              );
            })
          )}
          
          {nodeStatus === 'running' && (
            <div className="flex items-center gap-2 text-primary animate-pulse mt-4 justify-center py-2">
              <Loader2 size={14} className="animate-spin" />
              <span>Processing...</span>
            </div>
          )}
        </div>
      </ScrollArea>
    </div>
  );
}

export default LogPanel;
