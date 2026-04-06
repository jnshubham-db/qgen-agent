import { useState, useEffect } from "react";
import { Settings as SettingsIcon, Save, Sun, Moon, Monitor, FolderOpen, Loader2, Bug, Database, FileCode } from "lucide-react";
import { toast } from "sonner";

import { AppLayout } from "@/components/layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { useTheme } from "@/hooks/useTheme";

interface EvalConfigData {
  workspace_base_path: string;
  volume_base_path: string;
  max_judge_retries: number;
  debug_mode: boolean;
  rubric_sets_path: string;
  dest_dir: string;
  history_path: string;
  results_path: string;
}

export default function EvalSettingsPage() {
  const { theme, setTheme } = useTheme();
  const [config, setConfig] = useState<EvalConfigData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    fetch("/api/eval/config")
      .then(res => res.json())
      .then(data => {
        setConfig(data);
        setIsLoading(false);
      })
      .catch(err => {
        console.error("Failed to load eval config:", err);
        setIsLoading(false);
      });
  }, []);

  const handleSave = async () => {
    if (!config) return;

    setIsSaving(true);
    try {
      const response = await fetch("/api/eval/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          workspace_base_path: config.workspace_base_path,
          volume_base_path: config.volume_base_path,
          max_judge_retries: config.max_judge_retries,
          debug_mode: config.debug_mode,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to save settings");
      }

      const updated = await response.json();
      setConfig(updated);
      toast.success("Eval settings saved successfully!");
    } catch (err) {
      toast.error("Failed to save settings: " + (err instanceof Error ? err.message : "Unknown error"));
    } finally {
      setIsSaving(false);
    }
  };

  const updateField = (field: keyof EvalConfigData, value: string | boolean | number) => {
    if (!config) return;

    const updated = { ...config, [field]: value };

    if (field === "workspace_base_path") {
      const base = (value as string).replace(/\/$/, "");
      updated.rubric_sets_path = `${base}/rubric_sets`;
      updated.dest_dir = `${base}/imported_dbc`;
      updated.results_path = `${base}/results`;
    } else if (field === "volume_base_path") {
      const base = (value as string).replace(/\/$/, "");
      updated.history_path = `${base}/history`;
    }

    setConfig(updated);
  };

  return (
    <AppLayout
      title="Eval Settings"
      icon={<SettingsIcon size={20} />}
      actions={
        <Button onClick={handleSave} disabled={isSaving || isLoading || !config}>
          {isSaving ? (
            <Loader2 size={16} className="mr-2 animate-spin" />
          ) : (
            <Save size={16} className="mr-2" />
          )}
          {isSaving ? "Saving..." : "Save Changes"}
        </Button>
      }
    >
      <div className="h-full overflow-auto p-6">
        <div className="max-w-3xl mx-auto space-y-6">
          {/* Appearance */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sun size={20} />
                Appearance
              </CardTitle>
              <CardDescription>
                Customize the look and feel of the application.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div>
                <Label>Theme</Label>
                <div className="flex gap-2 mt-2">
                  <Button
                    variant={theme === "light" ? "default" : "outline"}
                    size="sm"
                    onClick={() => setTheme("light")}
                    className="flex-1"
                  >
                    <Sun size={14} className="mr-2" />
                    Light
                  </Button>
                  <Button
                    variant={theme === "dark" ? "default" : "outline"}
                    size="sm"
                    onClick={() => setTheme("dark")}
                    className="flex-1"
                  >
                    <Moon size={14} className="mr-2" />
                    Dark
                  </Button>
                  <Button
                    variant={theme === "system" ? "default" : "outline"}
                    size="sm"
                    onClick={() => setTheme("system")}
                    className="flex-1"
                  >
                    <Monitor size={14} className="mr-2" />
                    System
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>

          {isLoading ? (
            <Card>
              <CardContent className="pt-6 flex justify-center">
                <Loader2 size={24} className="animate-spin text-muted-foreground" />
              </CardContent>
            </Card>
          ) : config ? (
            <>
              {/* Workspace Path */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FolderOpen size={20} />
                    Evaluation Path Configuration
                  </CardTitle>
                  <CardDescription>
                    Configure where the evaluation agent stores rubric sets, execution history, and results in Databricks.
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  {/* Workspace Base Path */}
                  <div className="space-y-4">
                    <div className="flex items-center gap-2">
                      <FileCode size={16} className="text-muted-foreground" />
                      <Label className="font-medium">Workspace Base Path</Label>
                    </div>
                    <Input
                      value={config.workspace_base_path}
                      onChange={(e) => updateField("workspace_base_path", e.target.value)}
                      placeholder="/Workspace/app/QgenAgent/eval"
                    />
                    <p className="text-xs text-muted-foreground">
                      Base path in Databricks Workspace for evaluation artifacts.
                    </p>

                    <div className="ml-4 space-y-2 border-l-2 border-muted pl-4">
                      <div className="text-sm">
                        <span className="text-muted-foreground">Rubric Sets: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.rubric_sets_path}
                        </code>
                      </div>
                      <div className="text-sm">
                        <span className="text-muted-foreground">DBC Import: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.dest_dir}
                        </code>
                      </div>
                      <div className="text-sm">
                        <span className="text-muted-foreground">Results: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.results_path}
                        </code>
                      </div>
                    </div>
                  </div>

                  {/* Volume Base Path */}
                  <div className="space-y-4">
                    <div className="flex items-center gap-2">
                      <Database size={16} className="text-muted-foreground" />
                      <Label className="font-medium">Volume Base Path</Label>
                    </div>
                    <Input
                      value={config.volume_base_path}
                      onChange={(e) => updateField("volume_base_path", e.target.value)}
                      placeholder="/Volumes/catalog/schema/eval_data"
                    />
                    <p className="text-xs text-muted-foreground">
                      Base path in Unity Catalog Volumes for evaluation history.
                    </p>

                    <div className="ml-4 space-y-2 border-l-2 border-muted pl-4">
                      <div className="text-sm">
                        <span className="text-muted-foreground">History: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.history_path}
                        </code>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Agent Behavior */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Bug size={20} />
                    Agent Behavior
                  </CardTitle>
                  <CardDescription>
                    Configure evaluation agent execution settings.
                  </CardDescription>
                </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="eval-max-retries" className="font-medium">Max Judge Retries</Label>
                <Input
                  id="eval-max-retries"
                  type="number"
                  min={1}
                  max={10}
                  value={config.max_judge_retries}
                  onChange={(e) => updateField("max_judge_retries", parseInt(e.target.value) || 3)}
                />
                <p className="text-xs text-muted-foreground">
                  Maximum number of judge re-evaluation attempts per section before accepting the result (1-10).
                </p>
              </div>

              <div className="flex items-center justify-between rounded-lg border p-4">
                <div className="space-y-0.5">
                  <div className="flex items-center gap-2">
                    <Bug size={16} className="text-muted-foreground" />
                    <Label htmlFor="eval-debug-mode" className="font-medium">Debug Mode</Label>
                  </div>
                  <p className="text-xs text-muted-foreground">
                    When enabled, saves raw evaluation streaming logs as JSON files for debugging.
                  </p>
                </div>
                <Switch
                  id="eval-debug-mode"
                  checked={config.debug_mode}
                  onCheckedChange={(checked) => updateField("debug_mode", checked)}
                />
              </div>
            </CardContent>
              </Card>
            </>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-muted-foreground text-center">
                  Could not load evaluation configuration. Make sure the backend is running.
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
