'use client';

interface PricingBreakdown {
  session_id: number;
  base_price_per_person: number;
  participants: Array<{
    name: string;
    age: number;
    type: 'adult' | 'child';
    base_price: number;
    discount_percent: number;
    individual_price: number;
  }>;
  summary: {
    adults: number;
    children: number;
    total_adult_price: number;
    total_child_price: number;
    subtotal: number;
    child_discount_amount: number;
    bonus_used: number;
    final_total: number;
  };
}

interface BookingConfirmationProps {
  booking: any;
  pricingBreakdown: PricingBreakdown | null;
  onClose: () => void;
}

const BookingConfirmation: React.FC<BookingConfirmationProps> = ({
  booking,
  pricingBreakdown,
  onClose
}) => {
  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('ru-RU', {
      style: 'decimal',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(price);
  };

  const formatPriceShort = (price: number) => {
    const thousands = Math.round(price / 1000);
    return `${thousands}к сум`;
  };

  const getStatusInfo = (status: string) => {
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
      case 'rejected':
        return {
          icon: '❌',
          label: 'Отклонено',
          color: 'text-red-600',
          bg: 'bg-red-50',
          border: 'border-red-200'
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

  const statusInfo = getStatusInfo(booking.status);

  return (
    <div className="p-6">
      {/* Успешное создание */}
      <div className="text-center mb-8">
        <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span className="text-4xl">🎉</span>
        </div>
        <h3 className="text-xl font-bold text-gray-900 mb-2 font-helvetica">
          Бронирование создано!
        </h3>
        <p className="text-gray-600 font-helvetica">
          Ваша заявка успешно отправлена и ожидает подтверждения от менеджера
        </p>
      </div>

      {/* Информация о бронировании */}
      <div className="bg-gray-50 rounded-xl p-5 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="text-sm font-medium text-gray-600 font-helvetica">Номер бронирования</label>
            <p className="font-bold text-lg text-gray-900 font-helvetica">#{booking.id}</p>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 font-helvetica">Статус</label>
            <div className={`inline-flex items-center space-x-2 px-3 py-1 rounded-full border ${statusInfo.bg} ${statusInfo.border}`}>
              <span>{statusInfo.icon}</span>
              <span className={`text-sm font-medium ${statusInfo.color} font-helvetica`}>
                {statusInfo.label}
              </span>
            </div>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 font-helvetica">Дата создания</label>
            <p className="font-medium text-gray-900 font-helvetica">
              {new Date(booking.created_at).toLocaleString('ru-RU')}
            </p>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-600 font-helvetica">Итоговая сумма</label>
            <p className="font-bold text-lg text-red-600 font-helvetica">
              {formatPriceShort(booking.final_price_paid)}
            </p>
          </div>
        </div>
      </div>

      {/* Участники */}
      {booking.participants && booking.participants.length > 0 && (
        <div className="mb-6">
          <h4 className="font-semibold text-gray-900 mb-3 font-helvetica flex items-center">
            <span className="mr-2">👥</span>
            Участники ({booking.participants.length})
          </h4>
          <div className="space-y-2">
            {booking.participants.map((participant: any, index: number) => (
              <div key={index} className="flex items-center justify-between p-3 bg-white rounded-lg border">
                <div className="flex items-center space-x-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white ${
                    participant.participant_type === 'child' ? 'bg-green-500' : 'bg-blue-500'
                  }`}>
                    {participant.full_name?.split(' ').map((n: string) => n[0]).join('') || 'У'}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900 text-sm font-helvetica">
                      {participant.full_name || `${participant.first_name} ${participant.last_name}`}
                    </p>
                    <p className="text-xs text-gray-600 font-helvetica">
                      {participant.current_age || participant.age_at_booking} лет • 
                      {participant.participant_type === 'child' ? ' Ребенок' : ' Взрослый'}
                      {participant.discount_applied > 0 && (
                        <span className="text-green-600 ml-1">(-{participant.discount_applied}%)</span>
                      )}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-gray-900 text-sm font-helvetica">
                    {formatPrice(participant.individual_price || 0)} сум
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Детализация цены */}
      {pricingBreakdown && (
        <div className="bg-blue-50 rounded-xl p-5 border border-blue-200 mb-6">
          <h4 className="font-semibold text-gray-900 mb-3 font-helvetica flex items-center">
            <span className="mr-2">📊</span>
            Детализация оплаты
          </h4>
          
          <div className="space-y-2 text-sm">
            {pricingBreakdown.summary.adults > 0 && (
              <div className="flex justify-between">
                <span className="text-gray-700 font-helvetica">
                  Взрослые ({pricingBreakdown.summary.adults} чел.)
                </span>
                <span className="font-medium font-helvetica">
                  {formatPrice(pricingBreakdown.summary.total_adult_price)} сум
                </span>
              </div>
            )}

            {pricingBreakdown.summary.children > 0 && (
              <div className="flex justify-between">
                <span className="text-gray-700 font-helvetica">
                  Дети ({pricingBreakdown.summary.children} чел.)
                </span>
                <span className="font-medium font-helvetica">
                  {formatPrice(pricingBreakdown.summary.total_child_price)} сум
                </span>
              </div>
            )}

            {pricingBreakdown.summary.child_discount_amount > 0 && (
              <div className="flex justify-between">
                <span className="text-green-600 font-helvetica">💚 Детская скидка</span>
                <span className="text-green-600 font-helvetica">
                  -{formatPrice(pricingBreakdown.summary.child_discount_amount)} сум
                </span>
              </div>
            )}

            <div className="border-t border-blue-200 pt-2 mt-2">
              <div className="flex justify-between font-semibold">
                <span className="text-gray-900 font-helvetica">Итого к оплате</span>
                <span className="text-red-600 font-helvetica">
                  {formatPrice(pricingBreakdown.summary.final_total)} сум
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Следующие шаги */}
      <div className="bg-gradient-to-r from-yellow-50 to-orange-50 rounded-xl p-5 border border-yellow-200 mb-6">
        <h4 className="font-semibold text-gray-900 mb-3 font-helvetica flex items-center">
          <span className="mr-2">📋</span>
          Что дальше?
        </h4>
        <div className="space-y-3 text-sm">
          <div className="flex items-start space-x-3">
            <span className="text-yellow-600 mt-0.5">⏳</span>
            <div>
              <p className="font-medium text-gray-900 font-helvetica">1. Ожидание подтверждения</p>
              <p className="text-gray-600 font-helvetica">
                Менеджер рассмотрит вашу заявку в течение 30 минут и свяжется с вами
              </p>
            </div>
          </div>
          <div className="flex items-start space-x-3">
            <span className="text-blue-600 mt-0.5">💳</span>
            <div>
              <p className="font-medium text-gray-900 font-helvetica">2. Оплата</p>
              <p className="text-gray-600 font-helvetica">
                После подтверждения у вас будет 1 час для оплаты через Telegram-бот
              </p>
            </div>
          </div>
          <div className="flex items-start space-x-3">
            <span className="text-green-600 mt-0.5">🎯</span>
            <div>
              <p className="font-medium text-gray-900 font-helvetica">3. Готово!</p>
              <p className="text-gray-600 font-helvetica">
                После оплаты вы получите все детали поездки и контакты гида
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Контактная информация */}
      <div className="bg-gray-50 rounded-xl p-4 mb-6">
        <h4 className="font-semibold text-gray-900 mb-2 font-helvetica flex items-center">
          <span className="mr-2">📞</span>
          Нужна помощь?
        </h4>
        <p className="text-sm text-gray-600 font-helvetica mb-2">
          Если у вас есть вопросы, вы можете связаться с нами:
        </p>
        <div className="space-y-1 text-sm">
          <p className="text-gray-700 font-helvetica">📱 Telegram: @circle_support</p>
          <p className="text-gray-700 font-helvetica">📞 Телефон: +998 90 123 45 67</p>
          <p className="text-gray-700 font-helvetica">⏰ Работаем: 9:00 - 21:00</p>
        </div>
      </div>

      {/* Кнопки действий */}
      <div className="flex flex-col sm:flex-row gap-3">
        <button
          onClick={() => {
            // Копируем номер бронирования в буфер обмена
            navigator.clipboard.writeText(`#${booking.id}`);
            alert('Номер бронирования скопирован!');
          }}
          className="flex-1 py-3 px-4 bg-blue-100 hover:bg-blue-200 text-blue-700 rounded-xl font-semibold font-helvetica transition-colors flex items-center justify-center space-x-2"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
          </svg>
          <span>Копировать номер</span>
        </button>
        
        <button
          onClick={onClose}
          className="flex-1 py-3 px-4 bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white rounded-xl font-semibold font-helvetica transition-all shadow-lg"
        >
          Закрыть
        </button>
      </div>
    </div>
  );
};

export default BookingConfirmation;
