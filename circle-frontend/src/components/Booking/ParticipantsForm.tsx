'use client';

import { useState, useEffect } from 'react';
import { Participant } from './BookingForm';
import { bookingsApi, ClientSearchResult } from '@/lib/api';

interface ParticipantsFormProps {
  participants: Participant[];
  onParticipantsChange: (participants: Participant[]) => void;
  onNext: () => void;
  maxParticipants: number;
  currentUser?: any;
}

const ParticipantsForm: React.FC<ParticipantsFormProps> = ({
  participants,
  onParticipantsChange,
  onNext,
  maxParticipants,
  currentUser
}) => {
  const [errors, setErrors] = useState<{[key: string]: string}>({});
  const [searchingPhone, setSearchingPhone] = useState<{[key: number]: boolean}>({});
  const [phoneSearchResults, setPhoneSearchResults] = useState<{[key: number]: ClientSearchResult}>({});

  const updateParticipant = (index: number, field: keyof Participant, value: string | number) => {
    const updatedParticipants = [...participants];
    updatedParticipants[index] = {
      ...updatedParticipants[index],
      [field]: value
    };

    // Автоматически рассчитываем возраст
    if (field === 'birth_year') {
      const age = new Date().getFullYear() - Number(value);
      updatedParticipants[index].age = age;
    }

    onParticipantsChange(updatedParticipants);
    
    // Очищаем ошибки для этого поля
    const errorKey = `${index}_${field}`;
    if (errors[errorKey]) {
      setErrors(prev => {
        const newErrors = { ...prev };
        delete newErrors[errorKey];
        return newErrors;
      });
    }

    // Если обновили номер телефона, ищем клиента в базе
    if (field === 'phone_number' && typeof value === 'string') {
      searchClientByPhone(index, value);
    }
  };

  const searchClientByPhone = async (index: number, phone: string) => {
    // Базовая валидация номера (+998)
    const cleanPhone = phone.replace(/\s+/g, '');
    if (cleanPhone.length < 13 || !cleanPhone.startsWith('+998')) {
      setPhoneSearchResults(prev => ({ ...prev, [index]: { found: false } }));
      return;
    }

    setSearchingPhone(prev => ({ ...prev, [index]: true }));
    
    try {
      const result = await bookingsApi.findClientByPhone(cleanPhone);
      setPhoneSearchResults(prev => ({ ...prev, [index]: result }));
      
      // Если клиент найден, предлагаем автозаполнение
      if (result.found && result.first_name && result.last_name && result.birth_year) {
        const updatedParticipants = [...participants];
        updatedParticipants[index] = {
          ...updatedParticipants[index],
          first_name: result.first_name,
          last_name: result.last_name,
          birth_year: result.birth_year,
          found_in_database: true,
          source: result.source
        };
        onParticipantsChange(updatedParticipants);
      }
    } catch (error) {
      console.error('Ошибка поиска клиента:', error);
      setPhoneSearchResults(prev => ({ ...prev, [index]: { found: false } }));
    } finally {
      setSearchingPhone(prev => ({ ...prev, [index]: false }));
    }
  };

  const addParticipant = () => {
    if (participants.length >= maxParticipants) return;
    
    const newParticipant: Participant = {
      id: Date.now().toString(),
      first_name: '',
      last_name: '',
      phone_number: '',
      birth_year: new Date().getFullYear() - 25
    };
    
    onParticipantsChange([...participants, newParticipant]);
  };

  const removeParticipant = (index: number) => {
    if (participants.length <= 1) return;
    
    const updatedParticipants = participants.filter((_, i) => i !== index);
    onParticipantsChange(updatedParticipants);
  };

  const validateForm = () => {
    const newErrors: {[key: string]: string} = {};
    
    participants.forEach((participant, index) => {
      if (!participant.first_name.trim()) {
        newErrors[`${index}_first_name`] = 'Введите имя';
      }
      if (!participant.last_name.trim()) {
        newErrors[`${index}_last_name`] = 'Введите фамилию';
      }
      if (!participant.phone_number.trim()) {
        newErrors[`${index}_phone_number`] = 'Введите номер телефона';
      } else if (!/^\+?[\d\s-()]+$/.test(participant.phone_number)) {
        newErrors[`${index}_phone_number`] = 'Неверный формат номера';
      }
      if (!participant.birth_year || participant.birth_year < 1900 || participant.birth_year > new Date().getFullYear()) {
        newErrors[`${index}_birth_year`] = 'Введите корректный год рождения';
      }
    });

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (validateForm()) {
      onNext();
    }
  };

  const calculateAge = (birthYear: number) => {
    return new Date().getFullYear() - birthYear;
  };

  return (
    <div className="p-4">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-gray-900 mb-1 font-helvetica flex items-center">
          <span className="mr-2 text-sm">👥</span>
          Участники поездки
        </h3>
        <p className="text-xs text-gray-600 font-helvetica">
          Укажите данных всех участников. Начните с номера телефона для автозаполнения.
        </p>
      </div>

      {/* Основной участник - только показ данных */}
      {currentUser && participants.length > 0 && participants[0].found_in_database && (
        <div className="mb-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
          <div className="flex items-center justify-between mb-2">
            <h4 className="text-sm font-medium text-blue-900 font-helvetica">
              👤 Основной участник (вы)
            </h4>
            <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-700">
              ✅ Circle пользователь
            </span>
          </div>
          <div className="text-xs text-blue-800 font-helvetica">
            <p><strong>{participants[0].first_name} {participants[0].last_name}</strong></p>
            <p>{participants[0].phone_number} • {participants[0].birth_year} г.р.</p>
          </div>
        </div>
      )}

      {/* Дополнительные участники */}
      <div className="space-y-4 max-h-80 overflow-y-auto">
        {participants.map((participant, index) => {
          const searchResult = phoneSearchResults[index];
          const isSearching = searchingPhone[index];
          
          // Скрываем основного участника если это пользователь Circle
          if (index === 0 && currentUser && participant.found_in_database) {
            return null;
          }
          
          return (
            <div key={participant.id || index} className="bg-gray-50 rounded-lg p-3 relative">
              {/* Удаление участника */}
              {(participants.length > 1 || (index > 0)) && (
                <button
                  onClick={() => removeParticipant(index)}
                  className="absolute top-2 right-2 p-1 text-red-500 hover:bg-red-100 rounded-md transition-colors"
                  title="Удалить участника"
                >
                  <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              )}

              {/* Заголовок участника */}
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-sm font-medium text-gray-900 font-helvetica">
                  {index === 0 ? '👤 Основной участник' : `👥 Участник ${index}`}
                </h4>
                
                {/* Статус поиска/найденности */}
                {isSearching && (
                  <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-blue-50 text-blue-600 flex items-center">
                    <svg className="animate-spin -ml-0.5 mr-0.5 h-2.5 w-2.5 text-blue-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Поиск...
                  </span>
                )}
                
                {!isSearching && searchResult?.found && (
                  <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-green-50 text-green-600">
                    ✅ В базе
                  </span>
                )}
                
                {!isSearching && searchResult && !searchResult.found && participant.phone_number && (
                  <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-yellow-50 text-yellow-600">
                    ➕ Новый
                  </span>
                )}
              </div>

              {/* Поля формы - сначала телефон */}
              <div className="space-y-3">
                {/* Телефон - первое поле */}
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1 font-helvetica">
                    Номер телефона *
                  </label>
                  <input
                    type="tel"
                    value={participant.phone_number}
                    onChange={(e) => updateParticipant(index, 'phone_number', e.target.value)}
                    className={`w-full px-2.5 py-1.5 border rounded-md text-sm font-helvetica transition-colors ${
                      errors[`${index}_phone_number`] ? 'border-red-500 bg-red-50' : 'border-gray-300 focus:border-red-500 focus:ring-1 focus:ring-red-500'
                    }`}
                    placeholder="+998 90 123 45 67"
                  />
                  {errors[`${index}_phone_number`] && (
                    <p className="text-red-500 text-xs mt-1 font-helvetica">{errors[`${index}_phone_number`]}</p>
                  )}
                </div>

                {/* Имя и Фамилия в одной строке */}
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="block text-xs font-medium text-gray-700 mb-1 font-helvetica">
                      Имя *
                    </label>
                    <input
                      type="text"
                      value={participant.first_name}
                      onChange={(e) => updateParticipant(index, 'first_name', e.target.value)}
                      className={`w-full px-2.5 py-1.5 border rounded-md text-sm font-helvetica transition-colors ${
                        errors[`${index}_first_name`] ? 'border-red-500 bg-red-50' : 'border-gray-300 focus:border-red-500 focus:ring-1 focus:ring-red-500'
                      }`}
                      placeholder="Имя"
                    />
                    {errors[`${index}_first_name`] && (
                      <p className="text-red-500 text-xs mt-1 font-helvetica">{errors[`${index}_first_name`]}</p>
                    )}
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-gray-700 mb-1 font-helvetica">
                      Фамилия *
                    </label>
                    <input
                      type="text"
                      value={participant.last_name}
                      onChange={(e) => updateParticipant(index, 'last_name', e.target.value)}
                      className={`w-full px-2.5 py-1.5 border rounded-md text-sm font-helvetica transition-colors ${
                        errors[`${index}_last_name`] ? 'border-red-500 bg-red-50' : 'border-gray-300 focus:border-red-500 focus:ring-1 focus:ring-red-500'
                      }`}
                      placeholder="Фамилия"
                    />
                    {errors[`${index}_last_name`] && (
                      <p className="text-red-500 text-xs mt-1 font-helvetica">{errors[`${index}_last_name`]}</p>
                    )}
                  </div>
                </div>

                {/* Год рождения */}
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1 font-helvetica">
                    Год рождения *
                  </label>
                  <input
                    type="number"
                    value={participant.birth_year}
                    onChange={(e) => updateParticipant(index, 'birth_year', parseInt(e.target.value) || new Date().getFullYear() - 25)}
                    min={1900}
                    max={new Date().getFullYear()}
                    className={`w-full px-2.5 py-1.5 border rounded-md text-sm font-helvetica transition-colors ${
                      errors[`${index}_birth_year`] ? 'border-red-500 bg-red-50' : 'border-gray-300 focus:border-red-500 focus:ring-1 focus:ring-red-500'
                    }`}
                    placeholder="1990"
                  />
                  {errors[`${index}_birth_year`] && (
                    <p className="text-red-500 text-xs mt-1 font-helvetica">{errors[`${index}_birth_year`]}</p>
                  )}
                  {participant.birth_year && !errors[`${index}_birth_year`] && (
                    <p className="text-gray-500 text-xs mt-1 font-helvetica">
                      Возраст: {calculateAge(participant.birth_year)} лет
                    </p>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Добавить участника */}
      {participants.length < maxParticipants && (
        <button
          onClick={addParticipant}
          className="w-full mt-3 py-2 border-2 border-dashed border-gray-300 hover:border-red-400 text-gray-600 hover:text-red-600 rounded-lg text-sm font-helvetica transition-colors flex items-center justify-center space-x-2"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
          </svg>
          <span>Добавить участника ({participants.length}/{maxParticipants})</span>
        </button>
      )}

      {/* Информационные блоки */}
      <div className="mt-4 space-y-2">
        <div className="bg-blue-50 border border-blue-200 rounded-md p-2">
          <div className="flex items-center space-x-1.5 mb-1">
            <span className="text-blue-600 text-sm">🔍</span>
            <span className="font-medium text-blue-800 text-xs font-helvetica">Автозаполнение</span>
          </div>
          <p className="text-blue-700 text-xs font-helvetica">
            Начните с номера телефона - мы автоматически заполним данные из базы.
          </p>
        </div>

        <div className="bg-green-50 border border-green-200 rounded-md p-2">
          <div className="flex items-center space-x-1.5 mb-1">
            <span className="text-green-600 text-sm">🔒</span>
            <span className="font-medium text-green-800 text-xs font-helvetica">Безопасность</span>
          </div>
          <p className="text-green-700 text-xs font-helvetica">
            Данные защищены и используются только для бронирования.
          </p>
        </div>
      </div>

      {/* Кнопка продолжить */}
      <div className="mt-4 flex justify-end">
        <button
          onClick={handleNext}
          disabled={participants.some(p => !p.first_name || !p.last_name || !p.phone_number || !p.birth_year)}
          className={`px-4 py-2 rounded-lg text-sm font-medium font-helvetica transition-all ${
            participants.some(p => !p.first_name || !p.last_name || !p.phone_number || !p.birth_year)
              ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
              : 'bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white shadow-md hover:shadow-lg'
          }`}
        >
          Продолжить к расчету →
        </button>
      </div>
    </div>
  );
};

export default ParticipantsForm;
