import { useState, useEffect } from 'react';
import {
  FileJson,
  Plus,
  Trash2,
  Upload,
  Loader2,
  RefreshCw,
  Edit,
  Eye,
  X,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import { toast } from 'sonner';

import { AppLayout } from '@/components/layout';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Textarea } from '@/components/ui/textarea';

interface RubricSetInfo {
  name: string;
  filename: string;
  sections: string[];
  total_points: Record<string, number>;
}

const PAGE_SIZE = 10;

export default function EvalSetsPage() {
  const [sets, setSets] = useState<RubricSetInfo[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [viewingSet, setViewingSet] = useState<{ name: string; data: Record<string, unknown> } | null>(null);
  const [editingSet, setEditingSet] = useState<{ name: string; data: string } | null>(null);

  const [newName, setNewName] = useState('');
  const [newData, setNewData] = useState('');

  const fetchSets = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/eval/sets?limit=${PAGE_SIZE}&offset=${page * PAGE_SIZE}`);
      if (response.ok) {
        const data = await response.json();
        setSets(data.items || []);
        setTotal(data.total || 0);
      }
    } catch (err) {
      console.error('Failed to fetch sets:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => { fetchSets(); }, [page]);

  const handleCreate = async () => {
    if (!newName.trim()) {
      toast.error('Please enter a name');
      return;
    }

    let parsed;
    try {
      parsed = JSON.parse(newData);
    } catch {
      toast.error('Invalid JSON data');
      return;
    }

    try {
      const response = await fetch('/api/eval/sets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: newName.trim(), data: parsed }),
      });

      if (response.ok) {
        toast.success(`Created rubric set: ${newName}`);
        setShowCreate(false);
        setNewName('');
        setNewData('');
        fetchSets();
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to create set');
      }
    } catch {
      toast.error('Failed to create set');
    }
  };

  const handleDelete = async (name: string) => {
    if (!confirm(`Delete rubric set "${name}"?`)) return;

    try {
      const response = await fetch(`/api/eval/sets/${name}`, { method: 'DELETE' });
      if (response.ok) {
        toast.success(`Deleted: ${name}`);
        fetchSets();
      } else {
        toast.error('Failed to delete set');
      }
    } catch {
      toast.error('Failed to delete set');
    }
  };

  const handleView = async (name: string) => {
    try {
      const response = await fetch(`/api/eval/sets/${name}`);
      if (response.ok) {
        const data = await response.json();
        setViewingSet({ name: data.name, data: data.data });
      }
    } catch {
      toast.error('Failed to load set');
    }
  };

  const handleEdit = async (name: string) => {
    try {
      const response = await fetch(`/api/eval/sets/${name}`);
      if (response.ok) {
        const data = await response.json();
        setEditingSet({ name: data.name, data: JSON.stringify(data.data, null, 2) });
      }
    } catch {
      toast.error('Failed to load set');
    }
  };

  const handleSaveEdit = async () => {
    if (!editingSet) return;

    let parsed;
    try {
      parsed = JSON.parse(editingSet.data);
    } catch {
      toast.error('Invalid JSON');
      return;
    }

    try {
      const response = await fetch(`/api/eval/sets/${editingSet.name}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ data: parsed }),
      });

      if (response.ok) {
        toast.success(`Updated: ${editingSet.name}`);
        setEditingSet(null);
        fetchSets();
      } else {
        toast.error('Failed to update set');
      }
    } catch {
      toast.error('Failed to update set');
    }
  };

  const handleJsonFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (evt) => {
      try {
        const content = evt.target?.result as string;
        JSON.parse(content);
        setNewData(content);
        setNewName((prev) => prev || file.name.replace('.json', ''));
        setShowCreate(true);
        toast.success('File loaded');
      } catch {
        toast.error('Invalid JSON file');
      }
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  const totalPages = Math.ceil(total / PAGE_SIZE);

  // View dialog
  if (viewingSet) {
    return (
      <AppLayout
        title="View Rubric Set"
        icon={<FileJson size={20} />}
        actions={
          <Button variant="outline" size="sm" onClick={() => setViewingSet(null)}>
            <X size={14} className="mr-1" />
            Close
          </Button>
        }
      >
        <div className="h-full overflow-auto p-6">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-xl font-bold mb-4">{viewingSet.name}</h2>
            <pre className="bg-muted p-4 rounded-lg overflow-auto text-sm max-h-[calc(100vh-200px)]">
              {JSON.stringify(viewingSet.data, null, 2)}
            </pre>
          </div>
        </div>
      </AppLayout>
    );
  }

  // Edit dialog
  if (editingSet) {
    return (
      <AppLayout
        title="Edit Rubric Set"
        icon={<FileJson size={20} />}
        actions={
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={() => setEditingSet(null)}>Cancel</Button>
            <Button size="sm" onClick={handleSaveEdit}>Save</Button>
          </div>
        }
      >
        <div className="h-full overflow-auto p-6">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-xl font-bold mb-4">Editing: {editingSet.name}</h2>
            <Textarea
              value={editingSet.data}
              onChange={e => setEditingSet({ ...editingSet, data: e.target.value })}
              className="font-mono text-sm min-h-[calc(100vh-250px)]"
            />
          </div>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout
      title="Manage Rubric Sets"
      icon={<FileJson size={20} />}
      actions={
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={fetchSets} className="gap-1">
            <RefreshCw size={14} />
            Refresh
          </Button>
          <label className="inline-flex items-center justify-center gap-1 whitespace-nowrap rounded-md text-sm font-medium border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground h-8 px-3 cursor-pointer transition-colors">
            <Upload size={14} />
            Upload JSON
            <input type="file" accept=".json" onChange={handleJsonFileChange} className="sr-only" />
          </label>
          <Button size="sm" onClick={() => setShowCreate(!showCreate)} className="gap-1">
            <Plus size={14} />
            Add Set
          </Button>
        </div>
      }
    >
      <div className="h-full overflow-auto p-6">
        <div className="max-w-4xl mx-auto space-y-4">
          {/* Create Form */}
          {showCreate && (
            <Card className="border-primary">
              <CardHeader>
                <CardTitle className="text-lg">Create New Rubric Set</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Name</Label>
                  <Input
                    value={newName}
                    onChange={e => setNewName(e.target.value)}
                    placeholder="set_7"
                  />
                </div>

                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <Label>Rubric JSON</Label>
                    <label className="inline-flex items-center justify-center gap-1 whitespace-nowrap rounded-md text-xs font-medium border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground h-8 px-3 cursor-pointer transition-colors">
                      <Upload size={12} />
                      Upload JSON
                      <input type="file" accept=".json" onChange={handleJsonFileChange} className="sr-only" />
                    </label>
                  </div>
                  <Textarea
                    value={newData}
                    onChange={e => setNewData(e.target.value)}
                    placeholder='{"SQL": {...}, "Python": {...}, "Spark": {...}}'
                    className="font-mono text-sm min-h-[200px]"
                  />
                </div>

                <div className="flex gap-2">
                  <Button onClick={handleCreate}>Create</Button>
                  <Button variant="outline" onClick={() => { setShowCreate(false); setNewName(''); setNewData(''); }}>
                    Cancel
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Sets List */}
          {isLoading ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="animate-spin text-muted-foreground" size={24} />
            </div>
          ) : sets.length === 0 ? (
            <Card>
              <CardContent className="py-12 text-center text-muted-foreground">
                No rubric sets found. Click "Add Set" to create one.
              </CardContent>
            </Card>
          ) : (
            <div className="space-y-3">
              {sets.map(set => (
                <Card key={set.name} className="hover:shadow-sm transition-shadow">
                  <CardContent className="py-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-medium flex items-center gap-2">
                          <FileJson size={16} className="text-primary" />
                          {set.name}
                        </div>
                        <div className="text-sm text-muted-foreground mt-1 flex items-center gap-2">
                          {set.sections.map(section => (
                            <Badge key={section} variant="secondary" className="text-xs">
                              {section}: {set.total_points[section] || 0}pts
                            </Badge>
                          ))}
                        </div>
                      </div>

                      <div className="flex items-center gap-1">
                        <Button variant="ghost" size="sm" onClick={() => handleView(set.name)}>
                          <Eye size={14} />
                        </Button>
                        <Button variant="ghost" size="sm" onClick={() => handleEdit(set.name)}>
                          <Edit size={14} />
                        </Button>
                        <Button variant="ghost" size="sm" onClick={() => handleDelete(set.name)}>
                          <Trash2 size={14} className="text-destructive" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}

              {totalPages > 1 && (
                <div className="flex items-center justify-center gap-2 pt-4">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={page === 0}
                    onClick={() => setPage(p => p - 1)}
                  >
                    <ChevronLeft size={14} />
                  </Button>
                  <span className="text-sm text-muted-foreground">
                    Page {page + 1} of {totalPages}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={page >= totalPages - 1}
                    onClick={() => setPage(p => p + 1)}
                  >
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
