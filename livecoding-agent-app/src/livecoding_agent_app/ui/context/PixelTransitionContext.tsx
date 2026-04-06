import { createContext, useContext, useState, useCallback, useRef, type ReactNode } from 'react';
import { PixelTransitionOverlay } from '@/components/layout/PixelTransitionOverlay';

interface PixelTransitionContextType {
  triggerTransition: (navigateFn: () => void, pixelColor?: string) => void;
}

const PixelTransitionContext = createContext<PixelTransitionContextType | null>(null);

export function usePixelTransition() {
  const ctx = useContext(PixelTransitionContext);
  if (!ctx) throw new Error('usePixelTransition must be used within PixelTransitionProvider');
  return ctx;
}

export function PixelTransitionProvider({ children }: { children: ReactNode }) {
  const [active, setActive] = useState(false);
  const [color, setColor] = useState('#0d9488');
  const navigateRef = useRef<(() => void) | null>(null);

  const triggerTransition = useCallback((navigateFn: () => void, pixelColor = '#0d9488') => {
    if (active) return;
    navigateRef.current = navigateFn;
    setColor(pixelColor);
    setActive(true);
  }, [active]);

  const handleMidpoint = useCallback(() => {
    navigateRef.current?.();
  }, []);

  const handleComplete = useCallback(() => {
    setActive(false);
    navigateRef.current = null;
  }, []);

  return (
    <PixelTransitionContext.Provider value={{ triggerTransition }}>
      {children}
      {active && (
        <PixelTransitionOverlay
          pixelColor={color}
          onMidpoint={handleMidpoint}
          onComplete={handleComplete}
        />
      )}
    </PixelTransitionContext.Provider>
  );
}
