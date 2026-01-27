import { StrictMode, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Toaster } from "sonner";

import "@/styles/globals.css";
import { GenerationProvider } from "@/context/GenerationContext";

// Pages
import HomePage from "@/routes/index";
import MonitorPage from "@/routes/monitor";
import HistoryPage from "@/routes/history";
import SettingsPage from "@/routes/settings";

// Initialize theme on load
function ThemeInitializer() {
  useEffect(() => {
    const stored = localStorage.getItem('qgen-agent-theme');
    const theme = stored || 'system';
    const resolved = theme === 'system' 
      ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
      : theme;
    document.documentElement.classList.add(resolved);
  }, []);
  return null;
}

function App() {
  return (
    <GenerationProvider>
      <ThemeInitializer />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/monitor" element={<MonitorPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="/settings" element={<SettingsPage />} />
      </Routes>
      <Toaster richColors position="top-right" />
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
