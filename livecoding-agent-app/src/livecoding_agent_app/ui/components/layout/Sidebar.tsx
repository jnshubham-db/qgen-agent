/**
 * Sidebar navigation component with mode switching (Coding / Evaluation).
 */

import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Zap,
  Settings,
  Activity,
  History,
  Home,
  Sun,
  Moon,
  ClipboardCheck,
  FileJson,
  ArrowLeftRight,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { useTheme } from '@/hooks/useTheme';
import { useGeneration } from '@/context/GenerationContext';
import { useEvaluation } from '@/context/EvaluationContext';
import { usePixelTransition } from '@/context/PixelTransitionContext';

interface NavItemProps {
  to: string;
  icon: React.ElementType;
  label: string;
  isActive: boolean;
  badge?: string;
  badgeVariant?: 'default' | 'secondary' | 'destructive' | 'success' | 'warning' | 'info';
}

function NavItem({ to, icon: Icon, label, isActive, badge, badgeVariant }: NavItemProps) {
  return (
    <Link to={to}>
      <Button
        variant={isActive ? 'secondary' : 'ghost'}
        className={cn(
          'w-full justify-start gap-3 mb-1',
          isActive && 'bg-primary/10 text-primary hover:bg-primary/20'
        )}
      >
        <Icon size={20} />
        <span className="hidden lg:inline flex-1">{label}</span>
        {badge && (
          <Badge variant={badgeVariant || 'default'} className="hidden lg:flex text-[10px] px-1.5">
            {badge}
          </Badge>
        )}
      </Button>
    </Link>
  );
}

interface SidebarProps {
  isRunning?: boolean;
}

export function Sidebar({ isRunning: isRunningProp }: SidebarProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const { resolvedTheme, toggleTheme } = useTheme();
  const pathname = location.pathname;

  const isEvalMode = pathname.startsWith('/eval');

  let codingRunning = isRunningProp ?? false;
  try {
    const generation = useGeneration();
    codingRunning = generation.isGenerating;
  } catch {
    // Context not available
  }

  let evalRunning = false;
  try {
    const evaluation = useEvaluation();
    evalRunning = evaluation.isEvaluating;
  } catch {
    // Context not available
  }

  const { triggerTransition } = usePixelTransition();

  const handleModeSwitch = () => {
    const isDark = document.documentElement.classList.contains('dark');
    const targetColor = isEvalMode
      ? (isDark ? '#14b8a6' : '#0d9488')
      : (isDark ? '#f59e0b' : '#d97706');

    triggerTransition(() => {
      navigate(isEvalMode ? '/' : '/eval');
    }, targetColor);
  };

  return (
    <div className="w-16 lg:w-64 bg-sidebar-background border-r border-sidebar-border flex flex-col shadow-sm z-20 transition-all duration-300">
      {/* Logo */}
      <div className="p-4 lg:p-6 border-b border-sidebar-border flex items-center gap-2">
        <div className="p-2 bg-primary rounded-lg">
          {isEvalMode ? (
            <ClipboardCheck size={20} className="text-primary-foreground" />
          ) : (
            <Zap size={20} className="text-primary-foreground" />
          )}
        </div>
        <div className="hidden lg:block">
          <h1 className="text-lg font-bold tracking-tight">
            {isEvalMode ? 'Eval Agent' : 'Q-gen Agent'}
          </h1>
          <p className="text-xs text-muted-foreground">
            {isEvalMode ? 'Notebook Evaluator' : 'Notebook Generator'}
          </p>
        </div>
      </div>

      {/* Mode Switch */}
      <div className="p-2 lg:px-4 lg:pt-3 lg:pb-0">
        <Button
          variant="outline"
          size="sm"
          className={cn(
            'w-full justify-start gap-2 text-xs border-dashed transition-colors',
            isEvalMode
              ? 'hover:bg-accent/50'
              : 'hover:bg-accent/50'
          )}
          onClick={handleModeSwitch}
        >
          <ArrowLeftRight size={14} />
          <span className="hidden lg:inline">
            {isEvalMode ? 'Switch to Coding' : 'Switch to Evaluation'}
          </span>
        </Button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-2 lg:p-4 overflow-y-auto">
        <div className="hidden lg:block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3 px-2">
          {isEvalMode ? 'Evaluation' : 'Menu'}
        </div>

        {isEvalMode ? (
          <>
            <NavItem
              to="/eval"
              icon={Home}
              label="Evaluation Home"
              isActive={pathname === '/eval'}
            />
            <NavItem
              to="/eval/monitor"
              icon={Activity}
              label="Monitor"
              isActive={pathname === '/eval/monitor'}
              badge={evalRunning ? 'Running' : undefined}
              badgeVariant={evalRunning ? 'info' : undefined}
            />
            <NavItem
              to="/eval/history"
              icon={History}
              label="History"
              isActive={pathname === '/eval/history'}
            />
            <NavItem
              to="/eval/sets"
              icon={FileJson}
              label="Manage Sets"
              isActive={pathname === '/eval/sets'}
            />
            <NavItem
              to="/eval/settings"
              icon={Settings}
              label="Settings"
              isActive={pathname === '/eval/settings'}
            />
          </>
        ) : (
          <>
            <NavItem
              to="/"
              icon={Home}
              label="Homepage"
              isActive={pathname === '/'}
            />
            <NavItem
              to="/monitor"
              icon={Activity}
              label="Monitor"
              isActive={pathname === '/monitor'}
              badge={codingRunning ? 'Running' : undefined}
              badgeVariant={codingRunning ? 'info' : undefined}
            />
            <NavItem
              to="/history"
              icon={History}
              label="History"
              isActive={pathname === '/history'}
            />
            <NavItem
              to="/settings"
              icon={Settings}
              label="Settings"
              isActive={pathname === '/settings'}
            />
          </>
        )}
      </nav>

      <Separator />

      {/* Footer */}
      <div className="p-2 lg:p-4">
        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-start gap-3"
          onClick={toggleTheme}
        >
          {resolvedTheme === 'dark' ? (
            <>
              <Sun size={20} />
              <span className="hidden lg:inline">Light Mode</span>
            </>
          ) : (
            <>
              <Moon size={20} />
              <span className="hidden lg:inline">Dark Mode</span>
            </>
          )}
        </Button>
      </div>
    </div>
  );
}

export default Sidebar;
