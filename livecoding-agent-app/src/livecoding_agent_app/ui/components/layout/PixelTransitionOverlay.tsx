import { useRef, useEffect } from 'react';
import { gsap } from 'gsap';

interface PixelTransitionOverlayProps {
  pixelColor: string;
  onMidpoint: () => void;
  onComplete: () => void;
  gridSize?: number;
  duration?: number;
}

/**
 * Full-screen pixel transition overlay.
 * On mount: pixels fill the screen randomly → midpoint callback → pixels clear randomly.
 */
export function PixelTransitionOverlay({
  pixelColor,
  onMidpoint,
  onComplete,
  gridSize = 30,
  duration = 0.3,
}: PixelTransitionOverlayProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const onMidpointRef = useRef(onMidpoint);
  const onCompleteRef = useRef(onComplete);

  onMidpointRef.current = onMidpoint;
  onCompleteRef.current = onComplete;

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const pixels: HTMLDivElement[] = [];
    const cellSize = 100 / gridSize;

    for (let row = 0; row < gridSize; row++) {
      for (let col = 0; col < gridSize; col++) {
        const pixel = document.createElement('div');
        pixel.style.position = 'absolute';
        pixel.style.backgroundColor = pixelColor;
        pixel.style.display = 'none';
        pixel.style.width = `${cellSize}%`;
        pixel.style.height = `${cellSize}%`;
        pixel.style.left = `${col * cellSize}%`;
        pixel.style.top = `${row * cellSize}%`;
        el.appendChild(pixel);
        pixels.push(pixel);
      }
    }

    const stagger = duration / pixels.length;

    gsap.to(pixels, {
      display: 'block',
      duration: 0,
      stagger: { each: stagger, from: 'random' },
    });

    gsap.delayedCall(duration + 0.15, () => {
      onMidpointRef.current();
    });

    gsap.to(pixels, {
      display: 'none',
      duration: 0,
      delay: duration + 0.25,
      stagger: { each: stagger, from: 'random' },
      onComplete: () => {
        onCompleteRef.current();
      },
    });

    return () => {
      gsap.killTweensOf(pixels);
    };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div
      ref={containerRef}
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 9999,
        pointerEvents: 'none',
      }}
    />
  );
}
