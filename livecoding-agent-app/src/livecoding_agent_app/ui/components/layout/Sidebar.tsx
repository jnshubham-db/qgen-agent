/**
 * Sidebar navigation component.
 */

import { Link, useLocation } from 'react-router-dom';
import {
  Zap,
  Settings,
  Activity,
  History,
  Home,
  Sun,
  Moon,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { useTheme } from '@/hooks/useTheme';
import { useGeneration } from '@/context/GenerationContext';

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
  let isRunning = isRunningProp ?? false;
  try {
    const generation = useGeneration();
    isRunning = generation.isGenerating;
  } catch {
    // Context not available, use prop
  }
  const location = useLocation();
  const { resolvedTheme, toggleTheme } = useTheme();
  const pathname = location.pathname;
  
  return (
    <div className="w-16 lg:w-64 bg-sidebar-background border-r border-sidebar-border flex flex-col shadow-sm z-20 transition-all duration-300">
      {/* Logo */}
      <div className="p-4 lg:p-6 border-b border-sidebar-border flex items-center gap-2">
        <div className="p-2 bg-primary rounded-lg">
          <Zap size={20} className="text-primary-foreground" />
        </div>
        <div className="hidden lg:block">
          <h1 className="text-lg font-bold tracking-tight">Q-gen Agent</h1>
          <p className="text-xs text-muted-foreground">Notebook Generator</p>
        </div>
      </div>
      
      {/* Navigation */}
      <nav className="flex-1 p-2 lg:p-4 overflow-y-auto">
        <div className="hidden lg:block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3 px-2">
          Menu
        </div>
        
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
          badge={isRunning ? 'Running' : undefined}
          badgeVariant={isRunning ? 'info' : undefined}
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
