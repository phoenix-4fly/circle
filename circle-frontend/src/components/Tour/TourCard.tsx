'use client';

import { Tour } from '@/lib/api';
import Link from 'next/link';
import { MapPinIcon, CalendarIcon, UsersIcon } from '@heroicons/react/24/outline';
import WishlistButton from './WishlistButton';

interface TourCardProps {
  tour: Tour;
}

const TourCard = ({ tour }: TourCardProps) => {
  return (
    <Link href={`/tours/${tour.id}`} className="block group">
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-shadow">
        {/* Изображение */}
        <div className="h-40 bg-gradient-to-r from-orange-400 to-orange-600 relative">
          {tour.main_image?.url ? (
            <img 
              src={tour.main_image.url} 
              alt={tour.title}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="text-white text-xs font-medium text-center px-2">📸 {tour.title.substring(0, 20)}</span>
            </div>
          )}
          
          {/* Wishlist Button */}
          <div 
            className="absolute top-2 left-2 z-10"
            onClick={(e) => e.preventDefault()} // Предотвращаем переход по ссылке при клике на кнопку
          >
            <WishlistButton 
              tourId={tour.id}
              isWishlisted={tour.is_wishlisted || false}
              size="small"
            />
          </div>
          
          {/* Цена */}
          <div className="absolute top-2 right-2 bg-white px-2 py-1 rounded-full text-xs font-semibold text-orange-600">
            {(Number(tour.price_from) / 1000).toFixed(0)}к
          </div>
        </div>

        {/* Контент */}
        <div className="p-3">
          <h3 className="font-semibold text-gray-900 mb-2 text-xs leading-tight font-helvetica line-clamp-2">{tour.title}</h3>
          
          {/* Туристическое агентство */}
          {tour.agency && (
            <div className="flex items-center mb-2 pb-2 border-b border-gray-100">
              <div className="w-5 h-5 bg-gray-100 rounded-full flex items-center justify-center mr-2 flex-shrink-0">
                {tour.agency.logo ? (
                  <img 
                    src={tour.agency.logo} 
                    alt={tour.agency.name}
                    className="w-full h-full object-cover rounded-full"
                  />
                ) : (
                  <span className="text-xs text-gray-600">🏢</span>
                )}
              </div>
              <span className="text-xs text-gray-600 font-helvetica truncate">{tour.agency.name}</span>
            </div>
          )}
          
          <div className="space-y-1 mb-3">
            <div className="flex items-center text-xs text-gray-500 font-helvetica">
              <MapPinIcon className="w-3 h-3 mr-1 text-gray-400" />
              {tour.category?.name || 'Тур'}
            </div>
            <div className="flex items-center text-xs text-gray-500 font-helvetica">
              <CalendarIcon className="w-3 h-3 mr-1 text-gray-400" />
              {tour.duration_days} дн.
            </div>
            <div className="flex items-center text-xs text-gray-500 font-helvetica">
              <UsersIcon className="w-3 h-3 mr-1 text-gray-400" />
              {tour.participants?.length || 0} участн.
            </div>
          </div>

          {/* Аватарки участников - упрощенная версия */}
          {tour.participants && tour.participants.length > 0 && (
            <div className="mb-3">
              <div 
                className="flex items-center space-x-1 cursor-pointer group/participants"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  console.log('Показать участников:', tour.participants);
                }}
              >
                {/* Показываем первые 3 аватарки для компактности */}
                {tour.participants.slice(0, 3).map((participant, index) => (
                  <div 
                    key={participant.id} 
                    className={`w-5 h-5 bg-${['blue', 'green', 'purple', 'red', 'yellow', 'indigo', 'pink', 'teal'][index % 8]}-500 rounded-full flex items-center justify-center text-white text-xs font-medium border border-white group-hover/participants:scale-110 transition-transform`}
                    style={{ marginLeft: index > 0 ? '-4px' : '0' }}
                  >
                    {participant.first_name?.[0]}{participant.last_name?.[0]}
                  </div>
                ))}
                
                {/* Показываем "+X" если участников больше 3 */}
                {tour.participants.length > 3 && (
                  <div className="w-5 h-5 bg-gray-300 rounded-full flex items-center justify-center text-gray-600 text-xs font-medium border border-white group-hover/participants:scale-110 transition-transform" style={{ marginLeft: '-4px' }}>
                    +{tour.participants.length - 3}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Простая ссылка "Подробнее" вместо кнопки */}
          <div className="text-center pt-2 border-t border-gray-100">
            <span className="text-xs text-red-600 hover:text-red-700 font-medium font-helvetica transition-colors">
              Подробнее →
            </span>
          </div>

          {/* Сессии - упрощенные */}
          {tour.sessions && tour.sessions.length > 0 && (
            <div className="pt-2 mt-2 border-t border-gray-50">
              <div className="flex items-center justify-between text-xs text-gray-400">
                <span className="font-helvetica">
                  {new Date(tour.sessions[0].start_date).toLocaleDateString('ru-RU', { 
                    day: 'numeric', 
                    month: 'short' 
                  })}
                </span>
                <span className="font-helvetica">
                  {tour.sessions[0].available_seats} мест
                </span>
              </div>
            </div>
          )}
        </div>
      </div>
    </Link>
  );
};

export default TourCard;
