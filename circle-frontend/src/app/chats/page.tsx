'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { 
  UsersIcon, 
  ChatBubbleLeftRightIcon,
  MagnifyingGlassIcon,
  BellIcon,
  EllipsisVerticalIcon
} from '@heroicons/react/24/outline';
import { 
  UsersIcon as UsersSolidIcon,
  ChatBubbleLeftRightIcon as ChatSolidIcon
} from '@heroicons/react/24/solid';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';
import { apiClient, communitiesApi } from '@/lib/api';

// Интерфейсы для сфер из API
interface Sphere {
  id: number;
  name: string;
  description: string;
}

// Интерфейсы для сообществ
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
  is_active: boolean;
  created_at: string;
  updated_at: string;
  isUserCommunity?: boolean; // Флаг "Ваше сообщество"
}

// Моковые данные личных чатов (пока оставляем как есть)
const mockPersonalChats = [
  {
    id: 1,
    name: 'Анна Кузнецова',
    avatar: 'АК',
    lastMessage: 'Привет! Как дела с поездкой в Самарканд?',
    lastMessageTime: '14:32',
    unreadCount: 2,
    isOnline: true,
    color: 'from-pink-500 to-rose-500',
    lastSeen: 'онлайн'
  },
  {
    id: 2,
    name: 'Максим Петров',
    avatar: 'МП',
    lastMessage: 'Отлично! Жду встречи в аэропорту',
    lastMessageTime: '12:15',
    unreadCount: 0,
    isOnline: false,
    color: 'from-blue-500 to-cyan-500',
    lastSeen: '2 ч назад'
  },
  {
    id: 3,
    name: 'София Новикова',
    avatar: 'СН',
    lastMessage: 'Фотки с Бухары потрясающие! 📸',
    lastMessageTime: 'вчера',
    unreadCount: 0,
    isOnline: false,
    color: 'from-purple-500 to-violet-500',
    lastSeen: 'вчера'
  },
  {
    id: 4,
    name: 'Группа "IT-кемп"',
    avatar: '💻',
    lastMessage: 'Даниил: Не забудьте про встречу завтра!',
    lastMessageTime: '11:45',
    unreadCount: 5,
    isOnline: true,
    color: 'from-indigo-500 to-blue-600',
    lastSeen: 'группа',
    isGroup: true,
    membersCount: 12
  },
  {
    id: 5,
    name: 'Елена Волкова',
    avatar: 'ЕВ',
    lastMessage: 'Спасибо за прекрасную компанию! 🙏',
    lastMessageTime: '2 дня назад',
    unreadCount: 0,
    isOnline: false,
    color: 'from-green-500 to-emerald-500',
    lastSeen: '2 дня назад'
  }
];

// Функция для получения эмодзи сообществ (синхронизировано с регистрацией)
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

// Функция для получения цветовой схемы сообществ (синхронизировано с регистрацией)
const getCommunityColor = (communityName: string): string => {
  const colorMap: { [key: string]: string } = {
    'Информационные технологии': 'from-blue-500 to-indigo-600',
    'Медицина и здравоохранение': 'from-red-500 to-pink-600',
    'Образование': 'from-indigo-500 to-purple-600',
    'Финансы и банковское дело': 'from-green-500 to-emerald-600',
    'Маркетинг и реклама': 'from-orange-500 to-red-600',
    'Юриспруденция': 'from-gray-600 to-slate-700',
    'Искусство и Творчество': 'from-purple-500 to-pink-600',
    'Туризм и Гостеприимство': 'from-cyan-500 to-blue-600'
  };
  return colorMap[communityName] || 'from-gray-500 to-gray-600';
};

export default function ChatsPage() {
  const router = useRouter();
  const { isLoading: authLoading, isAuthenticated, user } = useTelegramAuth();
  const [activeTab, setActiveTab] = useState<'communities' | 'personal'>('communities');
  const [searchQuery, setSearchQuery] = useState('');
  const [communities, setCommunities] = useState<Community[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Больше не требуем авторизацию для просмотра чатов

  // Загрузка сообществ из API с выделением сообщества пользователя
  useEffect(() => {
    const loadCommunities = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Получаем сообщества и информацию о пользователе
        const [communitiesResponse, userProfile] = await Promise.all([
          communitiesApi.getCommunities(),
          isAuthenticated ? apiClient.getMe().catch(() => null) : Promise.resolve(null)
        ]);
        
        const apiCommunities = communitiesResponse.results;
        const userSphereName = userProfile?.sphere?.name;
        
        // Преобразуем API данные в формат для UI
        const communitiesData: Community[] = apiCommunities.map((community) => ({
          id: community.id,
          name: community.name,
          description: community.description,
          avatar: getCommunityEmoji(community.name),
          members: Math.floor(Math.random() * 1000) + 100,
          activeChats: Math.floor(Math.random() * 10) + 3,
          unreadCount: Math.floor(Math.random() * 15),
          lastActivity: ['2 мин назад', '5 мин назад', '10 мин назад', '30 мин назад', '1 час назад'][Math.floor(Math.random() * 5)],
          color: getCommunityColor(community.name),
          is_active: community.is_active,
          created_at: community.created_at,
          updated_at: community.updated_at,
          isUserCommunity: userSphereName === community.name // Флаг "Ваше сообщество"
        }));
        
        // Сортируем: сообщество пользователя первым
        const sortedCommunities = communitiesData.sort((a, b) => {
          if (a.isUserCommunity && !b.isUserCommunity) return -1;
          if (!a.isUserCommunity && b.isUserCommunity) return 1;
          return 0;
        });
        
        setCommunities(sortedCommunities);
      } catch (err: any) {
        console.error('Error loading communities:', err);
        setError('Не удалось загрузить сообщества');
      } finally {
        setLoading(false);
      }
    };

    // Загружаем сообщества независимо от авторизации
    loadCommunities();
  }, [isAuthenticated]); // Перезагружаем при изменении авторизации

  // Показываем загрузку только если данные еще загружаются
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center font-helvetica">
        <div className="text-center">
          <div className="w-16 h-16 bg-gradient-to-r from-red-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4 animate-pulse">
            <ChatBubbleLeftRightIcon className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-lg font-bold text-gray-900 mb-2">Чаты</h1>
          <p className="text-gray-600 text-xs">Загружаем сообщества...</p>
        </div>
      </div>
    );
  }

  const filteredCommunities = communities.filter(community =>
    community.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    community.description.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const filteredPersonalChats = mockPersonalChats.filter(chat =>
    chat.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    chat.lastMessage.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const totalUnreadCommunities = communities.reduce((sum, community) => sum + community.unreadCount, 0);
  const totalUnreadPersonal = mockPersonalChats.reduce((sum, chat) => sum + chat.unreadCount, 0);

  return (
    <div className="min-h-screen bg-gray-50 pb-20">
      {/* Header */}
      <div className="bg-white/90 backdrop-blur-sm border-b border-gray-200/50 sticky top-0 z-40">
        <div className="px-4 py-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-red-500 to-orange-500 rounded-full flex items-center justify-center shadow-lg">
                <ChatBubbleLeftRightIcon className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-lg font-bold text-gray-900 font-helvetica">Чаты</h1>
                <p className="text-xs text-gray-600 font-helvetica">Общайтесь с попутчиками</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <button className="w-8 h-8 bg-gray-100 rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors">
                <MagnifyingGlassIcon className="w-4 h-4 text-gray-600" />
              </button>
              <button className="w-8 h-8 bg-gray-100 rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors">
                <EllipsisVerticalIcon className="w-4 h-4 text-gray-600" />
              </button>
            </div>
          </div>

          {/* Переключатель табов */}
          <div className="bg-gray-100/60 backdrop-blur-sm rounded-xl p-1">
            <div className="grid grid-cols-2 gap-1">
              <button
                onClick={() => setActiveTab('communities')}
                className={`flex items-center justify-center space-x-2 py-2.5 px-4 rounded-lg text-sm font-semibold transition-all duration-200 ${
                  activeTab === 'communities'
                    ? 'bg-white text-gray-900 shadow-lg shadow-red-500/10'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-white/50'
                }`}
              >
                {activeTab === 'communities' ? (
                  <UsersSolidIcon className="w-4 h-4" />
                ) : (
                  <UsersIcon className="w-4 h-4" />
                )}
                <span>Сообщества</span>
                {totalUnreadCommunities > 0 && (
                  <span className="bg-red-500 text-white px-1.5 py-0.5 rounded-full text-xs font-bold min-w-[18px] h-[18px] flex items-center justify-center">
                    {totalUnreadCommunities}
                  </span>
                )}
              </button>
              <button
                onClick={() => setActiveTab('personal')}
                className={`flex items-center justify-center space-x-2 py-2.5 px-4 rounded-lg text-sm font-semibold transition-all duration-200 ${
                  activeTab === 'personal'
                    ? 'bg-white text-gray-900 shadow-lg shadow-red-500/10'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-white/50'
                }`}
              >
                {activeTab === 'personal' ? (
                  <ChatSolidIcon className="w-4 h-4" />
                ) : (
                  <ChatBubbleLeftRightIcon className="w-4 h-4" />
                )}
                <span>Личные</span>
                {totalUnreadPersonal > 0 && (
                  <span className="bg-red-500 text-white px-1.5 py-0.5 rounded-full text-xs font-bold min-w-[18px] h-[18px] flex items-center justify-center">
                    {totalUnreadPersonal}
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Поиск */}
      <div className="px-4 py-3">
        <div className="relative">
          <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder={activeTab === 'communities' ? 'Поиск сообществ...' : 'Поиск чатов...'}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-3 bg-white rounded-xl border border-gray-200 focus:ring-2 focus:ring-red-500/20 focus:border-red-500 transition-all text-sm font-helvetica"
          />
        </div>
      </div>

      {/* Контент */}
      <div className="px-4 pb-6">
        {activeTab === 'communities' ? (
          /* Сообщества */
          <div className="space-y-3">
            {loading ? (
              // Загрузка
              <div className="space-y-3">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 animate-pulse">
                    <div className="flex items-center space-x-4">
                      <div className="w-12 h-12 bg-gray-200 rounded-xl"></div>
                      <div className="flex-1 space-y-2">
                        <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                        <div className="h-3 bg-gray-200 rounded w-full"></div>
                        <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : error ? (
              // Ошибка
              <div className="text-center py-12">
                <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <UsersIcon className="w-8 h-8 text-red-500" />
                </div>
                <h3 className="text-gray-900 font-semibold mb-2 font-helvetica">Ошибка загрузки</h3>
                <p className="text-red-600 text-sm mb-4 font-helvetica">{error}</p>
                <button
                  onClick={() => window.location.reload()}
                  className="bg-gradient-to-r from-red-500 to-orange-500 text-white px-6 py-2 rounded-xl font-semibold text-sm hover:from-red-600 hover:to-orange-600 transition-all duration-200 font-helvetica"
                >
                  Попробовать снова
                </button>
              </div>
            ) : filteredCommunities.length === 0 ? (
              <div className="text-center py-12">
                <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <UsersIcon className="w-8 h-8 text-gray-400" />
                </div>
                <h3 className="text-gray-900 font-semibold mb-2 font-helvetica">Сообщества не найдены</h3>
                <p className="text-gray-500 text-sm font-helvetica">Попробуйте изменить запрос поиска</p>
              </div>
            ) : (
              filteredCommunities.map((community) => (
                <button
                  key={community.id}
                  onClick={() => router.push(`/chats/community/${community.id}`)}
                  className="w-full bg-white rounded-xl shadow-sm border border-gray-100 p-4 hover:shadow-md transition-all duration-200 hover:scale-[1.02]"
                >
                  <div className="flex items-center space-x-4">
                    {/* Аватар сообщества */}
                    <div className={`w-12 h-12 bg-gradient-to-br ${community.color} rounded-xl flex items-center justify-center shadow-lg text-xl`}>
                      {community.avatar}
                    </div>
                    
                    {/* Информация */}
                    <div className="flex-1 text-left">
                      <div className="flex items-center justify-between mb-1">
                        <div className="flex items-center space-x-2">
                          <h3 className="font-semibold text-gray-900 text-sm font-helvetica">{community.name}</h3>
                          {community.isUserCommunity && (
                            <span className="text-yellow-500 text-sm">⭐</span>
                          )}
                        </div>
                        <div className="flex items-center space-x-2">
                          {community.unreadCount > 0 && (
                            <span className="bg-red-500 text-white px-2 py-0.5 rounded-full text-xs font-bold">
                              {community.unreadCount}
                            </span>
                          )}
                          <span className="text-xs text-gray-500 font-helvetica">{community.lastActivity}</span>
                        </div>
                      </div>
                      <p className="text-xs text-gray-600 mb-2 font-helvetica">{community.description}</p>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-4 text-xs text-gray-500 font-helvetica">
                          <span>👥 {community.members.toLocaleString()} участников</span>
                          <span>💬 {community.activeChats} чатов</span>
                        </div>
                        <div className="flex items-center text-xs text-red-600 font-helvetica">
                          <span>Открыть →</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </button>
              ))
            )}
          </div>
        ) : (
          /* Личные чаты */
          <div className="space-y-1">
            {filteredPersonalChats.length === 0 ? (
              <div className="text-center py-12">
                <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <ChatBubbleLeftRightIcon className="w-8 h-8 text-gray-400" />
                </div>
                <h3 className="text-gray-900 font-semibold mb-2 font-helvetica">Чаты не найдены</h3>
                <p className="text-gray-500 text-sm font-helvetica">Попробуйте изменить запрос поиска</p>
              </div>
            ) : (
              filteredPersonalChats.map((chat) => (
                <button
                  key={chat.id}
                  onClick={() => router.push(`/chats/personal/${chat.id}`)}
                  className="w-full bg-white rounded-xl p-3 hover:bg-gray-50 transition-all duration-200 border border-gray-100/50"
                >
                  <div className="flex items-center space-x-3">
                    {/* Аватар */}
                    <div className="relative">
                      <div className={`w-12 h-12 bg-gradient-to-br ${chat.color} rounded-full flex items-center justify-center shadow-lg text-white text-sm font-medium`}>
                        {chat.avatar}
                      </div>
                      {chat.isOnline && !chat.isGroup && (
                        <div className="absolute -bottom-0.5 -right-0.5 w-3.5 h-3.5 bg-green-500 rounded-full border-2 border-white"></div>
                      )}
                    </div>

                    {/* Информация о чате */}
                    <div className="flex-1 text-left min-w-0">
                      <div className="flex items-center justify-between mb-1">
                        <div className="flex items-center space-x-2 min-w-0">
                          <h3 className="font-semibold text-gray-900 text-sm font-helvetica truncate">
                            {chat.name}
                          </h3>
                          {chat.isGroup && (
                            <span className="text-xs text-gray-500 font-helvetica">
                              ({chat.membersCount})
                            </span>
                          )}
                        </div>
                        <div className="flex items-center space-x-2 flex-shrink-0">
                          {chat.unreadCount > 0 && (
                            <span className="bg-red-500 text-white px-2 py-0.5 rounded-full text-xs font-bold min-w-[20px] h-5 flex items-center justify-center">
                              {chat.unreadCount}
                            </span>
                          )}
                          <span className="text-xs text-gray-500 font-helvetica">{chat.lastMessageTime}</span>
                        </div>
                      </div>
                      <p className="text-xs text-gray-600 truncate font-helvetica">{chat.lastMessage}</p>
                      <p className="text-xs text-gray-400 mt-0.5 font-helvetica">{chat.lastSeen}</p>
                    </div>
                  </div>
                </button>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
} 