'use client';

import React, { useState } from 'react';
import { usePathname } from 'next/navigation';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';
import AuthBanner from './AuthBanner';

export default function ConditionalAuthBanner() {
  const { isLoading, isAuthenticated } = useTelegramAuth();
  const [isBannerClosed, setIsBannerClosed] = useState(false);
  const pathname = usePathname();

  // Не показываем баннер на странице авторизации и onboarding
  if (pathname === '/auth' || pathname.startsWith('/onboarding/')) {
    return null;
  }

  // Не показываем пока загружается состояние авторизации
  if (isLoading) {
    return null;
  }

  // Показываем баннер только неавторизованным пользователям и если баннер не закрыт
  if (!isAuthenticated && !isBannerClosed) {
    return (
      <AuthBanner 
        onClose={() => setIsBannerClosed(true)}
      />
    );
  }

  return null;
} 