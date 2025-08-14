'use client';

import { useState, useEffect } from 'react';
import { bookingsApi } from '@/lib/api';
import ParticipantsForm from './ParticipantsForm';
import PriceCalculator from './PriceCalculator';
import BookingConfirmation from './BookingConfirmation';

interface BookingFormProps {
  session: any;
  tourTitle: string;
  isOpen: boolean;
  onClose: () => void;
  currentUser?: any;
}

export interface Participant {
  id?: string;
  first_name: string;
  last_name: string;
  phone_number: string;
  birth_year: number;
  age?: number;
  found_in_database?: boolean;
  source?: string;
}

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

const BookingForm: React.FC<BookingFormProps> = ({ session, tourTitle, isOpen, onClose, currentUser }) => {
  const [step, setStep] = useState<'participants' | 'price' | 'confirmation'>('participants');
  const [participants, setParticipants] = useState<Participant[]>([]);

  // Инициализация участников с данными пользователя
  useEffect(() => {
    if (currentUser && participants.length === 0) {
      setParticipants([{
        id: '1',
        first_name: currentUser.first_name || '',
        last_name: currentUser.last_name || '',
        phone_number: currentUser.phone_number || '',
        birth_year: currentUser.birth_year || new Date().getFullYear() - 25,
        found_in_database: true,
        source: 'circle'
      }]);
    }
  }, [currentUser, participants.length]);
  const [pricingBreakdown, setPricingBreakdown] = useState<PricingBreakdown | null>(null);
  const [isCalculating, setIsCalculating] = useState(false);
  const [comment, setComment] = useState('');
  const [promoCode, setPromoCode] = useState('');
  const [bonusAmount, setBonusAmount] = useState(0);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [bookingResult, setBookingResult] = useState<any>(null);

  // Автоматический расчет цены при изменении участников
  useEffect(() => {
    if (participants.some(p => p.first_name && p.last_name && p.birth_year)) {
      calculatePrice();
    }
  }, [participants]);

  const calculatePrice = async () => {
    if (!session || participants.length === 0) return;

    setIsCalculating(true);
    try {
      const validParticipants = participants.filter(p => p.first_name && p.last_name && p.birth_year);
      if (validParticipants.length === 0) return;

      const breakdown = await bookingsApi.calculatePrice({
        session_id: session.id,
        participants: validParticipants,
        promo_code: promoCode || undefined,
        bonus_used: bonusAmount
      });

      setPricingBreakdown(breakdown);
    } catch (error) {
      console.error('Ошибка расчета цены:', error);
    } finally {
      setIsCalculating(false);
    }
  };

  const handleSubmitBooking = async () => {
    if (!session || !pricingBreakdown) return;

    setIsSubmitting(true);
    try {
      const validParticipants = participants.filter(p => p.first_name && p.last_name && p.birth_year);
      
      const result = await bookingsApi.createBookingWithParticipants({
        session: session.id,
        participants: validParticipants,
        comment,
        promo_code: promoCode || undefined,
        bonus_used_amount: bonusAmount
      });

      setBookingResult(result);
      setStep('confirmation');
    } catch (error) {
      console.error('Ошибка создания бронирования:', error);
      alert('Ошибка при создании бронирования. Попробуйте еще раз.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const formatPrice = (price: number) => {
    const thousands = Math.round(price / 1000);
    return `${thousands}к сум`;
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="flex items-center justify-center min-h-screen p-4">
        {/* Фон оверлея */}
        <div 
          className="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity"
          onClick={onClose}
        />
        
        {/* Модальное окно */}
        <div className="relative bg-white rounded-2xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
          {/* Заголовок */}
          <div className="bg-gradient-to-r from-red-500 to-orange-500 text-white p-6">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold font-helvetica">🎯 Бронирование тура</h2>
                <p className="text-white/90 text-sm font-helvetica mt-1">{tourTitle}</p>
                <p className="text-white/80 text-xs font-helvetica">
                  {new Date(session?.date_start).toLocaleDateString('ru-RU')} - {new Date(session?.date_end).toLocaleDateString('ru-RU')}
                </p>
              </div>
              <button
                onClick={onClose}
                className="p-2 hover:bg-white/20 rounded-lg transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            {/* Индикатор прогресса */}
            <div className="mt-4 flex items-center space-x-4">
              {[
                { id: 'participants', label: 'Участники', icon: '👥' },
                { id: 'price', label: 'Цена', icon: '💰' },
                { id: 'confirmation', label: 'Подтверждение', icon: '✅' }
              ].map((stepItem, index) => (
                <div key={stepItem.id} className="flex items-center">
                  <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm transition-all ${
                    step === stepItem.id 
                      ? 'bg-white text-red-500 shadow-lg' 
                      : index < Object.keys({ participants: 0, price: 1, confirmation: 2 })[step as keyof typeof step] 
                        ? 'bg-white/30 text-white' 
                        : 'bg-white/10 text-white/60'
                  }`}>
                    <span>{stepItem.icon}</span>
                    <span className="font-helvetica">{stepItem.label}</span>
                  </div>
                  {index < 2 && (
                    <svg className="w-4 h-4 mx-2 text-white/60" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clipRule="evenodd" />
                    </svg>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Содержимое */}
          <div className="overflow-y-auto max-h-[calc(90vh-140px)]">
            {step === 'participants' && (
              <ParticipantsForm
                participants={participants}
                onParticipantsChange={setParticipants}
                onNext={() => setStep('price')}
                maxParticipants={session?.available_seats || 10}
                currentUser={currentUser}
              />
            )}

            {step === 'price' && (
              <PriceCalculator
                participants={participants}
                pricingBreakdown={pricingBreakdown}
                isCalculating={isCalculating}
                comment={comment}
                promoCode={promoCode}
                bonusAmount={bonusAmount}
                onCommentChange={setComment}
                onPromoCodeChange={setPromoCode}
                onBonusAmountChange={setBonusAmount}
                onRecalculate={calculatePrice}
                onBack={() => setStep('participants')}
                onNext={() => setStep('confirmation')}
                isSubmitting={isSubmitting}
                onSubmit={handleSubmitBooking}
              />
            )}

            {step === 'confirmation' && bookingResult && (
              <BookingConfirmation
                booking={bookingResult}
                pricingBreakdown={pricingBreakdown}
                onClose={onClose}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default BookingForm;
