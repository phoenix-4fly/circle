'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { Tour, toursApi, apiClient } from '@/lib/api';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';
import WishlistButton from '@/components/Tour/WishlistButton';
import TourProgram from '@/components/Tour/TourProgram';
import TourSessionSelector from '@/components/Tour/TourSessionSelector';
import BookingForm from '@/components/Booking/BookingForm';

const TourDetailPage = () => {
  const { id } = useParams();
  const router = useRouter();
  const { isLoading: authLoading } = useTelegramAuth();
  const [tour, setTour] = useState<Tour | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [user, setUser] = useState<any>(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [activeTab, setActiveTab] = useState<'description' | 'schedule' | 'sessions'>('description');
  const [selectedSession, setSelectedSession] = useState<any>(null);
  const [isBookingFormOpen, setIsBookingFormOpen] = useState(false);

  // Загрузка тура
  useEffect(() => {
    const loadTour = async () => {
      if (!id) return;

      try {
        setIsLoading(true);
        setError(null);
        const tourData = await toursApi.getTourById(Number(id));
        setTour(tourData);
        if (tourData.main_image) {
          setSelectedImage(tourData.main_image.url);
        }
      } catch (error) {
        console.error('Error loading tour:', error);
        setError('Тур не найден или произошла ошибка загрузки');
      } finally {
        setIsLoading(false);
      }
    };

    loadTour();
  }, [id]);

  // Проверка авторизации
  useEffect(() => {
    const checkAuth = async () => {
      console.log('🔍 Проверка авторизации...');
      try {
        const token = localStorage.getItem('access_token');
        console.log('🔑 Токен из localStorage:', token ? 'Есть' : 'Нет');
        
        if (token) {
          console.log('📡 Вызов apiClient.getMe()...');
          const userData = await apiClient.getMe();
          console.log('✅ Данные пользователя получены:', userData);
          setUser(userData);
          setIsAuthenticated(true);
          console.log('✅ Состояние авторизации установлено: true');
        } else {
          setIsAuthenticated(false);
          setUser(null);
          console.log('❌ Токен отсутствует, пользователь не авторизован');
        }
      } catch (error) {
        console.error('❌ Ошибка при проверке авторизации:', error);
        setIsAuthenticated(false);
        setUser(null);
        // Если токен недействителен, удаляем его
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        console.log('🗑️ Недействительные токены удалены');
      }
    };

    if (!authLoading) {
      console.log('🚀 authLoading завершен, начинаем проверку авторизации');
      checkAuth();
    } else {
      console.log('⏳ authLoading еще в процессе...');
    }
  }, [authLoading]);

  // Дополнительная проверка при изменении localStorage
  useEffect(() => {
    const handleStorageChange = () => {
      const token = localStorage.getItem('access_token');
      if (token && !isAuthenticated) {
        // Если токен появился, перепроверяем авторизацию
        const checkAuth = async () => {
          try {
            const userData = await apiClient.getMe();
            setUser(userData);
            setIsAuthenticated(true);
          } catch (error) {
            setIsAuthenticated(false);
            setUser(null);
          }
        };
        checkAuth();
      } else if (!token && isAuthenticated) {
        // Если токен исчез, сбрасываем состояние
        setIsAuthenticated(false);
        setUser(null);
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [isAuthenticated]);

  // Перепроверка авторизации при фокусе на странице и кастомных событиях
  useEffect(() => {
    const handleFocus = () => {
      if (!authLoading) {
        const token = localStorage.getItem('access_token');
        if (token && !isAuthenticated) {
          const recheckAuth = async () => {
            try {
              const userData = await apiClient.getMe();
              setUser(userData);
              setIsAuthenticated(true);
            } catch (error) {
              setIsAuthenticated(false);
              setUser(null);
            }
          };
          recheckAuth();
        }
      }
    };

    const handleAuthChange = () => {
      console.log('🔄 Получено событие auth-changed, перепроверяем авторизацию');
      // Принудительная перепроверка при изменении авторизации
      handleFocus();
    };

    window.addEventListener('focus', handleFocus);
    window.addEventListener('auth-changed', handleAuthChange);
    
    return () => {
      window.removeEventListener('focus', handleFocus);
      window.removeEventListener('auth-changed', handleAuthChange);
    };
  }, [authLoading, isAuthenticated]);

  // Автоматический выбор ближайшей сессии
  useEffect(() => {
    if (tour) {
      if (tour.upcoming_sessions && tour.upcoming_sessions.length > 0) {
        const nearestSession = tour.upcoming_sessions[0]; // Они уже отсортированы по дате
        setSelectedSession(nearestSession);
      } else if (tour.sessions && tour.sessions.length > 0) {
        const nearestSession = tour.sessions[0];
        setSelectedSession(nearestSession);
      }
    }
  }, [tour]);

  const formatPrice = (price: number) => {
    const thousands = Math.round(price / 1000);
    return `${thousands}к сум`;
  };

  const formatDuration = (days: number, nights?: number) => {
    if (nights) {
      return `${days} дн. / ${nights} ноч.`;
    }
    return `${days} ${days === 1 ? 'день' : days < 5 ? 'дня' : 'дней'}`;
  };

  if (authLoading || isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 bg-gradient-to-r from-red-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4 animate-pulse">
            <span className="text-2xl">🏔️</span>
          </div>
          <p className="text-gray-600 font-helvetica">Загрузка тура...</p>
        </div>
      </div>
    );
  }

  if (error || !tour) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center">
        <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-8 text-center shadow-lg max-w-md mx-4">
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-2xl">⚠️</span>
          </div>
          <h2 className="text-xl font-bold text-gray-900 mb-3 font-helvetica">Тур не найден</h2>
          <p className="text-gray-600 mb-6 font-helvetica">{error}</p>
          <div className="flex space-x-3 justify-center">
            <button
              onClick={() => router.back()}
              className="px-4 py-2 bg-gray-200 hover:bg-gray-300 text-gray-700 rounded-xl font-semibold transition-colors font-helvetica"
            >
              Назад
            </button>
            <Link 
              href="/tours"
              className="px-4 py-2 bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white rounded-xl font-semibold transition-all duration-200 shadow-lg font-helvetica"
            >
              Все туры
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 font-helvetica pb-20">
      {/* Заголовок с навигацией */}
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
            <div className="flex-1">
              <div className="flex items-center space-x-2 text-xs text-gray-500 mb-1 font-helvetica">
                <Link href="/tours" className="hover:text-red-500 transition-colors">Туры</Link>
                <span>•</span>
                <span className="text-gray-900 truncate">{tour.title}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Основной контент */}
      <div className="max-w-6xl mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Левая колонка - изображения и основная информация */}
          <div className="lg:col-span-2 space-y-6">
            {/* Галерея */}
            <div className="bg-white/90 backdrop-blur-sm rounded-2xl overflow-hidden shadow-lg">
              {/* Основное изображение */}
              <div className="relative h-96 bg-gradient-to-br from-gray-100 to-gray-200">
                {selectedImage ? (
                  <img
                    src={selectedImage}
                    alt={tour.title}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <div className="text-center">
                      <div className="w-20 h-20 bg-gradient-to-r from-red-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-3">
                        <span className="text-3xl">🏔️</span>
                      </div>
                      <p className="text-gray-500 font-helvetica">Изображение недоступно</p>
                    </div>
                  </div>
                )}

                {/* Категория */}
                {tour.category && (
                  <div className="absolute top-4 left-4">
                    <span className="px-3 py-1 bg-white/90 backdrop-blur-sm text-gray-800 rounded-full text-sm font-semibold">
                      {tour.category.name}
                    </span>
                  </div>
                )}

                {/* Цена */}
                <div className="absolute top-4 right-4">
                  <div className="bg-gradient-to-r from-red-500 to-orange-500 text-white px-4 py-2 rounded-full font-bold shadow-lg">
                    от {formatPrice(tour.price_from)}
                  </div>
                </div>
              </div>

              {/* Миниатюры галереи */}
              {tour.gallery && tour.gallery.length > 0 && (
                <div className="p-4 border-t border-gray-100">
                  <div className="flex space-x-3 overflow-x-auto">
                    {tour.main_image && (
                      <button
                        onClick={() => setSelectedImage(tour.main_image!.url)}
                        className={`flex-shrink-0 w-20 h-20 rounded-lg overflow-hidden border-2 transition-all ${
                          selectedImage === tour.main_image.url
                            ? 'border-red-500 shadow-lg'
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                      >
                        <img
                          src={tour.main_image.url}
                          alt={tour.main_image.title || 'Основное фото'}
                          className="w-full h-full object-cover"
                        />
                      </button>
                    )}
                    {tour.gallery.map((image, index) => (
                      <button
                        key={image.id}
                        onClick={() => setSelectedImage(image.url)}
                        className={`flex-shrink-0 w-20 h-20 rounded-lg overflow-hidden border-2 transition-all ${
                          selectedImage === image.url
                            ? 'border-red-500 shadow-lg'
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                      >
                        <img
                          src={image.url}
                          alt={image.title || `Фото ${index + 1}`}
                          className="w-full h-full object-cover"
                        />
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Заголовок и базовая информация */}
            <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-5 shadow-lg">
              <h1 className="text-xl font-bold text-gray-900 mb-4 font-helvetica">{tour.title}</h1>
              
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
                <div className="text-center p-3 bg-gray-50 rounded-xl">
                  <div className="text-xl mb-1">⏱️</div>
                  <div className="text-xs text-gray-600 font-helvetica">Длительность</div>
                  <div className="font-semibold text-sm font-helvetica">{formatDuration(tour.duration_days, tour.duration_nights)}</div>
                </div>
                
                {tour.distance_from_tashkent_km && (
                  <div className="text-center p-3 bg-gray-50 rounded-xl">
                    <div className="text-xl mb-1">📍</div>
                    <div className="text-xs text-gray-600 font-helvetica">Расстояние</div>
                    <div className="font-semibold text-sm font-helvetica">{tour.distance_from_tashkent_km} км</div>
                  </div>
                )}
                
                {tour.transport_options && (
                  <div className="text-center p-3 bg-gray-50 rounded-xl">
                    <div className="text-xl mb-1">🚗</div>
                    <div className="text-xs text-gray-600 font-helvetica">Транспорт</div>
                    <div className="font-semibold text-xs font-helvetica">{JSON.stringify(tour.transport_options).replace(/[{}:"]/g, '').replace(/,/g, ', ')}</div>
                  </div>
                )}
                
                {tour.sessions && tour.sessions.length > 0 && (
                  <div className="text-center p-3 bg-gray-50 rounded-xl">
                    <div className="text-xl mb-1">👥</div>
                    <div className="text-xs text-gray-600 font-helvetica">Группа</div>
                    <div className="font-semibold text-sm font-helvetica">{tour.sessions[0].current_participants}/{tour.sessions[0].max_participants}</div>
                  </div>
                )}
              </div>

              {/* Табы */}
              <div className="border-b border-gray-200 mb-6">
                <nav className="flex space-x-8">
                  {[
                    { id: 'description', label: 'Описание', icon: '📄' },
                    { id: 'schedule', label: 'Программа', icon: '📅' },
                    { id: 'sessions', label: 'Даты', icon: '🗓️' }
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id as any)}
                      className={`py-2 px-1 border-b-2 font-medium text-sm font-helvetica transition-colors ${
                        activeTab === tab.id
                          ? 'border-red-500 text-red-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      }`}
                    >
                      <span className="mr-2">{tab.icon}</span>
                      {tab.label}
                    </button>
                  ))}
                </nav>
              </div>

              {/* Контент табов с увеличенным размером текста */}
              <div className="min-h-48">
                {activeTab === 'description' && (
                  <div className="prose prose-gray max-w-none">
                    {tour.description ? (
                      <p className="text-sm text-gray-700 leading-relaxed font-helvetica">{tour.description}</p>
                    ) : (
                      <div className="text-center py-6 text-gray-500">
                        <span className="text-3xl block mb-2">📄</span>
                        <p className="text-sm font-helvetica">Описание тура пока недоступно</p>
                      </div>
                    )}
                  </div>
                )}

                {activeTab === 'schedule' && (
                  <TourProgram tour={tour} />
                )}

                {activeTab === 'sessions' && (
                  <div>
                    {(tour.upcoming_sessions && tour.upcoming_sessions.length > 0) || (tour.sessions && tour.sessions.length > 0) ? (
                      <div className="space-y-4">
                        <div className="text-sm text-gray-600 font-helvetica mb-4">
                          💡 Выберите подходящую дату для поездки. Цены могут отличаться в зависимости от сезона и акций.
                        </div>
                        
                        <TourSessionSelector
                          sessions={tour.sessions}
                          upcoming_sessions={tour.upcoming_sessions}
                          basePrice={tour.base_price || tour.price_from}
                          onSessionSelect={(session) => {
                            setSelectedSession(session);
                            // Автоматически прокручиваем к блоку бронирования
                            const bookingBlock = document.querySelector('.sticky.top-32');
                            if (bookingBlock) {
                              bookingBlock.scrollIntoView({ behavior: 'smooth', block: 'center' });
                            }
                          }}
                          selectedSessionId={selectedSession?.id}
                        />
                        
                        {selectedSession && (
                          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                            <div className="flex items-center space-x-2 mb-2">
                              <div className="w-5 h-5 bg-green-500 rounded-full flex items-center justify-center">
                                <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 20 20">
                                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                                </svg>
                              </div>
                              <span className="font-semibold text-green-800 font-helvetica">Дата выбрана!</span>
                            </div>
                            <p className="text-sm text-green-700 font-helvetica">
                              Теперь вы можете забронировать тур на {new Date(selectedSession.date_start).toLocaleDateString('ru-RU')} за {formatPrice(selectedSession.final_price)}.
                            </p>
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="text-center py-6 text-gray-500">
                        <span className="text-3xl block mb-2">🗓️</span>
                        <p className="text-sm font-helvetica">Даты проведения уточняются</p>
                      </div>
                    )}
                  </div>
                )}
              </div>
              </div>

            {/* Участники тура - улучшенная версия */}
            <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg">
              <h3 className="text-lg font-bold text-gray-900 mb-4 font-helvetica flex items-center">
                <span className="mr-2">👥</span>
                Кто едет с нами 
                <span className="ml-2 bg-red-100 text-red-600 px-2 py-1 rounded-full text-sm">
                  {tour.participants ? tour.participants.length : 0}
                </span>
                  </h3>
              
              {tour.participants && tour.participants.length > 0 ? (
                  <div className="grid grid-cols-1 gap-3">
                    {tour.participants.map((participant, index) => (
                    <div key={participant.id} className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                      <div className={`w-10 h-10 bg-gradient-to-br from-red-400 to-orange-500 rounded-full flex items-center justify-center text-white text-sm font-bold shadow-lg`}>
                        {participant.first_name?.[0] || 'У'}{participant.last_name?.[0] || ''}
                        </div>
                      <div className="flex-1">
                          <p className="font-medium text-sm text-gray-900 font-helvetica">
                          {participant.first_name || 'Участник'} {participant.last_name || 'Circle'}
                          </p>
                          <p className="text-xs text-gray-600 font-helvetica">
                            {participant.specialization_name && participant.sphere_name 
                             ? `${participant.specialization_name} • ${participant.sphere_name}` 
                             : participant.sphere_name || 'Участник Circle'
                            }
                          </p>
                        </div>
                      <div className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        <span className="text-xs text-gray-500 font-helvetica">Записан</span>
                      </div>
                      </div>
                    ))}
                  </div>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <span className="text-4xl block mb-3">🎯</span>
                  <h4 className="font-semibold text-gray-700 mb-2 font-helvetica">Будьте первым!</h4>
                  <p className="text-sm font-helvetica mb-4">
                    Пока никто не записался на этот тур.<br/>
                    Станьте первым участником!
                  </p>
                  <button className="bg-gradient-to-r from-red-500 to-orange-500 text-white px-6 py-2 rounded-xl font-semibold text-sm hover:from-red-600 hover:to-orange-600 transition-all duration-200 shadow-lg font-helvetica">
                    Записаться первым
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Правая колонка - бронирование с выбором сессии */}
          <div className="lg:col-span-1">
            <div className="sticky top-32 space-y-4">
              {/* Основной блок бронирования */}
              <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-lg">
                <div className="text-center mb-6">
                  <div className="text-xl font-bold text-gray-900 mb-2 font-helvetica">
                    {selectedSession ? formatPrice(selectedSession.final_price) : `от ${formatPrice(tour.price_from)}`}
                  </div>
                  <div className="text-xs text-gray-600 font-helvetica">за человека</div>
                  {selectedSession && selectedSession.price_override && selectedSession.final_price !== tour.base_price && (
                    <div className="text-xs text-gray-500 line-through mt-1">
                      было {formatPrice(tour.base_price || tour.price_from)}
                    </div>
                  )}
                </div>

                {/* Селектор сессий */}
                <div className="mb-6">
                  <TourSessionSelector
                    sessions={tour.sessions}
                    upcoming_sessions={tour.upcoming_sessions}
                    basePrice={tour.base_price || tour.price_from}
                    onSessionSelect={setSelectedSession}
                    selectedSessionId={selectedSession?.id}
                  />
                </div>

                {/* Кнопки действий */}
                <div className="space-y-3">
                  <button 
                    onClick={() => {
                      if (!isAuthenticated) {
                        router.push('/auth');
                        return;
                      }
                      if (selectedSession && selectedSession.available_seats > 0) {
                        setIsBookingFormOpen(true);
                      }
                    }}
                    disabled={!selectedSession || selectedSession?.available_seats === 0}
                    className={`w-full py-3 px-5 rounded-xl font-semibold text-sm font-helvetica transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 ${
                      selectedSession && selectedSession.available_seats > 0
                        ? 'bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white'
                        : 'bg-gray-200 text-gray-500 cursor-not-allowed'
                    }`}
                  >
                    {!selectedSession 
                      ? '📅 Выберите дату' 
                      : selectedSession.available_seats === 0
                        ? '😔 Мест нет'
                        : !isAuthenticated
                          ? '🔑 Войти и забронировать'
                          : '🎯 Забронировать тур'
                    }
                  </button>
                  
                  <div className="grid grid-cols-2 gap-2">
                    <button className="flex items-center justify-center space-x-1 py-2 px-3 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-xs font-helvetica transition-colors">
                      <span>💬</span>
                      <span>Вопросы</span>
                    </button>
                    <button className="flex items-center justify-center space-x-1 py-2 px-3 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-xs font-helvetica transition-colors">
                      <span>📤</span>
                      <span>Поделиться</span>
                    </button>
                  </div>
                </div>

                {/* Информация о безопасности */}
                <div className="mt-6 pt-6 border-t border-gray-200">
                  <div className="flex items-center space-x-2 text-xs text-gray-600 mb-2 font-helvetica">
                    <span>🔒</span>
                    <span>Безопасная оплата</span>
                  </div>
                  <div className="flex items-center space-x-2 text-xs text-gray-600 mb-2 font-helvetica">
                    <span>↩️</span>
                    <span>Бесплатная отмена за 24 часа</span>
                  </div>
                  <div className="flex items-center space-x-2 text-xs text-gray-600 font-helvetica">
                    <span>📞</span>
                    <span>Поддержка 24/7</span>
                  </div>
                </div>
              </div>

              {/* Дополнительная информация о выбранной сессии */}
              {selectedSession && (
                <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-2xl p-4 shadow-lg border border-blue-100">
                  <h4 className="font-semibold text-gray-900 mb-3 font-helvetica flex items-center">
                    <span className="mr-2">ℹ️</span>
                    Детали поездки
                  </h4>
                  <div className="space-y-2 text-sm font-helvetica">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Дата начала:</span>
                      <span className="font-medium">{new Date(selectedSession.date_start).toLocaleDateString('ru-RU')}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Дата окончания:</span>
                      <span className="font-medium">{new Date(selectedSession.date_end).toLocaleDateString('ru-RU')}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Участников:</span>
                      <span className="font-medium">{selectedSession.current_participants} из {selectedSession.max_participants}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Свободных мест:</span>
                      <span className={`font-medium ${selectedSession.available_seats <= 3 ? 'text-orange-600' : 'text-green-600'}`}>
                        {selectedSession.available_seats}
                      </span>
                    </div>
                    {selectedSession.promotions && selectedSession.promotions.length > 0 && (
                      <div className="pt-2 border-t border-blue-200">
                        <div className="text-blue-700 font-medium">
                          🎉 {selectedSession.promotions[0].name}
                        </div>
                        {selectedSession.promotions[0].description && (
                          <div className="text-blue-600 text-xs mt-1">
                            {selectedSession.promotions[0].description}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Фиксированная нижняя панель - разделена на 2 части */}
      <div className="fixed bottom-0 left-0 right-0 bg-white/95 backdrop-blur-sm border-t border-gray-200 p-3 z-50">
        <div className="max-w-6xl mx-auto">
          <div className="flex items-center space-x-3">
            
            {/* Левая часть - "Хочу поехать" */}
            <div className="flex-1">
              <div className="bg-gradient-to-r from-pink-50 to-red-50 rounded-lg p-3 border border-pink-100">
                <div className="flex items-center space-x-3">
                  <div className="flex-shrink-0">
                    <WishlistButton
                      tourId={tour.id}
                      isWishlisted={tour.is_wishlisted || false}
                      size="small"
                      showText={false}
                      className="shadow-md hover:shadow-lg"
                    />
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-semibold text-gray-900 font-helvetica">Хочу поехать</h3>
                    <p className="text-xs text-gray-600 font-helvetica truncate">Добавить в планы</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Правая часть - "Записаться" */}
            <div className="flex-1">
              <button
                onClick={() => {
                  if (!isAuthenticated) {
                    router.push('/auth');
                    return;
                  }
                  if (selectedSession && selectedSession.available_seats > 0) {
                    setIsBookingFormOpen(true);
                  }
                }}
                disabled={!selectedSession || selectedSession?.available_seats === 0}
                className={`w-full py-2.5 px-3 rounded-lg font-semibold text-sm font-helvetica transition-all duration-200 shadow-md hover:shadow-lg transform hover:-translate-y-0.5 ${
                  selectedSession && selectedSession.available_seats > 0
                    ? 'bg-gradient-to-r from-red-500 to-orange-500 hover:from-red-600 hover:to-orange-600 text-white'
                    : 'bg-gray-200 text-gray-500 cursor-not-allowed'
                }`}
              >
                <div className="flex items-center justify-center space-x-2">
                  <span className="text-sm">✈️</span>
                  <div className="text-center">
                    <div className="font-semibold text-sm">
                      {!selectedSession
                        ? 'Выберите дату'
                        : selectedSession.available_seats === 0
                          ? 'Мест нет'
                          : !isAuthenticated
                            ? 'Войти и записаться'
                            : 'Записаться'
                      }
                    </div>
                    {selectedSession && selectedSession.available_seats > 0 && (
                      <div className="text-xs opacity-90">
                        {formatPrice(selectedSession.final_price)}
                      </div>
                    )}
                  </div>
                </div>
              </button>
            </div>

          </div>
        </div>
      </div>

      {/* Дебаг информация - временно */}
      {process.env.NODE_ENV === 'development' && (
        <div className="fixed top-4 right-4 bg-black text-white p-2 rounded text-xs z-50">
          Auth: {isAuthenticated ? '✅ Да' : '❌ Нет'} | 
          User: {user?.first_name || 'Нет'} | 
          Loading: {authLoading ? '⏳' : '✅'}
        </div>
      )}

      {/* Модальное окно бронирования */}
      {selectedSession && isAuthenticated && (
        <BookingForm
          session={selectedSession}
          tourTitle={tour.title}
          isOpen={isBookingFormOpen}
          onClose={() => setIsBookingFormOpen(false)}
          currentUser={user}
        />
      )}
    </div>
  );
};

export default TourDetailPage; 