'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { EyeIcon, EyeSlashIcon, PhoneIcon, EnvelopeIcon, UserIcon, LockClosedIcon } from '@heroicons/react/24/outline';
import { apiClient, tokenUtils, type RegisterData, type LoginData } from '@/lib/api';
import { useTelegramAuth } from '@/hooks/useTelegramAuth';
import { TelegramUtils } from '@/lib/telegram';

export default function AuthPage() {
  const router = useRouter();
  const { isLoading: telegramLoading, isAuthenticated, isInTelegram, login: telegramLogin, error: telegramError } = useTelegramAuth();
  const [activeTab, setActiveTab] = useState<'login' | 'register'>('login');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Состояние для форм
  const [loginForm, setLoginForm] = useState({
    phoneOrEmail: '',
    password: ''
  });
  
  const [registerForm, setRegisterForm] = useState({
    firstName: '',
    lastName: '',
    phone: '',
    email: '',
    password: '',
    confirmPassword: '',
    agreedToTerms: false
  });

  // Telegram WebApp авторизация
  useEffect(() => {
    // Если уже авторизован, ничего не делаем (хук сам перенаправит)
    if (isAuthenticated) return;

    // Автоматическая авторизация только если есть ВАЛИДНЫЕ initData и мы в Telegram
    if (isInTelegram && !telegramLoading) {
      const initData = TelegramUtils.getInitData();
      console.log('🔍 Auto-auth check:', {
        isInTelegram,
        telegramLoading,
        initDataLength: initData?.length || 0,
        hasHash: initData?.includes('hash=') || false
      });
      
      // Только если initData содержат hash (признак валидности)
      if (initData && initData.length > 50 && initData.includes('hash=')) {
        console.log('✅ Автоматическая Telegram авторизация...');
        telegramLogin();
      } else {
        console.log('ℹ️ Пропускаем автоматическую авторизацию - initData неполные');
      }
    }
  }, [isInTelegram, isAuthenticated, telegramLoading, telegramLogin]);

  // Показываем загрузку Telegram авторизации
  if (telegramLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex flex-col items-center justify-center font-helvetica">
        <div className="text-center">
          <div className="w-20 h-20 bg-gradient-to-r from-primary-500 to-accent-500 rounded-full flex items-center justify-center mb-4 mx-auto shadow-lg animate-pulse">
            <div className="w-10 h-10 border-4 border-white border-t-transparent rounded-full animate-spin"></div>
          </div>
          <h1 className="text-xl font-bold text-gray-900 mb-2">Circle</h1>
          <p className="text-gray-600 text-sm">Выполняем вход через Telegram...</p>
        </div>
      </div>
    );
  }

  // Если уже авторизован, ничего не показываем
  if (isAuthenticated) {
    return null;
  }

  // Функции для обработки форм (только для браузера)
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      console.log('🔧 DEV Login Form State:', {
        phoneOrEmail: loginForm.phoneOrEmail,
        passwordLength: loginForm.password?.length || 0,
        passwordEmpty: !loginForm.password || loginForm.password.trim() === ''
      });

      // Проверяем что пароль не пустой
      if (!loginForm.password || loginForm.password.trim() === '') {
        throw new Error('Пароль обязателен для DEV авторизации!');
      }
      
      // Очищаем логин от пробелов и лишних символов
      let cleanLogin = loginForm.phoneOrEmail.trim();
      
      // Если телефон, убираем все кроме + и цифр
      if (cleanLogin.startsWith('+')) {
        cleanLogin = cleanLogin.replace(/[^\+\d]/g, '');
      }
      
      const loginData: LoginData = {
        login: cleanLogin, // <- БЕЗ ПРОБЕЛОВ!
        password: loginForm.password
      };

      console.log('📤 Отправляемые данные:', {
        original: loginForm.phoneOrEmail,
        cleaned: cleanLogin,
        passwordLength: loginData.password.length,
        hasPassword: !!loginData.password
      });

      const response = await apiClient.login(loginData);
      
      console.log('Успешный вход:', response);
      
      // Сохраняем токены и пользователя
      tokenUtils.setTokens(response.tokens);
      tokenUtils.setUser(response.user);
      
      // Уведомляем другие компоненты об изменении авторизации
      window.dispatchEvent(new CustomEvent('auth-changed'));
      
      // Проверяем статус onboarding и перенаправляем соответственно
      if (!response.user.onboarding_completed) {
        if (!response.user.sphere_selected) {
          router.push('/onboarding/sphere');
        } else if (!response.user.preferences_selected) {
          router.push('/onboarding/preferences');
        } else {
          router.push('/');
        }
      } else {
        router.push('/');
      }
    } catch (err: any) {
      console.error('Ошибка входа:', err);
      if (err.message.includes('Network Error') || err.message.includes('fetch')) {
        setError('Ошибка подключения к серверу. Проверьте интернет соединение.');
      } else {
        setError(err.message || 'Неправильные данные входа. Проверьте логин и пароль.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      console.log('Попытка регистрации:', registerForm);
      
      // Валидация
      if (registerForm.password !== registerForm.confirmPassword) {
        throw new Error('Пароли не совпадают');
      }

      if (!registerForm.agreedToTerms) {
        throw new Error('Необходимо согласиться с условиями');
      }

      if (registerForm.password.length < 8) {
        throw new Error('Пароль должен содержать минимум 8 символов');
      }

      const registerData: RegisterData = {
        username: registerForm.phone.replace(/\s+/g, ''), // Используем номер телефона как username (он уникальный)
        first_name: registerForm.firstName,
        last_name: registerForm.lastName,
        phone_number: registerForm.phone.replace(/\s+/g, ''),
        email: registerForm.email || undefined,
        password: registerForm.password,
        password_confirm: registerForm.confirmPassword
      };

      console.log('Данные для регистрации:', registerData);

      const response = await apiClient.register(registerData);
      
      console.log('Успешная регистрация:', response);
      
      // Сохраняем токены и пользователя
      tokenUtils.setTokens(response.tokens);
      tokenUtils.setUser(response.user);
      
      // Уведомляем другие компоненты об изменении авторизации
      window.dispatchEvent(new CustomEvent('auth-changed'));
      
      // Для новых пользователей всегда идем на onboarding
      router.push('/onboarding/sphere');
    } catch (err: any) {
      console.error('Ошибка регистрации:', err);
      if (err.message.includes('Network Error') || err.message.includes('fetch')) {
        setError('Ошибка подключения к серверу. Проверьте интернет соединение.');
      } else {
        setError(err.message || 'Ошибка регистрации. Проверьте введенные данные.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  // Форматирование номера телефона для Узбекистана
  const formatPhoneNumber = (value: string) => {
    const numbers = value.replace(/\D/g, '');
    if (numbers.startsWith('998')) {
      const match = numbers.match(/^998(\d{0,2})(\d{0,3})(\d{0,2})(\d{0,2})$/);
      if (match) {
        return `+998 ${match[1]}${match[2] ? ` ${match[2]}` : ''}${match[3] ? ` ${match[3]}` : ''}${match[4] ? ` ${match[4]}` : ''}`.trim();
      }
    }
    return `+998 ${numbers.slice(3, 5)} ${numbers.slice(5, 8)} ${numbers.slice(8, 10)} ${numbers.slice(10, 12)}`.trim();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex flex-col font-helvetica">
      {/* Заголовок */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200 px-4 py-5">
        <div className="flex items-center justify-center">
          <div className="text-center">
            <h1 className="text-xl font-bold bg-gradient-to-r from-primary-500 to-accent-500 bg-clip-text text-transparent">Circle</h1>
            <p className="text-xs text-gray-600 font-medium mt-1">Найди свою компанию для путешествий</p>
          </div>
        </div>
      </header>

      {/* Основной контент */}
      <main className="flex-1 px-4 py-6">
        {isInTelegram ? (
          /* Telegram авторизация (только в Telegram) */
          <div className="max-w-md mx-auto flex items-center justify-center min-h-[60vh]">
            <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-8 shadow-xl shadow-gray-900/5 border border-gray-200/50">
              <div className="text-center mb-6">
                <div className="w-20 h-20 bg-gradient-to-r from-blue-500 to-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-3xl">🚀</span>
                </div>
                <h2 className="text-xl font-bold text-gray-900 mb-2">Добро пожаловать в Circle!</h2>
                <p className="text-gray-600 text-sm">Войдите через Telegram одним нажатием</p>
              </div>
              
              {/* Дебаг информация в dev режиме */}
              {process.env.NODE_ENV === 'development' && (
                <div className="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <p className="text-xs text-yellow-700">
                    <strong>Debug:</strong> initData length: {TelegramUtils.getInitData()?.length || 0}
                    {TelegramUtils.getInitData()?.includes('hash=') ? ' ✅ hash found' : ' ❌ no hash'}
                  </p>
                </div>
              )}
              
              {/* Ошибки Telegram авторизации */}
              {telegramError && (
                <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                  <p className="text-sm text-red-700 font-medium">{telegramError}</p>
                  <p className="text-xs text-red-600 mt-1">
                    <a href="/debug" className="text-red-800 underline hover:text-red-900">
                      Проверить статус сервера
                    </a>
                  </p>
                  <details className="mt-2">
                    <summary className="text-xs cursor-pointer text-red-600 hover:text-red-800">Техническая информация</summary>
                    <p className="text-xs text-red-600 mt-1 font-mono">
                      initData: {TelegramUtils.getInitData()?.substring(0, 50) || 'empty'}...
                    </p>
                  </details>
                </div>
              )}
              
              <button
                onClick={telegramLogin}
                disabled={telegramLoading}
                className="w-full bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 disabled:from-gray-300 disabled:to-gray-300 text-white py-4 px-6 rounded-xl font-semibold text-base shadow-lg shadow-blue-500/25 transition-all duration-200 hover:shadow-xl hover:shadow-blue-500/30 transform hover:-translate-y-0.5 disabled:transform-none disabled:shadow-none mb-4"
              >
                {telegramLoading ? 'Входим...' : '🚀 Войти через Telegram'}
              </button>

              <div className="text-center">
                <button
                  onClick={() => setActiveTab('login')}
                  className="text-xs text-gray-500 hover:text-gray-700 underline"
                >
                  Или войти через браузер
                </button>
              </div>
            </div>
          </div>
        ) : (
          /* Браузерная авторизация */
          <div className="max-w-md mx-auto">
            {/* Информационный блок сверху */}
            <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-xl shadow-gray-900/5 border border-gray-200/50 mb-6">
              <div className="text-center">
                <h2 className="text-lg font-bold text-gray-900 mb-3">Circle - Путешествия с единомышленниками</h2>
                <div className="space-y-2 text-sm text-gray-600">
                  <p>🌐 Сейчас платформа работает в браузере</p>
                  <p className="text-blue-600">📱 Скоро в Telegram через бот <strong>@circle_travels_bot</strong></p>
                </div>
              </div>
            </div>

            {/* Табы для входа/регистрации */}
            <div className="bg-gray-200/60 backdrop-blur-sm rounded-xl p-1 mb-6">
              <div className="grid grid-cols-2 gap-1">
                <button
                  onClick={() => {
                    setActiveTab('login');
                    setError(null);
                  }}
                  className={`py-2.5 px-4 rounded-lg text-sm font-semibold transition-all duration-200 ${
                    activeTab === 'login'
                      ? 'bg-white text-gray-900 shadow-lg shadow-primary-500/10'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-white/50'
                  }`}
                >
                  Вход
                </button>
                <button
                  onClick={() => {
                    setActiveTab('register');
                    setError(null);
                  }}
                  className={`py-2.5 px-4 rounded-lg text-sm font-semibold transition-all duration-200 ${
                    activeTab === 'register'
                      ? 'bg-white text-gray-900 shadow-lg shadow-primary-500/10'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-white/50'
                  }`}
                >
                  Регистрация
                </button>
              </div>
            </div>
          </div>
        )}
        
        {/* Формы входа и регистрации - показываем всегда для браузера */}
        {!isInTelegram && (
          <>
            {/* Форма входа */}
            {activeTab === 'login' && (
              <div className="max-w-md mx-auto space-y-4">
                <form onSubmit={handleLogin}>
                  <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-xl shadow-gray-900/5 border border-gray-200/50">
                    <h2 className="text-lg font-bold text-gray-900 mb-4">Вход в аккаунт</h2>
                    
                    {/* Ошибки */}
                    {error && (
                      <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                        <p className="text-sm text-red-700 font-medium">{error}</p>
                      </div>
                    )}
                    
                    {/* Поле логина */}
                    <div className="mb-4">
                      <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                        Логин
                      </label>
                      <div className="relative">
                        <UserIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                        <input
                          type="text"
                          value={loginForm.phoneOrEmail}
                          onChange={(e) => setLoginForm({ ...loginForm, phoneOrEmail: e.target.value })}
                          placeholder="Введите username или телефон"
                          className="w-full pl-9 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                          required
                        />
                      </div>
                    </div>

                    {/* Поле пароля */}
                    <div className="mb-6">
                      <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                        Пароль
                      </label>
                      <div className="relative">
                        <LockClosedIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                        <input
                          type={showPassword ? 'text' : 'password'}
                          value={loginForm.password}
                          onChange={(e) => setLoginForm({ ...loginForm, password: e.target.value })}
                          placeholder="Введите пароль"
                          className="w-full pl-9 pr-12 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                          required
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-gray-700 transition-colors"
                        >
                          {showPassword ? (
                            <EyeSlashIcon className="w-4 h-4" />
                          ) : (
                            <EyeIcon className="w-4 h-4" />
                          )}
                        </button>
                      </div>
                    </div>

                    {/* Кнопка входа */}
                    <button
                      type="submit"
                      disabled={isLoading}
                      className="w-full bg-gradient-to-r from-primary-500 to-accent-500 hover:from-primary-600 hover:to-accent-600 disabled:from-gray-300 disabled:to-gray-300 text-white py-3 px-6 rounded-xl font-semibold text-base shadow-lg shadow-primary-500/25 transition-all duration-200 hover:shadow-xl hover:shadow-primary-500/30 transform hover:-translate-y-0.5 disabled:transform-none disabled:shadow-none"
                    >
                      {isLoading ? 'Входим...' : 'Войти'}
                    </button>

                    {/* Ссылка на регистрацию */}
                    <div className="text-center mt-4">
                      <button
                        type="button"
                        onClick={() => setActiveTab('register')}
                        className="text-sm text-primary-500 hover:text-primary-600 font-medium"
                      >
                        Нет аккаунта? Зарегистрироваться
                      </button>
                    </div>
                  </div>
                </form>
              </div>
            )}

            {/* Форма регистрации */}
            {activeTab === 'register' && (
              <div className="max-w-md mx-auto space-y-4">
                <form onSubmit={handleRegister}>
                  <div className="bg-white/90 backdrop-blur-sm rounded-2xl p-6 shadow-xl shadow-gray-900/5 border border-gray-200/50">
                    <h2 className="text-lg font-bold text-gray-900 mb-4">Создание аккаунта</h2>
                    
                    {/* Ошибки */}
                    {error && (
                      <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
                        <p className="text-sm text-red-700 font-medium">{error}</p>
                      </div>
                    )}

                    {/* Имя и Фамилия */}
                    <div className="grid grid-cols-2 gap-3 mb-4">
                      <div>
                        <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                          Имя
                        </label>
                        <div className="relative">
                          <UserIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                          <input
                            type="text"
                            value={registerForm.firstName}
                            onChange={(e) => setRegisterForm({ ...registerForm, firstName: e.target.value })}
                            placeholder="Ваше имя"
                            className="w-full pl-9 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                            required
                          />
                        </div>
                      </div>
                      <div>
                        <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                          Фамилия
                        </label>
                        <div className="relative">
                          <UserIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                          <input
                            type="text"
                            value={registerForm.lastName}
                            onChange={(e) => setRegisterForm({ ...registerForm, lastName: e.target.value })}
                            placeholder="Ваша фамилия"
                            className="w-full pl-9 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                            required
                          />
                        </div>
                      </div>
                    </div>

                    {/* Телефон */}
                    <div className="mb-4">
                      <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                        Номер телефона
                      </label>
                      <div className="relative">
                        <PhoneIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                        <input
                          type="tel"
                          value={registerForm.phone}
                          onChange={(e) => {
                            const formatted = formatPhoneNumber(e.target.value);
                            setRegisterForm({ ...registerForm, phone: formatted });
                          }}
                          placeholder="+998 XX XXX XX XX"
                          className="w-full pl-9 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                          required
                        />
                      </div>
                    </div>

                    {/* Email */}
                    <div className="mb-4">
                      <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                        Email <span className="text-gray-500 text-xs normal-case">(необязательно)</span>
                      </label>
                      <div className="relative">
                        <EnvelopeIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                        <input
                          type="email"
                          value={registerForm.email}
                          onChange={(e) => setRegisterForm({ ...registerForm, email: e.target.value })}
                          placeholder="your@email.com"
                          className="w-full pl-9 pr-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                        />
                      </div>
                      <p className="text-xs text-gray-600 mt-1 font-medium">
                        Укажите email для восстановления пароля и уведомлений
                      </p>
                    </div>

                    {/* Пароль */}
                    <div className="mb-4">
                      <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                        Пароль
                      </label>
                      <div className="relative">
                        <LockClosedIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                        <input
                          type={showPassword ? 'text' : 'password'}
                          value={registerForm.password}
                          onChange={(e) => setRegisterForm({ ...registerForm, password: e.target.value })}
                          placeholder="Минимум 8 символов"
                          className="w-full pl-9 pr-12 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                          required
                          minLength={8}
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-gray-700 transition-colors"
                        >
                          {showPassword ? (
                            <EyeSlashIcon className="w-4 h-4" />
                          ) : (
                            <EyeIcon className="w-4 h-4" />
                          )}
                        </button>
                      </div>
                    </div>

                    {/* Подтверждение пароля */}
                    <div className="mb-6">
                      <label className="block text-xs font-semibold text-gray-700 mb-2 uppercase tracking-wide">
                        Повторите пароль
                      </label>
                      <div className="relative">
                        <LockClosedIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-500" />
                        <input
                          type={showConfirmPassword ? 'text' : 'password'}
                          value={registerForm.confirmPassword}
                          onChange={(e) => setRegisterForm({ ...registerForm, confirmPassword: e.target.value })}
                          placeholder="Повторите пароль"
                          className="w-full pl-9 pr-12 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-200 text-sm"
                          required
                        />
                        <button
                          type="button"
                          onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                          className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-gray-700 transition-colors"
                        >
                          {showConfirmPassword ? (
                            <EyeSlashIcon className="w-4 h-4" />
                          ) : (
                            <EyeIcon className="w-4 h-4" />
                          )}
                        </button>
                      </div>
                    </div>

                    {/* Согласие с условиями */}
                    <div className="mb-6">
                      <label className="flex items-start space-x-3">
                        <input
                          type="checkbox"
                          checked={registerForm.agreedToTerms}
                          onChange={(e) => setRegisterForm({ ...registerForm, agreedToTerms: e.target.checked })}
                          className="mt-1 w-4 h-4 text-primary-500 bg-gray-100 border-gray-300 rounded focus:ring-primary-500"
                          required
                        />
                        <span className="text-xs text-gray-600">
                          Я соглашаюсь с{' '}
                          <a href="#" className="text-primary-500 hover:text-primary-600 underline">
                            условиями использования
                          </a>{' '}
                          и{' '}
                          <a href="#" className="text-primary-500 hover:text-primary-600 underline">
                            политикой конфиденциальности
                          </a>
                        </span>
                      </label>
                    </div>

                    {/* Кнопка регистрации */}
                    <button
                      type="submit"
                      disabled={isLoading}
                      className="w-full bg-gradient-to-r from-primary-500 to-accent-500 hover:from-primary-600 hover:to-accent-600 disabled:from-gray-300 disabled:to-gray-300 text-white py-3 px-6 rounded-xl font-semibold text-base shadow-lg shadow-primary-500/25 transition-all duration-200 hover:shadow-xl hover:shadow-primary-500/30 transform hover:-translate-y-0.5 disabled:transform-none disabled:shadow-none"
                    >
                      {isLoading ? 'Регистрируемся...' : 'Создать аккаунт'}
                    </button>

                    {/* Ссылка на вход */}
                    <div className="text-center mt-4">
                      <button
                        type="button"
                        onClick={() => setActiveTab('login')}
                        className="text-sm text-primary-500 hover:text-primary-600 font-medium"
                      >
                        Уже есть аккаунт? Войти
                      </button>
                    </div>
                  </div>
                </form>
              </div>
            )}
          </>
        )}
      </main>

      {/* Подвал */}
      <footer className="px-4 py-6 text-center">
        <p className="text-xs text-gray-600 font-medium">
          © 2024 Circle. Создаем лучшие путешествия вместе
        </p>
      </footer>
    </div>
  );
} 