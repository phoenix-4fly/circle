'use client';

import { useState, useEffect } from 'react';

interface TourSession {
  id: number;
  date_start: string;
  date_end: string;
  price_override?: number;
  available_seats: number;
  max_participants: number;
  current_participants: number;
  final_price: number;
  is_upcoming: boolean;
  is_active: boolean;
  promotions?: Array<{
    id: number;
    name: string;
    description: string;
    discount_percent?: number;
    discount_amount?: number;
  }>;
  promo_codes?: Array<{
    id: number;
    code: string;
    description: string;
    discount_percent?: number;
    discount_amount?: number;
  }>;
}

interface TourSessionSelectorProps {
  sessions?: TourSession[];
  upcoming_sessions?: TourSession[];
  basePrice: number;
  onSessionSelect: (session: TourSession | null) => void;
  selectedSessionId?: number | null;
}

const TourSessionSelector: React.FC<TourSessionSelectorProps> = ({
  sessions,
  upcoming_sessions,
  basePrice,
  onSessionSelect,
  selectedSessionId
}) => {
  const [selectedSession, setSelectedSession] = useState<TourSession | null>(null);
  
  // Используем upcoming_sessions, если доступно, иначе фильтруем sessions
  const availableSessions = upcoming_sessions || (sessions?.filter(s => s.is_upcoming && s.is_active) || []);

  const formatPrice = (price: number) => {
    const thousands = Math.round(price / 1000);
    return `${thousands}к сум`;
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    const months = [
      'янв', 'фев', 'мар', 'апр', 'май', 'июн',
      'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'
    ];
    return `${date.getDate()} ${months[date.getMonth()]}`;
  };

  const formatDateRange = (startStr: string, endStr: string) => {
    const start = formatDate(startStr);
    const end = formatDate(endStr);
    return start === end ? start : `${start} - ${end}`;
  };

  const handleSessionSelect = (session: TourSession) => {
    setSelectedSession(session);
    onSessionSelect(session);
  };

  const clearSelection = () => {
    setSelectedSession(null);
    onSessionSelect(null);
  };

  // Синхронизируем с внешним selectedSessionId
  useEffect(() => {
    if (selectedSessionId) {
      const session = availableSessions.find(s => s.id === selectedSessionId);
      if (session) {
        setSelectedSession(session);
      }
    } else {
      setSelectedSession(null);
    }
  }, [selectedSessionId, availableSessions]);

  if (!availableSessions.length) {
    return (
      <div className="bg-gray-50 rounded-xl p-4 text-center">
        <div className="text-2xl mb-2">🗓️</div>
        <div className="text-sm text-gray-600 font-helvetica">
          Даты проведения уточняются
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Заголовок секции */}
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-gray-900 font-helvetica">
          📅 Выберите дату
        </h3>
        {selectedSession && (
          <button
            onClick={clearSelection}
            className="text-xs text-gray-500 hover:text-gray-700 font-helvetica"
          >
            Очистить
          </button>
        )}
      </div>

      {/* Сетка сессий (как выбор размера в интернет-магазинах) */}
      <div className="grid grid-cols-1 gap-2">
        {availableSessions.map((session) => {
          const isSelected = selectedSession?.id === session.id;
          const isLowSeats = session.available_seats <= 3;
          const hasPromotion = session.promotions && session.promotions.length > 0;
          
          return (
            <button
              key={session.id}
              onClick={() => handleSessionSelect(session)}
              className={`
                relative p-3 rounded-lg border-2 text-left transition-all duration-200 
                hover:shadow-md font-helvetica
                ${isSelected 
                  ? 'border-red-500 bg-red-50 shadow-lg' 
                  : 'border-gray-200 hover:border-gray-300 bg-white'
                }
                ${session.available_seats === 0 ? 'opacity-50 cursor-not-allowed' : 'hover:-translate-y-0.5'}
              `}
              disabled={session.available_seats === 0}
            >
              {/* Бейдж акции */}
              {hasPromotion && (
                <div className="absolute -top-1 -right-1 bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
                  🔥 {session.promotions![0].discount_percent ? `-${session.promotions![0].discount_percent}%` : 'Акция'}
                </div>
              )}

              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-1">
                    <div className="font-semibold text-sm">
                      {formatDateRange(session.date_start, session.date_end)}
                    </div>
                    {isSelected && (
                      <div className="w-5 h-5 bg-red-500 rounded-full flex items-center justify-center">
                        <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                        </svg>
                      </div>
                    )}
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <div className="text-xs text-gray-600">
                      {session.available_seats === 0 ? (
                        <span className="text-red-600 font-medium">Мест нет</span>
                      ) : isLowSeats ? (
                        <span className="text-orange-600 font-medium">
                          Осталось {session.available_seats} мест
                        </span>
                      ) : (
                        <span>
                          {session.available_seats} из {session.max_participants} мест
                        </span>
                      )}
                    </div>
                    
                    <div className="text-right">
                      <div className={`font-bold text-sm ${hasPromotion ? 'text-red-600' : 'text-gray-900'}`}>
                        {formatPrice(session.final_price)}
                      </div>
                      {session.price_override && session.price_override !== basePrice && (
                        <div className="text-xs text-gray-500 line-through">
                          {formatPrice(basePrice)}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Информация об акции */}
              {hasPromotion && isSelected && (
                <div className="mt-2 pt-2 border-t border-red-200">
                  <div className="text-xs text-red-700 font-medium">
                    🎉 {session.promotions![0].name}
                  </div>
                  {session.promotions![0].description && (
                    <div className="text-xs text-gray-600 mt-1">
                      {session.promotions![0].description}
                    </div>
                  )}
                </div>
              )}
            </button>
          );
        })}
      </div>

      {/* Информация о выбранной сессии */}
      {selectedSession && (
        <div className="bg-gradient-to-r from-red-50 to-orange-50 rounded-xl p-4 border border-red-100">
          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-red-500 rounded-full flex items-center justify-center flex-shrink-0">
              <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="flex-1">
              <div className="font-semibold text-gray-900 font-helvetica">
                Выбрана дата: {formatDateRange(selectedSession.date_start, selectedSession.date_end)}
              </div>
              <div className="text-sm text-gray-600 font-helvetica mt-1">
                Стоимость: {formatPrice(selectedSession.final_price)} • 
                Участников: {selectedSession.current_participants}/{selectedSession.max_participants}
              </div>
              {selectedSession.promotions && selectedSession.promotions.length > 0 && (
                <div className="text-sm text-red-700 font-medium mt-1">
                  🎉 Действует акция: {selectedSession.promotions[0].name}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Подсказка */}
      <div className="text-xs text-gray-500 text-center font-helvetica">
        💡 Цены могут отличаться в зависимости от даты
      </div>
    </div>
  );
};

export default TourSessionSelector;
