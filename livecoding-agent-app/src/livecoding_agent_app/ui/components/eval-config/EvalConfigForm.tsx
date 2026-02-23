/**
 * Configuration form for the Evaluation Agent.
 * Handles candidate name, rubric set selection, and DBC file upload.
 * Directory paths and judge retries are managed via Eval Settings.
 */

import { useState, useEffect } from 'react';
import { Upload, Loader2 } from 'lucide-react';
import { toast } from 'sonner';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import type { EvalConfig } from '@/context/EvaluationContext';

interface RubricSetInfo {
  name: string;
  filename: string;
  sections: string[];
  total_points: Record<string, number>;
}

interface EvalConfigFormProps {
  onSubmit: (config: EvalConfig) => void;
  isEvaluating: boolean;
}

export function EvalConfigForm({ onSubmit, isEvaluating }: EvalConfigFormProps) {
  const [candidateName, setCandidateName] = useState('');
  const [selectedSet, setSelectedSet] = useState('');
  const [dbcFilePath, setDbcFilePath] = useState('');
  const [dbcFileName, setDbcFileName] = useState('');
  const [rubricSets, setRubricSets] = useState<RubricSetInfo[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isLoadingSets, setIsLoadingSets] = useState(true);

  useEffect(() => {
    fetchRubricSets();
  }, []);

  const fetchRubricSets = async () => {
    setIsLoadingSets(true);
    try {
      const response = await fetch('/api/eval/sets');
      if (response.ok) {
        const data = await response.json();
        setRubricSets(data.items || []);
        if (data.items?.length > 0 && !selectedSet) {
          setSelectedSet(data.items[0].name);
        }
      }
    } catch (err) {
      console.error('Failed to fetch rubric sets:', err);
    } finally {
      setIsLoadingSets(false);
    }
  };

  const handleDbcFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.dbc')) {
      toast.error('Please select a .dbc file');
      return;
    }

    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('/api/eval/upload-dbc', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const result = await response.json();
        setDbcFilePath(result.path);
        setDbcFileName(result.filename);
        toast.success(`Uploaded: ${result.filename}`);
      } else {
        const error = await response.json();
        toast.error(`Upload failed: ${error.detail}`);
      }
    } catch {
      toast.error('Failed to upload file');
    } finally {
      setIsUploading(false);
    }
    e.target.value = '';
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!candidateName.trim()) {
      toast.error('Please enter a candidate name');
      return;
    }
    if (!selectedSet) {
      toast.error('Please select a rubric set');
      return;
    }
    if (!dbcFilePath) {
      toast.error('Please upload a .dbc file');
      return;
    }

    onSubmit({
      candidate_name: candidateName.trim(),
      rubric_set_name: selectedSet,
      dbc_file_path: dbcFilePath,
    });
  };

  const selectedSetInfo = rubricSets.find(s => s.name === selectedSet);

  return (
    <form onSubmit={handleSubmit}>
      <Card>
        <CardHeader>
          <CardTitle>Evaluation Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Candidate Name */}
          <div className="space-y-2">
            <Label htmlFor="candidateName">Candidate Name</Label>
            <Input
              id="candidateName"
              value={candidateName}
              onChange={e => setCandidateName(e.target.value)}
              placeholder="John Doe"
              disabled={isEvaluating}
            />
          </div>

          {/* Rubric Set */}
          <div className="space-y-2">
            <Label>Rubric Set</Label>
            {isLoadingSets ? (
              <div className="flex items-center gap-2 text-muted-foreground text-sm py-2">
                <Loader2 size={14} className="animate-spin" />
                Loading sets...
              </div>
            ) : rubricSets.length === 0 ? (
              <p className="text-sm text-muted-foreground py-2">
                No rubric sets found. Add sets via the Manage Sets page.
              </p>
            ) : (
              <Select
                value={selectedSet}
                onValueChange={setSelectedSet}
                disabled={isEvaluating}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select a rubric set" />
                </SelectTrigger>
                <SelectContent>
                  {rubricSets.map(set => (
                    <SelectItem key={set.name} value={set.name}>
                      <span className="flex items-center gap-2">
                        {set.name}
                        <span className="text-xs text-muted-foreground">
                          ({set.sections.join(', ')})
                        </span>
                      </span>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
            {selectedSetInfo && (
              <div className="text-xs text-muted-foreground mt-1">
                Sections: {selectedSetInfo.sections.join(', ')} |
                Points: {Object.entries(selectedSetInfo.total_points).map(([k, v]) => `${k}: ${v}`).join(', ')}
              </div>
            )}
          </div>

          {/* DBC File Upload */}
          <div className="space-y-2">
            <Label>DBC File</Label>
            <div className="flex items-center gap-3">
              <label className={`inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-medium border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground h-9 px-4 cursor-pointer transition-colors ${(isEvaluating || isUploading) ? 'pointer-events-none opacity-50' : ''}`}>
                {isUploading ? (
                  <Loader2 size={16} className="animate-spin" />
                ) : (
                  <Upload size={16} />
                )}
                {isUploading ? 'Uploading...' : 'Upload .dbc'}
                <input
                  type="file"
                  accept=".dbc"
                  onChange={handleDbcFileChange}
                  disabled={isEvaluating || isUploading}
                  className="sr-only"
                />
              </label>
              {dbcFileName && (
                <span className="text-sm text-muted-foreground">{dbcFileName}</span>
              )}
            </div>
          </div>

          {/* Submit */}
          <Button
            type="submit"
            className="w-full"
            disabled={isEvaluating || isUploading || !candidateName || !selectedSet || !dbcFilePath}
          >
            {isEvaluating ? (
              <>
                <Loader2 size={16} className="animate-spin mr-2" />
                Evaluating...
              </>
            ) : (
              'Start Evaluation'
            )}
          </Button>
        </CardContent>
      </Card>
    </form>
  );
}

export default EvalConfigForm;
