'use client';

import { useState } from 'react';
import { Tour } from '@/lib/api';

interface TourProgramProps {
  tour: Tour;
}

const TourProgram = ({ tour }: TourProgramProps) => {
  const [expandedDay, setExpandedDay] = useState<number | null>(null);

  // Если нет программы, показываем старую версию или заглушку
  if (!tour.program) {
    if (tour.schedule && tour.schedule.length > 0) {
      return (
        <div className="space-y-3">
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mb-4">
            <p className="text-sm text-yellow-800 font-helvetica">
              📅 Показана упрощенная программа тура. Полная программа уточняется.
            </p>
          </div>
          {tour.schedule.map((day) => (
            <div key={day.id} className="border border-gray-200 rounded-lg p-4">
              <h4 className="font-semibold text-base mb-2 font-helvetica">
                День {day.day}: {day.title}
              </h4>
              <p className="text-sm text-gray-700 leading-relaxed font-helvetica">
                {day.description}
              </p>
            </div>
          ))}
        </div>
      );
    }

    return (
      <div className="text-center py-6 text-gray-500">
        <span className="text-3xl block mb-2">📅</span>
        <p className="text-sm font-helvetica">Программа тура уточняется</p>
      </div>
    );
  }

  const { program } = tour;

  const toggleDay = (dayNumber: number) => {
    setExpandedDay(expandedDay === dayNumber ? null : dayNumber);
  };

  const getDifficultyIcon = (level: string) => {
    switch (level) {
      case 'easy': return '🟢';
      case 'moderate': return '🟡';
      case 'hard': return '🔴';
      default: return '⚪';
    }
  };

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'sightseeing': return '🏛️';
      case 'museum': return '🏛️';
      case 'transport': return '🚌';
      case 'meal': return '🍽️';
      case 'shopping': return '🛍️';
      case 'rest': return '😴';
      case 'activity': return '🎯';
      case 'accommodation': return '🏨';
      default: return '📍';
    }
  };

  return (
    <div className="space-y-4">
      {/* Общий обзор программы */}
      {program.overview && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
          <h3 className="font-semibold text-blue-800 mb-2 font-helvetica">
            📋 Обзор программы
          </h3>
          <p className="text-sm text-blue-700 font-helvetica">{program.overview}</p>
        </div>
      )}

      {/* Важные заметки */}
      {program.important_notes && (
        <div className="bg-orange-50 border border-orange-200 rounded-lg p-4 mb-4">
          <h3 className="font-semibold text-orange-800 mb-2 font-helvetica">
            ⚠️ Важные заметки
          </h3>
          <p className="text-sm text-orange-700 font-helvetica">{program.important_notes}</p>
        </div>
      )}

      {/* Дни программы */}
      <div className="space-y-3">
        {program.days.map((day) => (
          <div key={day.id} className="border border-gray-200 rounded-lg overflow-hidden">
            {/* Заголовок дня (всегда видимый) */}
            <div
              onClick={() => toggleDay(day.day_number)}
              className="p-4 bg-gray-50 cursor-pointer hover:bg-gray-100 transition-colors"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-red-500 text-white rounded-full flex items-center justify-center text-sm font-bold">
                    {day.day_number}
                  </div>
                  <div>
                    <h4 className="font-semibold text-base font-helvetica">
                      {day.title}
                    </h4>
                    <div className="flex items-center space-x-4 text-sm text-gray-600 font-helvetica">
                      {day.duration_display && (
                        <span>⏰ {day.duration_display}</span>
                      )}
                      {day.meals_display && day.meals_display !== 'Не включено' && (
                        <span>🍽️ {day.meals_display}</span>
                      )}
                      <span>{getDifficultyIcon(day.difficulty_level)} {day.difficulty_level_display}</span>
                    </div>
                  </div>
                </div>
                <div className="text-gray-400">
                  {expandedDay === day.day_number ? '▲' : '▼'}
                </div>
              </div>
            </div>

            {/* Детали дня (раскрывающиеся) */}
            {expandedDay === day.day_number && (
              <div className="p-4 bg-white border-t border-gray-200">
                {/* Основное описание */}
                {day.description && (
                  <div className="mb-4">
                    <p className="text-sm text-gray-700 leading-relaxed font-helvetica">
                      {day.description}
                    </p>
                  </div>
                )}

                {/* Информация о дне */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4 text-sm">
                  {day.starting_location && (
                    <div className="flex items-start space-x-2">
                      <span className="text-green-600">📍</span>
                      <div>
                        <div className="font-medium text-gray-900">Начало</div>
                        <div className="text-gray-600">{day.starting_location}</div>
                      </div>
                    </div>
                  )}
                  
                  {day.ending_location && (
                    <div className="flex items-start space-x-2">
                      <span className="text-red-600">🏁</span>
                      <div>
                        <div className="font-medium text-gray-900">Окончание</div>
                        <div className="text-gray-600">{day.ending_location}</div>
                      </div>
                    </div>
                  )}

                  {day.transport_info && (
                    <div className="flex items-start space-x-2">
                      <span>🚌</span>
                      <div>
                        <div className="font-medium text-gray-900">Транспорт</div>
                        <div className="text-gray-600">{day.transport_info}</div>
                      </div>
                    </div>
                  )}

                  {day.accommodation_info && (
                    <div className="flex items-start space-x-2">
                      <span>🏨</span>
                      <div>
                        <div className="font-medium text-gray-900">Проживание</div>
                        <div className="text-gray-600">{day.accommodation_info}</div>
                      </div>
                    </div>
                  )}

                  {day.distance_km && (
                    <div className="flex items-start space-x-2">
                      <span>📏</span>
                      <div>
                        <div className="font-medium text-gray-900">Расстояние</div>
                        <div className="text-gray-600">{day.distance_km} км</div>
                      </div>
                    </div>
                  )}
                </div>

                {/* Активности дня */}
                {day.activities && day.activities.length > 0 && (
                  <div className="mt-4">
                    <h5 className="font-medium text-gray-900 mb-3 font-helvetica">
                      📋 Программа дня:
                    </h5>
                    <div className="space-y-2">
                      {day.activities.map((activity) => (
                        <div
                          key={activity.id}
                          className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg"
                        >
                          <span className="text-lg">
                            {getActivityIcon(activity.activity_type)}
                          </span>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center space-x-2 mb-1">
                              {activity.time && (
                                <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                                  {activity.time}
                                </span>
                              )}
                              {activity.duration_display && (
                                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
                                  {activity.duration_display}
                                </span>
                              )}
                            </div>
                            <div className="font-medium text-sm text-gray-900 font-helvetica">
                              {activity.title}
                            </div>
                            {activity.description && (
                              <div className="text-xs text-gray-600 mt-1 font-helvetica">
                                {activity.description}
                              </div>
                            )}
                            <div className="flex items-center space-x-4 mt-2 text-xs text-gray-500">
                              {activity.location && (
                                <span>📍 {activity.location}</span>
                              )}
                              {activity.cost_info && (
                                <span>💰 {activity.cost_info}</span>
                              )}
                              {activity.booking_required && (
                                <span className="text-orange-600">⚠️ Требуется запись</span>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Изображение дня */}
                {day.main_image && (
                  <div className="mt-4">
                    <img
                      src={day.main_image.url}
                      alt={day.main_image.title || day.title}
                      className="w-full h-48 object-cover rounded-lg"
                    />
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Статистика программы */}
      <div className="mt-6 bg-gray-50 rounded-lg p-4">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center text-sm">
          <div>
            <div className="font-bold text-lg text-red-600">{program.total_days}</div>
            <div className="text-gray-600 font-helvetica">Дней</div>
          </div>
          <div>
            <div className="font-bold text-lg text-blue-600">
              {program.days.reduce((sum, day) => sum + day.activities.length, 0)}
            </div>
            <div className="text-gray-600 font-helvetica">Активностей</div>
          </div>
          <div>
            <div className="font-bold text-lg text-green-600">
              {program.days.filter(day => day.meals_included !== 'none').length}
            </div>
            <div className="text-gray-600 font-helvetica">Дней с питанием</div>
          </div>
          <div>
            <div className="font-bold text-lg text-purple-600">
              {program.days.filter(day => day.accommodation_info).length}
            </div>
            <div className="text-gray-600 font-helvetica">Ночевок</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TourProgram;
