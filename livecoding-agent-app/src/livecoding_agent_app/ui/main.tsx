import { StrictMode, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";
import { Toaster } from "sonner";

import "@/styles/globals.css";
import { GenerationProvider } from "@/context/GenerationContext";
import { EvaluationProvider } from "@/context/EvaluationContext";
import { PixelTransitionProvider } from "@/context/PixelTransitionContext";

// Coding Agent Pages
import HomePage from "@/routes/index";
import MonitorPage from "@/routes/monitor";
import HistoryPage from "@/routes/history";
import SettingsPage from "@/routes/settings";

// Evaluation Agent Pages
import EvalHomePage from "@/routes/eval/index";
import EvalMonitorPage from "@/routes/eval/monitor";
import EvalHistoryPage from "@/routes/eval/history";
import EvalSetsPage from "@/routes/eval/sets";
import EvalSettingsPage from "@/routes/eval/settings";

/**
 * Toggles theme (dark/light) and eval-mode class on <html> based on route.
 */
function ThemeAndModeManager() {
  const location = useLocation();

  useEffect(() => {
    const stored = localStorage.getItem('qgen-agent-theme');
    const theme = stored || 'system';
    const resolved = theme === 'system' 
      ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
      : theme;
    document.documentElement.classList.add(resolved);
  }, []);

  useEffect(() => {
    const isEvalMode = location.pathname.startsWith('/eval');
    if (isEvalMode) {
      document.documentElement.classList.add('eval-mode');
    } else {
      document.documentElement.classList.remove('eval-mode');
    }
  }, [location.pathname]);

  return null;
}

function App() {
  return (
    <GenerationProvider>
      <EvaluationProvider>
        <PixelTransitionProvider>
          <ThemeAndModeManager />
          <Routes>
            {/* Coding Agent Routes */}
            <Route path="/" element={<HomePage />} />
            <Route path="/monitor" element={<MonitorPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/settings" element={<SettingsPage />} />

            {/* Evaluation Agent Routes */}
            <Route path="/eval" element={<EvalHomePage />} />
            <Route path="/eval/monitor" element={<EvalMonitorPage />} />
            <Route path="/eval/history" element={<EvalHistoryPage />} />
            <Route path="/eval/sets" element={<EvalSetsPage />} />
            <Route path="/eval/settings" element={<EvalSettingsPage />} />
          </Routes>
          <Toaster richColors position="top-right" />
        </PixelTransitionProvider>
      </EvaluationProvider>
    </GenerationProvider>
  );
}

const rootElement = document.getElementById("root")!;

if (!rootElement.innerHTML) {
  const root = createRoot(rootElement);
  root.render(
    <StrictMode>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </StrictMode>,
  );
}
