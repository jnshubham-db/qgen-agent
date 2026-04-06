/**
 * Configuration form component for agent settings.
 */

import { useState } from 'react';
import { Plus, Trash2, Sliders, Play, Database, Code, Zap } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import type { AgentConfig } from '@/components/workflow/types';

// Points per difficulty level
const DIFFICULTY_POINTS: Record<string, number> = {
  easy: 20,
  medium: 30,
  hard: 40,
};

const DIFFICULTY_OPTIONS = [
  { value: 'easy', label: 'Easy', color: 'text-green-600' },
  { value: 'medium', label: 'Medium', color: 'text-yellow-600' },
  { value: 'hard', label: 'Hard', color: 'text-red-600' },
] as const;

interface ConfigFormProps {
  initialConfig: AgentConfig;
  onSubmit: (config: AgentConfig) => void;
  isGenerating: boolean;
}

const DEFAULT_CONFIG: AgentConfig = {
  dataset: {
    domain: 'ecommerce',
    description: 'E-commerce platform with customer orders, products, and transactions.',
    output_path: '/Volumes/livecoding_agent/livecoding_agent/datasets',
    large_table_rows: 1000000,
    small_table_rows: 10000,
    complex_dataset: true,
    generate_third_table: false,
  },
  sql_questions: {
    difficulties: [
      { level: 'easy', points: 20 },
      { level: 'medium', points: 30 },
      { level: 'hard', points: 50 },
    ],
  },
  python_questions: {
    difficulties: [
      { level: 'easy', points: 25 },
      { level: 'medium', points: 40 },
    ],
  },
  spark_questions: {
    difficulties: [{ level: 'medium', points: 100 }],
  },
  output_dir_local: './output',
  output_dir_databricks: '/Workspace/Shared/livecoding_agent/output',
};

export function ConfigForm({ initialConfig = DEFAULT_CONFIG, onSubmit, isGenerating }: ConfigFormProps) {
  const [config, setConfig] = useState<AgentConfig>(initialConfig);
  const [activeTab, setActiveTab] = useState('dataset');
  
  const handleDatasetChange = (field: keyof AgentConfig['dataset'], value: unknown) => {
    setConfig(prev => ({
      ...prev,
      dataset: { ...prev.dataset, [field]: value },
    }));
  };
  
  const handleDifficultyChange = (
    section: 'sql_questions' | 'python_questions' | 'spark_questions',
    index: number,
    level: string
  ) => {
    setConfig(prev => {
      const newDifficulties = [...prev[section].difficulties];
      newDifficulties[index] = { 
        level: level as 'easy' | 'medium' | 'hard', 
        points: DIFFICULTY_POINTS[level] || 30 
      };
      return {
        ...prev,
        [section]: { ...prev[section], difficulties: newDifficulties },
      };
    });
  };
  
  const addDifficulty = (section: 'sql_questions' | 'python_questions' | 'spark_questions') => {
    setConfig(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        difficulties: [...prev[section].difficulties, { level: 'medium', points: DIFFICULTY_POINTS.medium }],
      },
    }));
  };
  
  const removeDifficulty = (
    section: 'sql_questions' | 'python_questions' | 'spark_questions',
    index: number
  ) => {
    setConfig(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        difficulties: prev[section].difficulties.filter((_, i) => i !== index),
      },
    }));
  };
  
  const totalQuestions =
    config.sql_questions.difficulties.length +
    config.python_questions.difficulties.length +
    config.spark_questions.difficulties.length;
  
  return (
    <Card className="h-full flex flex-col">
      <CardHeader className="border-b bg-muted/30">
        <CardTitle className="flex items-center gap-2">
          <Sliders size={20} className="text-primary" />
          Configuration
        </CardTitle>
        <div className="flex gap-2 mt-2">
          <Badge variant="outline">
            <Database size={12} className="mr-1" />
            {config.sql_questions.difficulties.length} SQL
          </Badge>
          <Badge variant="outline">
            <Code size={12} className="mr-1" />
            {config.python_questions.difficulties.length} Python
          </Badge>
          <Badge variant="outline">
            <Zap size={12} className="mr-1" />
            {config.spark_questions.difficulties.length} Spark
          </Badge>
        </div>
      </CardHeader>
      
      <CardContent className="flex-1 overflow-auto p-0">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="w-full justify-start rounded-none border-b px-4 py-6">
            <TabsTrigger value="dataset">Dataset</TabsTrigger>
            <TabsTrigger value="questions">Questions</TabsTrigger>
            <TabsTrigger value="output">Output</TabsTrigger>
          </TabsList>
          
          {/* Dataset Tab */}
          <TabsContent value="dataset" className="p-6 space-y-4">
            <div>
              <Label htmlFor="domain">Domain</Label>
              <Input
                id="domain"
                value={config.dataset.domain}
                onChange={(e) => handleDatasetChange('domain', e.target.value)}
                placeholder="e.g., ecommerce, healthcare, finance"
              />
            </div>
            
            <div>
              <Label htmlFor="description">Description</Label>
              <Textarea
                id="description"
                rows={3}
                value={config.dataset.description}
                onChange={(e) => handleDatasetChange('description', e.target.value)}
                placeholder="Describe the dataset..."
              />
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="large_rows">Large Table Rows</Label>
                <Input
                  id="large_rows"
                  type="number"
                  value={config.dataset.large_table_rows}
                  onChange={(e) => handleDatasetChange('large_table_rows', parseInt(e.target.value) || 0)}
                />
              </div>
              <div>
                <Label htmlFor="small_rows">Small Table Rows</Label>
                <Input
                  id="small_rows"
                  type="number"
                  value={config.dataset.small_table_rows}
                  onChange={(e) => handleDatasetChange('small_table_rows', parseInt(e.target.value) || 0)}
                />
              </div>
            </div>
            
            <div className="flex items-center gap-6 pt-2">
              <label className="flex items-center gap-2 cursor-pointer">
                <Switch
                  checked={config.dataset.complex_dataset}
                  onCheckedChange={(checked) => handleDatasetChange('complex_dataset', checked)}
                />
                <span className="text-sm">Complex Dataset</span>
              </label>
              <label className="flex items-center gap-2 cursor-pointer">
                <Switch
                  checked={config.dataset.generate_third_table}
                  onCheckedChange={(checked) => handleDatasetChange('generate_third_table', checked)}
                />
                <span className="text-sm">Generate 3rd Table</span>
              </label>
            </div>
          </TabsContent>
          
          {/* Questions Tab */}
          <TabsContent value="questions" className="p-6 space-y-6">
            {/* SQL Questions */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h3 className="text-sm font-semibold uppercase tracking-wide text-blue-500 flex items-center gap-2">
                  <Database size={16} />
                  SQL Questions
                </h3>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => addDifficulty('sql_questions')}
                >
                  <Plus size={14} className="mr-1" /> Add
                </Button>
              </div>
              <div className="space-y-2">
                {config.sql_questions.difficulties.map((diff, idx) => (
                  <div key={idx} className="flex gap-2 items-center">
                    <span className="text-xs text-muted-foreground w-8">Q{idx + 1}</span>
                    <Select value={diff.level} onValueChange={(val) => handleDifficultyChange('sql_questions', idx, val)}>
                      <SelectTrigger className="flex-1 h-9">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {DIFFICULTY_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            <span className={opt.color}>{opt.label}</span>
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <span className="text-sm font-medium text-primary w-16 text-right">
                      {DIFFICULTY_POINTS[diff.level]} pts
                    </span>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="text-muted-foreground hover:text-destructive"
                      onClick={() => removeDifficulty('sql_questions', idx)}
                    >
                      <Trash2 size={16} />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
            
            {/* Python Questions */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h3 className="text-sm font-semibold uppercase tracking-wide text-yellow-500 flex items-center gap-2">
                  <Code size={16} />
                  Python Questions
                </h3>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => addDifficulty('python_questions')}
                >
                  <Plus size={14} className="mr-1" /> Add
                </Button>
              </div>
              <div className="space-y-2">
                {config.python_questions.difficulties.map((diff, idx) => (
                  <div key={idx} className="flex gap-2 items-center">
                    <span className="text-xs text-muted-foreground w-8">Q{idx + 1}</span>
                    <Select value={diff.level} onValueChange={(val) => handleDifficultyChange('python_questions', idx, val)}>
                      <SelectTrigger className="flex-1 h-9">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {DIFFICULTY_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            <span className={opt.color}>{opt.label}</span>
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <span className="text-sm font-medium text-primary w-16 text-right">
                      {DIFFICULTY_POINTS[diff.level]} pts
                    </span>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="text-muted-foreground hover:text-destructive"
                      onClick={() => removeDifficulty('python_questions', idx)}
                    >
                      <Trash2 size={16} />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
            
            {/* Spark Questions */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h3 className="text-sm font-semibold uppercase tracking-wide text-orange-500 flex items-center gap-2">
                  <Zap size={16} />
                  Spark Questions
                </h3>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => addDifficulty('spark_questions')}
                >
                  <Plus size={14} className="mr-1" /> Add
                </Button>
              </div>
              <div className="space-y-2">
                {config.spark_questions.difficulties.map((diff, idx) => (
                  <div key={idx} className="flex gap-2 items-center">
                    <span className="text-xs text-muted-foreground w-8">Q{idx + 1}</span>
                    <Select value={diff.level} onValueChange={(val) => handleDifficultyChange('spark_questions', idx, val)}>
                      <SelectTrigger className="flex-1 h-9">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {DIFFICULTY_OPTIONS.map((opt) => (
                          <SelectItem key={opt.value} value={opt.value}>
                            <span className={opt.color}>{opt.label}</span>
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <span className="text-sm font-medium text-primary w-16 text-right">
                      {DIFFICULTY_POINTS[diff.level]} pts
                    </span>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="text-muted-foreground hover:text-destructive"
                      onClick={() => removeDifficulty('spark_questions', idx)}
                    >
                      <Trash2 size={16} />
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>
          
          {/* Output Tab */}
          <TabsContent value="output" className="p-6 space-y-4">
            <div>
              <Label htmlFor="output_path">Dataset Output Path (Databricks Volume)</Label>
              <Input
                id="output_path"
                value={config.dataset.output_path}
                onChange={(e) => handleDatasetChange('output_path', e.target.value)}
                placeholder="/Volumes/..."
              />
            </div>
            
            <div>
              <Label htmlFor="output_databricks">Databricks Workspace Output</Label>
              <Input
                id="output_databricks"
                value={config.output_dir_databricks}
                onChange={(e) => setConfig(prev => ({ ...prev, output_dir_databricks: e.target.value }))}
                placeholder="/Workspace/Shared/..."
              />
            </div>
          </TabsContent>
        </Tabs>
      </CardContent>
      
      {/* Submit Button */}
      <div className="p-4 border-t bg-muted/30">
        <Button
          onClick={() => onSubmit(config)}
          disabled={isGenerating || totalQuestions === 0}
          className={cn(
            'w-full',
            isGenerating && 'opacity-50 cursor-not-allowed'
          )}
        >
          {isGenerating ? (
            <>
              <span className="animate-pulse">Generation In Progress...</span>
            </>
          ) : (
            <>
              <Play size={16} className="mr-2" />
              Start Generation ({totalQuestions} questions)
            </>
          )}
        </Button>
      </div>
    </Card>
  );
}

export default ConfigForm;
