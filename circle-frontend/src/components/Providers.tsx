'use client';

import { ReactNode } from 'react';
import { ToastProvider } from '@/contexts/ToastContext';
import { StoryProvider } from '@/contexts/StoryContext';

interface ProvidersProps {
  children: ReactNode;
}

export default function Providers({ children }: ProvidersProps) {
  return (
    <StoryProvider>
      <ToastProvider>
        {children}
      </ToastProvider>
    </StoryProvider>
  );
} 