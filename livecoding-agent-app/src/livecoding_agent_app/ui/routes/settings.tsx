import { useState, useEffect } from "react";
import { Settings as SettingsIcon, Save, Sun, Moon, Monitor, FolderOpen, Zap, Loader2, Bug, Database, FileCode } from "lucide-react";
import { toast } from "sonner";

import { AppLayout } from "@/components/layout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { useTheme } from "@/hooks/useTheme";

interface AppConfig {
  workspace_base_path: string;
  volume_base_path: string;
  agent: {
    debug_mode: boolean;
  };
  derived_paths?: {
    output_dir: string;
    validation_path: string;
    dataset_path: string;
    history_path: string;
  };
}

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const [config, setConfig] = useState<AppConfig | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  
  useEffect(() => {
    fetch("/api/config")
      .then(res => res.json())
      .then(data => {
        setConfig(data);
        setIsLoading(false);
      })
      .catch(err => {
        console.error("Failed to load config:", err);
        setIsLoading(false);
      });
  }, []);

  const handleSave = async () => {
    if (!config) return;
    
    setIsSaving(true);
    try {
      const response = await fetch("/api/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(config),
      });
      
      if (!response.ok) {
        throw new Error("Failed to save settings");
      }
      
      // Reload config to get updated derived paths
      const updated = await response.json();
      setConfig(updated);
      
      toast.success("Settings saved successfully!");
    } catch (err) {
      toast.error("Failed to save settings: " + (err instanceof Error ? err.message : "Unknown error"));
    } finally {
      setIsSaving(false);
    }
  };
  
  const updateConfig = (path: string[], value: string | number | boolean) => {
    if (!config) return;
    
    const newConfig = { ...config };
    let current: any = newConfig;
    
    for (let i = 0; i < path.length - 1; i++) {
      current[path[i]] = { ...current[path[i]] };
      current = current[path[i]];
    }
    
    current[path[path.length - 1]] = value;
    
    // Update derived paths when base paths change
    if (path[0] === "workspace_base_path") {
      const basePath = (value as string).replace(/\/$/, "");
      newConfig.derived_paths = {
        ...newConfig.derived_paths,
        output_dir: `${basePath}/code`,
        validation_path: `${basePath}/validation`,
        dataset_path: newConfig.derived_paths?.dataset_path || "",
        history_path: newConfig.derived_paths?.history_path || "",
      };
    } else if (path[0] === "volume_base_path") {
      const basePath = (value as string).replace(/\/$/, "");
      newConfig.derived_paths = {
        ...newConfig.derived_paths,
        output_dir: newConfig.derived_paths?.output_dir || "",
        validation_path: newConfig.derived_paths?.validation_path || "",
        dataset_path: `${basePath}/datasets`,
        history_path: `${basePath}/history`,
      };
    }
    
    setConfig(newConfig);
  };
  
  return (
    <AppLayout
      title="Settings"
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
          {/* Appearance Settings */}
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
              <div className="space-y-4">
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
              {/* Path Configuration */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FolderOpen size={20} />
                    Path Configuration
                  </CardTitle>
                  <CardDescription>
                    Configure base paths for Workspace and Volume storage. All other paths are derived from these.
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
                      id="workspace-base-path"
                      value={config.workspace_base_path}
                      onChange={(e) => updateConfig(["workspace_base_path"], e.target.value)}
                      placeholder="/Workspace/app/QgenAgent"
                    />
                    <p className="text-xs text-muted-foreground">
                      Base path in Databricks Workspace for notebooks and artifacts.
                    </p>
                    
                    {/* Derived workspace paths */}
                    <div className="ml-4 space-y-2 border-l-2 border-muted pl-4">
                      <div className="text-sm">
                        <span className="text-muted-foreground">Notebooks: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.derived_paths?.output_dir || `${config.workspace_base_path}/code`}
                        </code>
                      </div>
                      <div className="text-sm">
                        <span className="text-muted-foreground">Validation: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.derived_paths?.validation_path || `${config.workspace_base_path}/validation`}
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
                      id="volume-base-path"
                      value={config.volume_base_path}
                      onChange={(e) => updateConfig(["volume_base_path"], e.target.value)}
                      placeholder="/Volumes/catalog/schema/qgen_data"
                    />
                    <p className="text-xs text-muted-foreground">
                      Base path in Unity Catalog Volumes for datasets and execution history.
                    </p>
                    
                    {/* Derived volume paths */}
                    <div className="ml-4 space-y-2 border-l-2 border-muted pl-4">
                      <div className="text-sm">
                        <span className="text-muted-foreground">Datasets: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.derived_paths?.dataset_path || `${config.volume_base_path}/datasets`}
                        </code>
                      </div>
                      <div className="text-sm">
                        <span className="text-muted-foreground">History: </span>
                        <code className="text-xs bg-muted px-1 py-0.5 rounded">
                          {config.derived_paths?.history_path || `${config.volume_base_path}/history`}
                        </code>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              {/* Agent Settings */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Zap size={20} />
                    Agent Behavior
                  </CardTitle>
                  <CardDescription>
                    Configure agent execution settings.
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {/* Debug Mode Toggle */}
                  <div className="flex items-center justify-between rounded-lg border p-4">
                    <div className="space-y-0.5">
                      <div className="flex items-center gap-2">
                        <Bug size={16} className="text-muted-foreground" />
                        <Label htmlFor="debug-mode" className="font-medium">Debug Mode</Label>
                      </div>
                      <p className="text-xs text-muted-foreground">
                        When enabled, saves raw streaming logs as JSON files in the local output directory for debugging.
                      </p>
                    </div>
                    <Switch
                      id="debug-mode"
                      checked={config.agent?.debug_mode ?? false}
                      onCheckedChange={(checked) => updateConfig(["agent", "debug_mode"], checked)}
                    />
                  </div>
                </CardContent>
              </Card>
            </>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-muted-foreground text-center">
                  Could not load configuration. Make sure the backend is running.
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
