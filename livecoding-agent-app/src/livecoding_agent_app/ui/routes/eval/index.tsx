import { useNavigate } from 'react-router-dom';
import { ClipboardCheck, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';

import { AppLayout } from '@/components/layout';
import { EvalConfigForm } from '@/components/eval-config';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useEvaluation } from '@/context/EvaluationContext';
import type { EvalConfig } from '@/context/EvaluationContext';

export default function EvalHomePage() {
  const navigate = useNavigate();
  const { isEvaluating, startEvaluation } = useEvaluation();

  const handleStartEvaluation = async (config: EvalConfig) => {
    if (isEvaluating) {
      toast.error('An evaluation is already running. Go to Monitor to view progress or cancel it.');
      return;
    }

    try {
      toast.info('Starting evaluation...');
      navigate('/eval/monitor');
      await startEvaluation(config);
      toast.success('Evaluation complete!');
    } catch (err) {
      if (err instanceof Error && err.message.includes('already running')) {
        toast.error(err.message);
      } else {
        toast.error('Evaluation failed: ' + (err instanceof Error ? err.message : 'Unknown error'));
      }
    }
  };

  return (
    <AppLayout
      title="Evaluation"
      icon={<ClipboardCheck size={20} />}
      isRunning={isEvaluating}
      actions={
        isEvaluating ? (
          <Badge variant="info" className="animate-pulse">
            <AlertCircle size={12} className="mr-1" />
            Evaluation Running
          </Badge>
        ) : null
      }
    >
      <div className="h-full overflow-auto p-6">
        <div className="max-w-3xl mx-auto">
          {isEvaluating && (
            <Card className="mb-6 border-warning bg-warning/10">
              <CardContent className="pt-6">
                <div className="flex items-center gap-3">
                  <AlertCircle className="text-warning" size={24} />
                  <div>
                    <p className="font-semibold text-warning">Evaluation in Progress</p>
                    <p className="text-sm text-muted-foreground">
                      An evaluation is currently running.
                      Go to the <Button variant="link" className="p-0 h-auto" onClick={() => navigate('/eval/monitor')}>Monitor page</Button> to view progress.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          <div className="mb-6">
            <h1 className="text-2xl font-bold mb-2">Configure Evaluation</h1>
            <p className="text-muted-foreground">
              Set up the evaluation parameters. Select a rubric set, upload the candidate's
              .dbc submission file, and configure grading options.
            </p>
          </div>

          <EvalConfigForm
            onSubmit={handleStartEvaluation}
            isEvaluating={isEvaluating}
          />
        </div>
      </div>
    </AppLayout>
  );
}
