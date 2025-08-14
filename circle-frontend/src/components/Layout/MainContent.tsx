'use client';

import React from 'react';
import { usePathname } from 'next/navigation';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';

interface MainContentProps {
  children: React.ReactNode;
}

export default function MainContent({ children }: MainContentProps) {
  const { isLoading, isAuthenticated } = useTelegramAuth();
  const pathname = usePathname();

  // Определяем нужно ли показывать отступ для баннера
  const shouldShowBannerPadding = !isLoading && 
    !isAuthenticated && 
    pathname !== '/auth' && 
    !pathname.startsWith('/onboarding/');

  return (
    <main className={`flex-1 pb-20 ${shouldShowBannerPadding ? 'pt-20' : ''}`}>
      {children}
    </main>
  );
} 