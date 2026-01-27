/**
 * Main application layout with sidebar.
 */

import { ReactNode } from 'react';
import { Sidebar } from './Sidebar';

interface AppLayoutProps {
  children: ReactNode;
  title?: string;
  icon?: ReactNode;
  actions?: ReactNode;
  isRunning?: boolean;
}

export function AppLayout({ children, title, icon, actions, isRunning = false }: AppLayoutProps) {
  return (
    <div className="flex h-screen w-full bg-background text-foreground font-sans overflow-hidden">
      <Sidebar isRunning={isRunning} />
      
      <div className="flex-1 flex flex-col h-full overflow-hidden relative">
        {/* Header */}
        {title && (
          <header className="h-16 bg-card border-b flex items-center justify-between px-6 shadow-sm z-10 shrink-0">
            <h2 className="text-lg font-semibold flex items-center gap-2">
              {icon}
              {title}
            </h2>
            {actions && <div className="flex items-center gap-2">{actions}</div>}
          </header>
        )}
        
        {/* Main Content */}
        <main className="flex-1 overflow-hidden relative">
          {children}
        </main>
      </div>
    </div>
  );
}

export default AppLayout;
