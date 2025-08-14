'use client';

import React, { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { 
  ArrowLeftIcon,
  UsersIcon,
  ChatBubbleLeftRightIcon,
  BellIcon,
  EllipsisVerticalIcon,
  PlusIcon,
  ChevronLeftIcon,
  ChevronRightIcon,
  MapPinIcon,
  CalendarIcon,
  PaperAirplaneIcon,
  FaceSmileIcon,
  XMarkIcon
} from '@heroicons/react/24/outline';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';
import { apiClient, communitiesApi, toursApi, Tour } from '@/lib/api';

// Интерфейсы для сфер и сообществ
interface Sphere {
  id: number;
  name: string;
  description: string;
}

interface Community {
  id: number;
  name: string;
  description: string;
  avatar: string;
  members: number;
  activeChats: number;
  unreadCount: number;
  lastActivity: string;
  color: string;
  coverGradient: string;
  sphere: Sphere;
  tours: Tour[];
  participants: Participant[];
}

interface Participant {
  id: number;
  name: string;
  avatar: string;
  sphere: string;
  online: boolean;
  lastSeen: string;
  color: string;
}

interface Message {
  id: number;
  user: string;
  avatar: string;
  message: string;
  time: string;
  color: string;
}

// Функции для получения эмодзи и цветов (синхронизированы)
const getCommunityEmoji = (communityName: string): string => {
  const emojiMap: { [key: string]: string } = {
    'Информационные технологии': '💻',
    'Медицина и здравоохранение': '🏥',
    'Образование': '📚',
    'Финансы и банковское дело': '💰',
    'Маркетинг и реклама': '📢',
    'Юриспруденция': '⚖️',
    'Искусство и Творчество': '🎨',
    'Туризм и Гостеприимство': '✈️'
  };
  return emojiMap[communityName] || '🌐';
};

const getCommunityColor = (communityName: string): string => {
  const colorMap: { [key: string]: string } = {
    'Информационные технологии': 'from-blue-500 to-indigo-600',
    'Маркетинг и реклама': 'from-orange-500 to-red-600',
    'Финансы и банковское дело': 'from-green-500 to-emerald-600',
    'Медицина и здравоохранение': 'from-red-500 to-pink-600',
    'Образование': 'from-indigo-500 to-purple-600',
    'Юриспруденция': 'from-gray-600 to-slate-700',
    'Искусство и Творчество': 'from-purple-500 to-pink-600',
    'Туризм и Гостеприимство': 'from-cyan-500 to-blue-600'
  };
  return colorMap[communityName] || 'from-gray-500 to-gray-600';
};

const getCommunityCoverGradient = (communityName: string): string => {
  const gradientMap: { [key: string]: string } = {
    'Информационные технологии': 'from-blue-600 via-indigo-600 to-purple-700',
    'Маркетинг и реклама': 'from-orange-600 via-red-600 to-pink-700',
    'Финансы и банковское дело': 'from-green-600 via-emerald-600 to-teal-700',
    'Медицина и здравоохранение': 'from-red-600 via-pink-600 to-rose-700',
    'Образование': 'from-indigo-600 via-purple-600 to-violet-700',
    'Юриспруденция': 'from-gray-700 via-slate-700 to-zinc-800',
    'Искусство и Творчество': 'from-purple-600 via-pink-600 to-rose-700',
    'Туризм и Гостеприимство': 'from-cyan-600 via-blue-600 to-indigo-700'
  };
  return gradientMap[communityName] || 'from-gray-600 via-slate-600 to-zinc-700';
};

// Моковые участники для демонстрации
const getMockParticipants = (sphereName: string): Participant[] => {
  const baseParticipants = [
    { id: 1, name: 'Анна Кузнецова', avatar: 'АК', sphere: 'Frontend', online: true, lastSeen: 'онлайн', color: 'from-pink-500 to-rose-500' },
    { id: 2, name: 'Максим Петров', avatar: 'МП', sphere: 'Backend', online: false, lastSeen: '2 ч назад', color: 'from-blue-500 to-cyan-500' },
    { id: 3, name: 'София Новикова', avatar: 'СН', sphere: 'Design', online: true, lastSeen: 'онлайн', color: 'from-purple-500 to-violet-500' },
    { id: 4, name: 'Алексей Морозов', avatar: 'АМ', sphere: 'DevOps', online: false, lastSeen: '1 день назад', color: 'from-green-500 to-emerald-500' },
    { id: 5, name: 'Елена Волкова', avatar: 'ЕВ', sphere: 'Mobile', online: true, lastSeen: 'онлайн', color: 'from-orange-500 to-red-500' },
  ];
  
  return baseParticipants.map(p => ({
    ...p,
    sphere: sphereName === 'IT / Digital' ? p.sphere : sphereName
  }));
};

// Моковые сообщения для демонстрации
const getMockMessages = (): Message[] => [
  { id: 1, user: 'Анна Кузнецова', avatar: 'АК', message: 'Привет всем! Кто планирует поездку в Самарканд на следующих выходных?', time: '14:32', color: 'from-pink-500 to-rose-500' },
  { id: 2, user: 'Максим Петров', avatar: 'МП', message: 'Я хочу! Уже смотрел туры, цены вполне приемлемые', time: '14:35', color: 'from-blue-500 to-cyan-500' },
  { id: 3, user: 'София Новикова', avatar: 'СН', message: 'А я была там месяц назад, могу поделиться фотками и советами 📸', time: '14:37', color: 'from-purple-500 to-violet-500' },
  { id: 4, user: 'Алексей Морозов', avatar: 'АМ', message: 'Отличная идея! Давайте создадим группу и организуем совместную поездку', time: '14:40', color: 'from-green-500 to-emerald-500' },
  { id: 5, user: 'Елена Волкова', avatar: 'ЕВ', message: 'Поддерживаю! Вместе будет веселее и дешевле 🎉', time: '14:42', color: 'from-orange-500 to-red-500' },
];

export default function CommunityPage() {
  const { id } = useParams();
  const router = useRouter();
  const { isLoading: authLoading, isAuthenticated } = useTelegramAuth();
  const [currentSlide, setCurrentSlide] = useState(0);
  const [community, setCommunity] = useState<Community | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showParticipants, setShowParticipants] = useState(false);
  const [newMessage, setNewMessage] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);

  // Проверка авторизации
  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push('/auth');
    }
  }, [authLoading, isAuthenticated, router]);

  // Загрузка данных сообщества
  useEffect(() => {
    const loadCommunity = async () => {
      try {
        setLoading(true);
        setError(null);

        // Получаем сообщества из нового API
        const communitiesResponse = await communitiesApi.getCommunities();
        const community = communitiesResponse.results.find(c => c.id === parseInt(id as string));

        if (!community) {
          setError('Сообщество не найдено');
          return;
        }

        // Получаем популярные туры
        try {
          const toursResponse = await toursApi.getTours({}, 1);
          const tours = toursResponse.results.slice(0, 5); // Берем топ-5

          // Создаем расширенные данные сообщества
          const communityData: Community = {
            id: community.id,
            name: community.name,
            description: community.description,
            avatar: getCommunityEmoji(community.name),
            members: Math.floor(Math.random() * 1000) + 500, // Моковые данные
            activeChats: 1, // Только один чат
            unreadCount: Math.floor(Math.random() * 15),
            lastActivity: '2 мин назад',
            color: getCommunityColor(community.name),
            coverGradient: getCommunityCoverGradient(community.name),
            sphere: {
              id: community.id,
              name: community.name,
              description: community.description
            },
            tours: tours,
            participants: getMockParticipants(community.name)
          };

          setCommunity(communityData);
          setMessages(getMockMessages());
        } catch (toursError) {
          console.error('Error loading tours:', toursError);
          // Создаем сообщество без туров
          const communityData: Community = {
            id: community.id,
            name: community.name,
            description: community.description,
            avatar: getCommunityEmoji(community.name),
            members: Math.floor(Math.random() * 1000) + 500,
            activeChats: 1,
            unreadCount: Math.floor(Math.random() * 15),
            lastActivity: '2 мин назад',
            color: getCommunityColor(community.name),
            coverGradient: getCommunityCoverGradient(community.name),
            sphere: {
              id: community.id,
              name: community.name,
              description: community.description
            },
            tours: [],
            participants: getMockParticipants(community.name)
          };

          setCommunity(communityData);
          setMessages(getMockMessages());
        }
      } catch (err: any) {
        console.error('Error loading community:', err);
        setError('Не удалось загрузить сообщество');
      } finally {
        setLoading(false);
      }
    };

    if (isAuthenticated && id) {
      loadCommunity();
    }
  }, [isAuthenticated, id]);

  if (authLoading || loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center font-helvetica">
        <div className="text-center">
          <div className="w-16 h-16 bg-gradient-to-r from-red-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4 animate-pulse">
            <UsersIcon className="w-8 h-8 text-white" />
          </div>
          <p className="text-gray-600 text-xs">Загружаем сообщество...</p>
        </div>
      </div>
    );
  }

  if (error || !community) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center font-helvetica">
        <div className="text-center">
          <h1 className="text-lg font-bold text-gray-900 mb-2">{error || 'Сообщество не найдено'}</h1>
          <button 
            onClick={() => router.back()}
            className="text-red-500 hover:text-red-600 text-sm font-medium"
          >
            ← Вернуться назад
          </button>
        </div>
      </div>
    );
  }

  const nextSlide = () => {
    if (community.tours.length > 0) {
      setCurrentSlide((prev) => (prev + 1) % community.tours.length);
    }
  };

  const prevSlide = () => {
    if (community.tours.length > 0) {
      setCurrentSlide((prev) => (prev - 1 + community.tours.length) % community.tours.length);
    }
  };

  const handleSendMessage = () => {
    if (newMessage.trim()) {
      const message: Message = {
        id: messages.length + 1,
        user: 'Вы',
        avatar: 'В',
        message: newMessage.trim(),
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        color: 'from-red-500 to-orange-500'
      };
      setMessages([...messages, message]);
      setNewMessage('');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header с обложкой сообщества */}
      <div className={`bg-gradient-to-br ${community.coverGradient} relative overflow-hidden flex-shrink-0`}>
        <div className="absolute inset-0 bg-black/20"></div>
        <div className="relative z-10 px-4 py-6">
          <div className="flex items-center justify-between mb-6">
            <button 
              onClick={() => router.back()}
              className="w-8 h-8 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center hover:bg-white/30 transition-colors"
            >
              <ArrowLeftIcon className="w-4 h-4 text-white" />
            </button>
            
            <div className="flex items-center space-x-2">
              <button className="w-8 h-8 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center hover:bg-white/30 transition-colors">
                <BellIcon className="w-4 h-4 text-white" />
              </button>
              <button className="w-8 h-8 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center hover:bg-white/30 transition-colors">
                <EllipsisVerticalIcon className="w-4 h-4 text-white" />
              </button>
            </div>
          </div>

          <div className="text-center text-white">
            <div className={`w-16 h-16 bg-gradient-to-br ${community.color} rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-xl text-2xl`}>
              {community.avatar}
            </div>
            <h1 className="text-xl font-bold mb-2 font-helvetica">{community.name}</h1>
            <p className="text-white/90 text-sm mb-4 font-helvetica">{community.description}</p>
            <div className="flex items-center justify-center space-x-6 text-sm">
              <div className="text-center">
                <div className="font-bold font-helvetica">{community.members.toLocaleString()}</div>
                <div className="text-white/80 text-xs font-helvetica">участников</div>
              </div>
              <div className="text-center">
                <div className="font-bold font-helvetica">{community.tours.length || 0}</div>
                <div className="text-white/80 text-xs font-helvetica">популярных туров</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Топ туров в слайдере */}
      {community.tours.length > 0 && (
        <div className="px-4 py-6 bg-white border-b border-gray-100 flex-shrink-0">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-gray-900 font-helvetica">🔥 Популярные туры</h2>
            <div className="flex items-center space-x-2">
              <button 
                onClick={prevSlide}
                className="w-8 h-8 bg-gray-100 rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors"
              >
                <ChevronLeftIcon className="w-4 h-4 text-gray-600" />
              </button>
              <button 
                onClick={nextSlide}
                className="w-8 h-8 bg-gray-100 rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors"
              >
                <ChevronRightIcon className="w-4 h-4 text-gray-600" />
              </button>
            </div>
          </div>

          {/* Слайдер */}
          <div className="relative overflow-hidden rounded-2xl">
            <div 
              className="flex transition-transform duration-300 ease-in-out"
              style={{ transform: `translateX(-${currentSlide * 100}%)` }}
            >
              {community.tours.map((tour) => (
                <div key={tour.id} className="w-full flex-shrink-0">
                  <div 
                    onClick={() => router.push(`/tours/${tour.id}`)}
                    className="bg-gradient-to-br from-gray-100 to-gray-200 rounded-2xl p-6 cursor-pointer hover:shadow-lg transition-all duration-200 hover:scale-[1.02]"
                  >
                    <div className="flex items-center space-x-4">
                      <div className="w-16 h-16 bg-gradient-to-br from-orange-400 to-red-500 rounded-xl flex items-center justify-center text-3xl shadow-lg">
                        {tour.main_image?.url ? (
                          <img 
                            src={tour.main_image.url} 
                            alt={tour.title}
                            className="w-full h-full object-cover rounded-xl"
                          />
                        ) : (
                          '🏔️'
                        )}
                      </div>
                      <div className="flex-1">
                        <h3 className="font-bold text-gray-900 mb-1 font-helvetica">{tour.title}</h3>
                        <div className="flex items-center space-x-4 text-sm text-gray-600 mb-2">
                          <div className="flex items-center space-x-1">
                            <MapPinIcon className="w-4 h-4 text-orange-500" />
                            <span className="font-helvetica">{tour.category?.name || 'Тур'}</span>
                          </div>
                          <div className="flex items-center space-x-1">
                            <CalendarIcon className="w-4 h-4 text-orange-500" />
                            <span className="font-helvetica">{tour.duration_days} дн.</span>
                          </div>
                        </div>
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <span className="text-lg font-bold text-orange-600 font-helvetica">
                              {(Number(tour.price_from) / 1000).toFixed(0)}К
                            </span>
                            <span className="text-sm text-gray-500 font-helvetica">сум</span>
                          </div>
                          <div className="flex items-center space-x-1 text-sm text-gray-600">
                            <UsersIcon className="w-4 h-4 text-green-500" />
                            <span className="font-helvetica">{tour.participants?.length || 0} участн.</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Индикаторы слайдера */}
          {community.tours.length > 1 && (
            <div className="flex justify-center space-x-2 mt-4">
              {community.tours.map((_, index) => (
                <button
                  key={index}
                  onClick={() => setCurrentSlide(index)}
                  className={`w-2 h-2 rounded-full transition-all duration-200 ${
                    index === currentSlide ? 'bg-orange-500 w-6' : 'bg-gray-300'
                  }`}
                />
              ))}
            </div>
          )}
        </div>
      )}

      {/* Кнопка участников */}
      <div className="px-4 py-3 bg-white border-b border-gray-100 flex-shrink-0">
        <button
          onClick={() => setShowParticipants(true)}
          className="w-full bg-gradient-to-r from-gray-100 to-gray-200 rounded-xl p-3 hover:from-gray-200 hover:to-gray-300 transition-all duration-200"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className={`w-10 h-10 bg-gradient-to-br ${community.color} rounded-full flex items-center justify-center shadow-lg`}>
                <UsersIcon className="w-5 h-5 text-white" />
              </div>
              <div className="text-left">
                <h3 className="font-semibold text-gray-900 text-sm font-helvetica">Участники сообщества</h3>
                <p className="text-xs text-gray-600 font-helvetica">{community.members.toLocaleString()} участников</p>
              </div>
            </div>
            <div className="text-red-600 text-sm font-medium font-helvetica">
              Открыть →
            </div>
          </div>
        </button>
      </div>

      {/* Область чата */}
      <div className="flex-1 flex flex-col bg-white">
        {/* Заголовок чата */}
        <div className="px-4 py-3 border-b border-gray-100 bg-gray-50">
          <div className="flex items-center space-x-3">
            <div className={`w-8 h-8 bg-gradient-to-br ${community.color} rounded-full flex items-center justify-center shadow-lg`}>
              <ChatBubbleLeftRightIcon className="w-4 h-4 text-white" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900 text-sm font-helvetica">Общий чат</h3>
              <p className="text-xs text-gray-500 font-helvetica">{community.members.toLocaleString()} участников</p>
            </div>
          </div>
        </div>

        {/* Сообщения */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map((message) => (
            <div key={message.id} className="flex items-start space-x-3">
              <div className={`w-8 h-8 bg-gradient-to-br ${message.color} rounded-full flex items-center justify-center shadow-lg text-white text-xs font-bold flex-shrink-0`}>
                {message.avatar}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center space-x-2 mb-1">
                  <span className="font-semibold text-gray-900 text-sm font-helvetica">{message.user}</span>
                  <span className="text-xs text-gray-500 font-helvetica">{message.time}</span>
                </div>
                <p className="text-sm text-gray-700 font-helvetica">{message.message}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Поле ввода сообщения */}
        <div className="p-4 border-t border-gray-100 bg-white">
          <div className="flex items-center space-x-3">
            <button className="w-8 h-8 bg-gray-100 rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors">
              <FaceSmileIcon className="w-4 h-4 text-gray-600" />
            </button>
            <div className="flex-1 relative">
              <input
                type="text"
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                placeholder="Написать сообщение..."
                className="w-full px-4 py-2 bg-gray-100 rounded-full border-none focus:ring-2 focus:ring-red-500/20 focus:bg-white transition-all text-sm font-helvetica"
              />
            </div>
            <button 
              onClick={handleSendMessage}
              className="w-8 h-8 bg-gradient-to-r from-red-500 to-orange-500 rounded-full flex items-center justify-center hover:from-red-600 hover:to-orange-600 transition-colors shadow-lg"
            >
              <PaperAirplaneIcon className="w-4 h-4 text-white" />
            </button>
          </div>
        </div>
      </div>

      {/* Модальное окно участников */}
      {showParticipants && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full max-h-[80vh] overflow-hidden">
            <div className="p-4 border-b border-gray-100">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-bold text-gray-900 font-helvetica">Участники</h2>
                <button 
                  onClick={() => setShowParticipants(false)}
                  className="w-8 h-8 bg-gray-100 rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors"
                >
                  <XMarkIcon className="w-4 h-4 text-gray-600" />
                </button>
              </div>
              <p className="text-sm text-gray-600 mt-1 font-helvetica">{community.participants.length} из {community.members.toLocaleString()}</p>
            </div>
            <div className="overflow-y-auto max-h-96">
              {community.participants.map((participant) => (
                <div key={participant.id} className="p-3 hover:bg-gray-50 transition-colors">
                  <div className="flex items-center space-x-3">
                    <div className="relative">
                      <div className={`w-10 h-10 bg-gradient-to-br ${participant.color} rounded-full flex items-center justify-center shadow-lg text-white text-sm font-bold`}>
                        {participant.avatar}
                      </div>
                      {participant.online && (
                        <div className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-green-500 rounded-full border-2 border-white"></div>
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-gray-900 text-sm font-helvetica">{participant.name}</h3>
                      <p className="text-xs text-gray-600 font-helvetica">{participant.sphere}</p>
                      <p className="text-xs text-gray-400 font-helvetica">{participant.lastSeen}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
} 