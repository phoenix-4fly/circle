'use client';

import React from 'react';
import Link from 'next/link';
import { XMarkIcon } from '@heroicons/react/24/outline';

interface AuthBannerProps {
  onClose?: () => void;
}

export default function AuthBanner({ onClose }: AuthBannerProps) {
  return (
    <div className="fixed top-0 left-0 right-0 bg-gradient-to-r from-red-500 to-orange-500 text-white p-3 z-50 shadow-lg">
      <div className="max-w-6xl mx-auto flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <span className="text-lg">🚀</span>
          <div>
            <p className="text-sm font-bold font-helvetica">
              Авторизуйтесь для полного доступа
            </p>
            <p className="text-xs font-helvetica opacity-90">
              Бронирование туров, чаты, персональные рекомендации
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-3">
          <Link 
            href="/auth"
            className="bg-white/20 hover:bg-white/30 text-white px-4 py-2 rounded-lg text-sm font-semibold font-helvetica transition-colors backdrop-blur-sm border border-white/20"
          >
            Войти
          </Link>
          
          {onClose && (
            <button 
              onClick={onClose}
              className="p-1 hover:bg-white/20 rounded-full transition-colors"
              aria-label="Закрыть"
            >
              <XMarkIcon className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
} 