import { useNavigate } from "react-router-dom";
import { Home, AlertCircle } from "lucide-react";
import { toast } from "sonner";

import { AppLayout } from "@/components/layout";
import { ConfigForm } from "@/components/config";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { useGeneration } from "@/context/GenerationContext";
import type { AgentConfig } from "@/components/workflow/types";

const DEFAULT_CONFIG: AgentConfig = {
  dataset: {
    domain: "ecommerce",
    description: "E-commerce platform with customer orders, products, and transactions.",
    output_path: "/Volumes/livecoding_agent/livecoding_agent/datasets",
    large_table_rows: 1000000,
    small_table_rows: 10000,
    complex_dataset: true,
    generate_third_table: false,
  },
  sql_questions: {
    difficulties: [
      { level: "easy", points: 20 },
      { level: "medium", points: 30 },
      { level: "hard", points: 40 },
    ],
  },
  python_questions: {
    difficulties: [
      { level: "easy", points: 20 },
      { level: "medium", points: 30 },
    ],
  },
  spark_questions: {
    difficulties: [{ level: "medium", points: 30 }],
  },
  output_dir_local: "./output",
  output_dir_databricks: "/Workspace/Shared/livecoding_agent/output",
};

export default function HomePage() {
  const navigate = useNavigate();
  const { isGenerating, startGeneration } = useGeneration();

  const handleStartGeneration = async (config: AgentConfig) => {
    if (isGenerating) {
      toast.error("A generation process is already running. Go to Monitor to view progress or cancel it.");
      return;
    }

    try {
      toast.info("Starting notebook generation...");
      navigate("/monitor");
      await startGeneration(config);
      toast.success("Generation complete!");
    } catch (err) {
      if (err instanceof Error && err.message.includes("already running")) {
        toast.error(err.message);
      } else {
        toast.error("Generation failed: " + (err instanceof Error ? err.message : "Unknown error"));
      }
    }
  };

  return (
    <AppLayout
      title="Homepage"
      icon={<Home size={20} />}
      isRunning={isGenerating}
      actions={
        isGenerating ? (
          <Badge variant="info" className="animate-pulse">
            <AlertCircle size={12} className="mr-1" />
            Process Running
          </Badge>
        ) : null
      }
    >
      <div className="h-full overflow-auto p-6">
        <div className="max-w-3xl mx-auto">
          {isGenerating && (
            <Card className="mb-6 border-warning bg-warning/10">
              <CardContent className="pt-6">
                <div className="flex items-center gap-3">
                  <AlertCircle className="text-warning" size={24} />
                  <div>
                    <p className="font-semibold text-warning">Generation in Progress</p>
                    <p className="text-sm text-muted-foreground">
                      A notebook generation process is currently running.
                      Go to the <Button variant="link" className="p-0 h-auto" onClick={() => navigate("/monitor")}>Monitor page</Button> to view progress.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          <div className="mb-6">
            <h1 className="text-2xl font-bold mb-2">Configure Generation</h1>
            <p className="text-muted-foreground">
              Set up your interview notebook configuration. Define the dataset domain, 
              number and difficulty of questions, and output paths.
            </p>
          </div>

          <ConfigForm
            initialConfig={DEFAULT_CONFIG}
            onSubmit={handleStartGeneration}
            isGenerating={isGenerating}
          />
        </div>
      </div>
    </AppLayout>
  );
}
