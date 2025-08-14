'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { bookingsApi } from '@/lib/api';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';

interface BookingStatus {
  icon: string;
  label: string;
  color: string;
  bg: string;
  border: string;
}

const MyBookingsPage = () => {
  const router = useRouter();
  const { isLoading: authLoading, user } = useTelegramAuth();
  const [bookings, setBookings] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadBookings = async () => {
      if (!user) return;

      try {
        setIsLoading(true);
        setError(null);
        const response = await bookingsApi.getMyBookings();
        setBookings(response.results || response);
      } catch (error) {
        console.error('Error loading bookings:', error);
        setError('Ошибка загрузки бронирований');
      } finally {
        setIsLoading(false);
      }
    };

    if (user) {
      loadBookings();
    }
  }, [user]);

  const getStatusInfo = (status: string): BookingStatus => {
    switch (status) {
      case 'pending':
        return {
          icon: '⏳',
          label: 'Ожидает подтверждения',
          color: 'text-yellow-600',
          bg: 'bg-yellow-50',
          border: 'border-yellow-200'
        };
      case 'approved':
        return {
          icon: '✅',
          label: 'Подтверждено',
          color: 'text-green-600',
          bg: 'bg-green-50',
          border: 'border-green-200'
        };
      case 'paid':
        return {
          icon: '💰',
          label: 'Оплачено',
          color: 'text-blue-600',
          bg: 'bg-blue-50',
          border: 'border-blue-200'
        };
      case 'completed':
        return {
          icon: '🎯',
          label: 'Завершено',
          color: 'text-purple-600',
          bg: 'bg-purple-50',
          border: 'border-purple-200'
        };
      case 'rejected':
        return {
          icon: '❌',
          label: 'Отклонено',
          color: 'text-red-600',
          bg: 'bg-red-50',
          border: 'border-red-200'
        };
      case 'cancelled':
        return {
          icon: '🚫',
          label: 'Отменено',
          color: 'text-gray-600',
          bg: 'bg-gray-50',
          border: 'border-gray-200'
        };
      case 'expired':
        return {
          icon: '⏰',
          label: 'Истекло',
          color: 'text-orange-600',
          bg: 'bg-orange-50',
          border: 'border-orange-200'
        };
      default:
        return {
          icon: '📋',
          label: status,
          color: 'text-gray-600',
          bg: 'bg-gray-50',
          border: 'border-gray-200'
        };
    }
  };

  const formatPrice = (price: number) => {
    const thousands = Math.round(price / 1000);
    return `${thousands}к сум`;
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('ru-RU', {
      day: 'numeric',
      month: 'long',
      year: 'numeric'
    });
  };

  const getBookingActions = (booking: any) => {
    const actions = [];
    
    if (booking.status === 'approved' && booking.expires_at) {
      const expiresAt = new Date(booking.expires_at);
      const now = new Date();
      
      if (expiresAt > now) {
        actions.push({
          label: 'Оплатить',
          action: () => {
            // Здесь будет интеграция с платежной системой
            alert('Переход к оплате через Telegram-бот');
          },
          className: 'bg-green-500 hover:bg-green-600 text-white'
        });
      }
    }
    
    if (booking.status === 'pending') {
      actions.push({
        label: 'Отменить',
        action: () => {
          if (confirm('Вы уверены, что хотите отменить бронирование?')) {
            // Здесь будет API для отмены
            alert('Функция отмены будет добавлена');
          }
        },
        className: 'bg-gray-500 hover:bg-gray-600 text-white'
      });
    }

    return actions;
  };

  if (authLoading || isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 bg-gradient-to-r from-red-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4 animate-pulse">
            <span className="text-2xl">📋</span>
          </div>
          <p className="text-gray-600 font-helvetica">Загрузка бронирований...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-8 text-center shadow-lg max-w-md mx-4">
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-2xl">🔐</span>
          </div>
          <h2 className="text-xl font-bold text-gray-900 mb-3 font-helvetica">Требуется авторизация</h2>
          <p className="text-gray-600 mb-6 font-helvetica">Для просмотра бронирований необходимо войти в систему</p>
          <button
            onClick={() => router.push('/auth')}
            className="w-full px-4 py-2 bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white rounded-xl font-semibold transition-all duration-200 shadow-lg font-helvetica"
          >
            Войти
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 font-helvetica pb-20">
      {/* Заголовок */}
      <div className="bg-white/90 backdrop-blur-sm border-b border-gray-200/50 sticky top-0 z-40">
        <div className="px-4 py-4">
          <div className="max-w-6xl mx-auto flex items-center space-x-4">
            <button
              onClick={() => router.back()}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <svg className="w-6 h-6 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
            </button>
            <div>
              <h1 className="text-xl font-bold text-gray-900 font-helvetica">Мои бронирования</h1>
              <p className="text-sm text-gray-600 font-helvetica">История и статус ваших заявок</p>
            </div>
          </div>
        </div>
      </div>

      {/* Основной контент */}
      <div className="max-w-6xl mx-auto px-4 py-6">
        {error ? (
          <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center">
            <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl">⚠️</span>
            </div>
            <h2 className="text-lg font-bold text-red-900 mb-2 font-helvetica">Ошибка загрузки</h2>
            <p className="text-red-700 font-helvetica">{error}</p>
            <button
              onClick={() => window.location.reload()}
              className="mt-4 px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg font-helvetica transition-colors"
            >
              Попробовать снова
            </button>
          </div>
        ) : bookings.length === 0 ? (
          <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-8 text-center shadow-lg">
            <div className="w-20 h-20 bg-gradient-to-r from-blue-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-6">
              <span className="text-4xl">🎯</span>
            </div>
            <h2 className="text-xl font-bold text-gray-900 mb-3 font-helvetica">Пока нет бронирований</h2>
            <p className="text-gray-600 mb-6 font-helvetica">
              Вы еще не забронировали ни одного тура. Исследуйте наши предложения и выберите идеальную поездку!
            </p>
            <button
              onClick={() => router.push('/tours')}
              className="px-6 py-3 bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white rounded-xl font-semibold transition-all duration-200 shadow-lg font-helvetica"
            >
              Посмотреть туры
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            {bookings.map((booking) => {
              const statusInfo = getStatusInfo(booking.status);
              const actions = getBookingActions(booking);

              return (
                <div key={booking.id} className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg">
                  <div className="flex flex-col lg:flex-row lg:items-center justify-between mb-4">
                    <div className="flex items-center space-x-4 mb-4 lg:mb-0">
                      <div className="w-12 h-12 bg-gradient-to-r from-red-400 to-orange-500 rounded-full flex items-center justify-center text-white font-bold">
                        #{booking.id}
                      </div>
                      <div>
                        <h3 className="font-bold text-gray-900 font-helvetica">
                          {booking.session?.tour?.title || 'Тур'}
                        </h3>
                        <p className="text-sm text-gray-600 font-helvetica">
                          {booking.session?.date_start && formatDate(booking.session.date_start)}
                          {booking.session?.date_end && ` - ${formatDate(booking.session.date_end)}`}
                        </p>
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-4">
                      <div className={`inline-flex items-center space-x-2 px-3 py-1 rounded-full border ${statusInfo.bg} ${statusInfo.border}`}>
                        <span>{statusInfo.icon}</span>
                        <span className={`text-sm font-medium ${statusInfo.color} font-helvetica`}>
                          {statusInfo.label}
                        </span>
                      </div>
                      <div className="text-right">
                        <p className="font-bold text-lg text-red-600 font-helvetica">
                          {formatPrice(booking.final_price_paid || 0)}
                        </p>
                        <p className="text-xs text-gray-500 font-helvetica">
                          {booking.adult_count + booking.child_count || booking.seats_reserved} участн.
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* Участники */}
                  {booking.participants && booking.participants.length > 0 && (
                    <div className="mb-4">
                      <h4 className="font-semibold text-gray-900 text-sm mb-2 font-helvetica">
                        Участники ({booking.participants.length})
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {booking.participants.slice(0, 5).map((participant: any, index: number) => (
                          <div key={index} className="flex items-center space-x-2 bg-gray-50 rounded-lg px-3 py-1">
                            <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold text-white ${
                              participant.participant_type === 'child' ? 'bg-green-500' : 'bg-blue-500'
                            }`}>
                              {participant.full_name?.split(' ').map((n: string) => n[0]).join('') || 'У'}
                            </div>
                            <span className="text-sm text-gray-700 font-helvetica">
                              {participant.full_name || `${participant.first_name} ${participant.last_name}`}
                            </span>
                          </div>
                        ))}
                        {booking.participants.length > 5 && (
                          <div className="bg-gray-200 rounded-lg px-3 py-1">
                            <span className="text-sm text-gray-600 font-helvetica">
                              +{booking.participants.length - 5} еще
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Дополнительная информация */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm mb-4">
                    <div>
                      <span className="text-gray-600 font-helvetica">Создано:</span>
                      <p className="font-medium text-gray-900 font-helvetica">
                        {new Date(booking.created_at).toLocaleString('ru-RU')}
                      </p>
                    </div>
                    {booking.approved_at && (
                      <div>
                        <span className="text-gray-600 font-helvetica">Подтверждено:</span>
                        <p className="font-medium text-gray-900 font-helvetica">
                          {new Date(booking.approved_at).toLocaleString('ru-RU')}
                        </p>
                      </div>
                    )}
                    {booking.expires_at && booking.status === 'approved' && (
                      <div>
                        <span className="text-gray-600 font-helvetica">Оплатить до:</span>
                        <p className="font-medium text-orange-600 font-helvetica">
                          {new Date(booking.expires_at).toLocaleString('ru-RU')}
                        </p>
                      </div>
                    )}
                  </div>

                  {/* Комментарий */}
                  {booking.comment && (
                    <div className="mb-4">
                      <span className="text-gray-600 text-sm font-helvetica">Комментарий:</span>
                      <p className="text-gray-700 text-sm mt-1 font-helvetica bg-gray-50 rounded-lg p-3">
                        {booking.comment}
                      </p>
                    </div>
                  )}

                  {/* Причина отклонения */}
                  {booking.cancel_reason && booking.status === 'rejected' && (
                    <div className="mb-4">
                      <span className="text-red-600 text-sm font-helvetica">Причина отклонения:</span>
                      <p className="text-red-700 text-sm mt-1 font-helvetica bg-red-50 rounded-lg p-3 border border-red-200">
                        {booking.cancel_reason}
                      </p>
                    </div>
                  )}

                  {/* Действия */}
                  {actions.length > 0 && (
                    <div className="flex flex-wrap gap-2">
                      {actions.map((action, index) => (
                        <button
                          key={index}
                          onClick={action.action}
                          className={`px-4 py-2 rounded-lg text-sm font-semibold font-helvetica transition-colors ${action.className}`}
                        >
                          {action.label}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default MyBookingsPage;
