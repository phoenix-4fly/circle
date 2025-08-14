'use client';

import { Participant } from './BookingForm';

interface PricingBreakdown {
  session_id: number;
  base_price_per_person: number;
  total_participants: number;
  total_amount: number;
  total_discount: number;
  bonus_used: number;
  final_price: number;
  participants_breakdown: Array<{
    name: string;
    age: number;
    phone: string;
    ticket_status: string;
  }>;
}

interface PriceCalculatorProps {
  participants: Participant[];
  pricingBreakdown: PricingBreakdown | null;
  isCalculating: boolean;
  comment: string;
  promoCode: string;
  bonusAmount: number;
  onCommentChange: (comment: string) => void;
  onPromoCodeChange: (code: string) => void;
  onBonusAmountChange: (amount: number) => void;
  onRecalculate: () => void;
  onBack: () => void;
  onNext: () => void;
  onSubmit: () => void;
  isSubmitting: boolean;
}

const PriceCalculator: React.FC<PriceCalculatorProps> = ({
  participants,
  pricingBreakdown,
  isCalculating,
  comment,
  promoCode,
  bonusAmount,
  onCommentChange,
  onPromoCodeChange,
  onBonusAmountChange,
  onRecalculate,
  onBack,
  onNext,
  onSubmit,
  isSubmitting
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

  return (
    <div className="p-6">
      {/* Заголовок */}
      <div className="mb-6">
        <h3 className="text-lg font-bold text-gray-900 mb-2 font-helvetica flex items-center">
          <span className="mr-2">💰</span>
          Расчет стоимости
        </h3>
        <p className="text-sm text-gray-600 font-helvetica">
          Проверьте детали бронирования и итоговую стоимость.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Левая колонка - Участники и расчеты */}
        <div className="space-y-6">
          {/* Список участников */}
          <div className="bg-gray-50 rounded-xl p-4">
            <h4 className="font-semibold text-gray-900 mb-3 font-helvetica flex items-center">
              <span className="mr-2">👥</span>
              Участники ({participants.length})
            </h4>
            
            {isCalculating ? (
              <div className="text-center py-4">
                <div className="animate-spin w-6 h-6 border-2 border-red-500 border-t-transparent rounded-full mx-auto mb-2"></div>
                <p className="text-gray-600 text-sm font-helvetica">Рассчитываем стоимость...</p>
              </div>
            ) : pricingBreakdown ? (
              <div className="space-y-3">
                {participants.map((participant, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-white rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white bg-blue-500">
                        {participant.first_name[0]}{participant.last_name[0]}
                      </div>
                      <div>
                        <p className="font-medium text-gray-900 text-sm font-helvetica">
                          {participant.first_name} {participant.last_name}
                        </p>
                        <p className="text-xs text-gray-600 font-helvetica">
                          {participant.age} лет
                          {participant.found_in_database && (
                            <span className="text-green-600 ml-1">• В базе</span>
                          )}
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-gray-900 text-sm font-helvetica">
                        {formatPrice(pricingBreakdown.base_price_per_person)} сум
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-4 text-gray-500">
                <p className="text-sm font-helvetica">Загрузка данных участников...</p>
              </div>
            )}
          </div>

          {/* Дополнительные опции */}
          <div className="space-y-4">
            {/* Промокод */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2 font-helvetica">
                🎫 Промокод (опционально)
              </label>
              <div className="flex space-x-2">
                <input
                  type="text"
                  value={promoCode}
                  onChange={(e) => onPromoCodeChange(e.target.value.toUpperCase())}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg font-helvetica focus:border-red-500 focus:ring-1 focus:ring-red-500"
                  placeholder="Введите промокод"
                />
                <button
                  onClick={onRecalculate}
                  className="px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg font-helvetica transition-colors"
                >
                  Применить
                </button>
              </div>
            </div>

            {/* Использование бонусов */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2 font-helvetica">
                💎 Использовать бонусы (опционально)
              </label>
              <div className="flex space-x-2">
                <input
                  type="number"
                  value={bonusAmount}
                  onChange={(e) => onBonusAmountChange(Number(e.target.value) || 0)}
                  min={0}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg font-helvetica focus:border-red-500 focus:ring-1 focus:ring-red-500"
                  placeholder="0"
                />
                <span className="px-3 py-2 bg-gray-100 rounded-lg text-gray-600 text-sm font-helvetica">сум</span>
              </div>
              <p className="text-xs text-gray-500 mt-1 font-helvetica">
                У вас доступно: 0 бонусных сумов
              </p>
            </div>

            {/* Комментарий */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2 font-helvetica">
                💬 Комментарий к заказу (опционально)
              </label>
              <textarea
                value={comment}
                onChange={(e) => onCommentChange(e.target.value)}
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg font-helvetica focus:border-red-500 focus:ring-1 focus:ring-red-500"
                placeholder="Укажите особые пожелания или вопросы..."
              />
            </div>
          </div>
        </div>

        {/* Правая колонка - Итоговый расчет */}
        <div className="space-y-6">
          {/* Детальный расчет */}
          {pricingBreakdown && (
            <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-5 border border-blue-200">
              <h4 className="font-semibold text-gray-900 mb-4 font-helvetica flex items-center">
                <span className="mr-2">📊</span>
                Детальный расчет
              </h4>
              
              <div className="space-y-3">
                {/* Участники */}
                <div className="flex justify-between items-center">
                  <span className="text-gray-700 font-helvetica">
                    Участники ({pricingBreakdown.total_participants} чел.)
                  </span>
                  <span className="font-medium font-helvetica">
                    {formatPrice(pricingBreakdown.total_amount)} сум
                  </span>
                </div>

                {/* Скидки */}
                {pricingBreakdown.total_discount > 0 && (
                  <div className="flex justify-between items-center">
                    <span className="text-green-600 font-helvetica">🎫 Скидки</span>
                    <span className="text-green-600 font-helvetica">
                      -{formatPrice(pricingBreakdown.total_discount)} сум
                    </span>
                  </div>
                )}

                {/* Бонусы */}
                {pricingBreakdown.bonus_used > 0 && (
                  <div className="flex justify-between items-center">
                    <span className="text-purple-600 font-helvetica">💎 Бонусы</span>
                    <span className="text-purple-600 font-helvetica">
                      -{formatPrice(pricingBreakdown.bonus_used)} сум
                    </span>
                  </div>
                )}

                {/* Итоговая сумма */}
                <div className="border-t border-blue-200 pt-3">
                  <div className="flex justify-between items-center">
                    <span className="text-lg font-bold text-gray-900 font-helvetica">К оплате</span>
                    <span className="text-xl font-bold text-red-600 font-helvetica">
                      {formatPriceShort(pricingBreakdown.final_price)}
                    </span>
                  </div>
                </div>
              </div>

              {/* Экономия */}
              {(pricingBreakdown.total_discount > 0 || pricingBreakdown.bonus_used > 0) && (
                <div className="mt-4 p-3 bg-green-100 rounded-lg border border-green-200">
                  <div className="flex items-center space-x-2">
                    <span className="text-green-600">🎉</span>
                    <span className="text-green-800 font-semibold text-sm font-helvetica">
                      Общая экономия: {formatPrice(pricingBreakdown.total_discount + pricingBreakdown.bonus_used)} сум
                    </span>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Условия бронирования */}
          <div className="bg-gray-50 rounded-xl p-4">
            <h4 className="font-semibold text-gray-900 mb-3 font-helvetica flex items-center">
              <span className="mr-2">📋</span>
              Условия бронирования
            </h4>
            <div className="space-y-2 text-sm text-gray-700 font-helvetica">
              <div className="flex items-start space-x-2">
                <span className="text-blue-500 mt-0.5">ℹ️</span>
                <span>Бронирование требует подтверждения от менеджера</span>
              </div>
              <div className="flex items-start space-x-2">
                <span className="text-green-500 mt-0.5">⏰</span>
                <span>У вас есть 1 час на оплату после подтверждения</span>
              </div>
              <div className="flex items-start space-x-2">
                <span className="text-orange-500 mt-0.5">↩️</span>
                <span>Отмена возможна за 48 часов до начала (возврат 80%)</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Кнопки навигации */}
      <div className="mt-8 flex justify-between">
        <button
          onClick={onBack}
          className="px-6 py-3 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-xl font-semibold font-helvetica transition-colors"
        >
          ← Назад к участникам
        </button>

        <button
          onClick={onSubmit}
          disabled={isSubmitting || !pricingBreakdown}
          className={`px-8 py-3 rounded-xl font-semibold font-helvetica transition-all ${
            isSubmitting || !pricingBreakdown
              ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
              : 'bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 text-white shadow-lg hover:shadow-xl'
          }`}
        >
          {isSubmitting ? (
            <div className="flex items-center space-x-2">
              <div className="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full"></div>
              <span>Создаем бронирование...</span>
            </div>
          ) : (
            '✅ Подтвердить бронирование'
          )}
        </button>
      </div>
    </div>
  );
};

export default PriceCalculator;
