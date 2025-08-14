'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { XMarkIcon } from '@heroicons/react/24/outline';

interface Story {
  id: number;
  title: string;
  description: string;
  order: number;
  video_url: string | null;
  video_title: string | null;
  image_url: string | null;
  image_title: string | null;
  media_type: 'video' | 'image' | null;
  agency_id: number;
  agency_name: string;
  agency_logo: string;
  tour_id: number;
  tour_title: string;
  tour_slug: string;
  tour_price: string;
  tour_duration: number;
  created_at: string;
}

interface Agency {
  agency_id: number;
  agency_name: string;
  agency_logo: string | null;
  stories: Story[];
}

interface StoryViewerProps {
  agency: Agency;
  currentStoryIndex: number;
  onClose: () => void;
  onNext?: () => void;
  onPrevious?: () => void;
}

export default function StoryViewer({ 
  agency, 
  currentStoryIndex, 
  onClose, 
  onNext, 
  onPrevious 
}: StoryViewerProps) {
  const router = useRouter();
  const videoRef = useRef<HTMLVideoElement>(null);
  const imageRef = useRef<HTMLImageElement>(null);
  const [progress, setProgress] = useState(0);
  const [isPaused, setIsPaused] = useState(false);
  const [imageTimer, setImageTimer] = useState<NodeJS.Timeout | null>(null);
  
  const currentStory = agency.stories[currentStoryIndex];
  const isVideo = currentStory?.media_type === 'video';
  const isImage = currentStory?.media_type === 'image';

  // Автоматическое воспроизведение видео или таймер для картинок
  useEffect(() => {
    setProgress(0);
    setIsPaused(false);
    
    if (isVideo && currentStory?.video_url) {
      const video = videoRef.current;
      if (!video) return;

      const handleTimeUpdate = () => {
        const progress = (video.currentTime / video.duration) * 100;
        setProgress(progress);
      };

      const handleEnded = () => {
        if (onNext) {
          onNext();
        } else {
          onClose();
        }
      };

      video.addEventListener('timeupdate', handleTimeUpdate);
      video.addEventListener('ended', handleEnded);
      
      // Автоматическое воспроизведение
      video.play().catch(() => {
        setIsPaused(true);
      });

      return () => {
        video.removeEventListener('timeupdate', handleTimeUpdate);
        video.removeEventListener('ended', handleEnded);
      };
    } else if (isImage) {
      // Таймер для картинок (5 секунд)
      const duration = 5000;
      const interval = 50;
      let currentProgress = 0;
      
      const timer = setInterval(() => {
        currentProgress += (interval / duration) * 100;
        setProgress(currentProgress);
        
        if (currentProgress >= 100) {
          clearInterval(timer);
          if (onNext) {
            onNext();
          } else {
            onClose();
          }
        }
      }, interval);
      
      setImageTimer(timer);
      
      return () => {
        clearInterval(timer);
        setImageTimer(null);
      };
    }
  }, [currentStory, isVideo, isImage, onNext, onClose]);

  const handleMediaClick = () => {
    if (isVideo) {
      const video = videoRef.current;
      if (!video) return;

      if (video.paused) {
        video.play();
        setIsPaused(false);
      } else {
        video.pause();
        setIsPaused(true);
      }
    } else if (isImage) {
      // Для картинок - приостановка/возобновление таймера
      if (isPaused) {
        // Возобновляем таймер
        if (imageTimer) {
          clearInterval(imageTimer);
        }
        // Создаем новый таймер с оставшимся временем
        const remainingTime = ((100 - progress) / 100) * 5000;
        const interval = 50;
        
        const timer = setInterval(() => {
          setProgress(prev => {
            const newProgress = prev + (interval / remainingTime) * 100;
            if (newProgress >= 100) {
              clearInterval(timer);
              if (onNext) {
                onNext();
              } else {
                onClose();
              }
              return 100;
            }
            return newProgress;
          });
        }, interval);
        
        setImageTimer(timer);
        setIsPaused(false);
      } else {
        // Приостанавливаем таймер
        if (imageTimer) {
          clearInterval(imageTimer);
          setImageTimer(null);
        }
        setIsPaused(true);
      }
    }
  };

  const handleTourClick = () => {
    router.push(`/tours/${currentStory.tour_id}`);
  };

  // Клик по экрану для перехода к следующему/предыдущему
  const handleScreenClick = (e: React.MouseEvent) => {
    const rect = (e.target as HTMLElement).getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const screenWidth = rect.width;

    if (clickX < screenWidth / 3) {
      // Левая треть - предыдущий сторис
      if (onPrevious) {
        onPrevious();
      }
    } else if (clickX > (screenWidth * 2) / 3) {
      // Правая треть - следующий сторис
      if (onNext) {
        onNext();
      }
    } else {
      // Центр - пауза/воспроизведение
      handleMediaClick();
    }
  };

  return (
    <div className="fixed inset-0 bg-black z-50 flex flex-col">
      {/* Прогресс бар */}
      <div className="absolute top-0 left-0 right-0 z-10">
        <div className="flex space-x-1 p-2">
          {agency.stories.map((_, index) => (
            <div 
              key={index}
              className="flex-1 h-1 bg-white bg-opacity-30 rounded"
            >
              <div 
                className="h-full bg-white rounded transition-all duration-100"
                style={{ 
                  width: index === currentStoryIndex
                    ? `${progress}%` 
                    : index < currentStoryIndex 
                      ? '100%' 
                      : '0%'
                }}
              />
            </div>
          ))}
        </div>
      </div>

      {/* Кнопка закрытия */}
      <button 
        onClick={onClose}
        className="absolute top-4 right-4 z-10 w-8 h-8 bg-black bg-opacity-50 rounded-full flex items-center justify-center text-white"
      >
        <XMarkIcon className="w-5 h-5" />
      </button>

      {/* Медиа контент */}
      <div 
        className="flex-1 relative cursor-pointer"
        onClick={handleScreenClick}
      >
        {isVideo && currentStory?.video_url ? (
          <video
            ref={videoRef}
            src={currentStory.video_url}
            className="w-full h-full object-cover"
            muted
            playsInline
          />
        ) : isImage && currentStory?.image_url ? (
          <img
            ref={imageRef}
            src={currentStory.image_url}
            alt={currentStory.image_title || currentStory.title}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full bg-gray-800 flex items-center justify-center">
            <p className="text-white">Медиа недоступно</p>
          </div>
        )}
        
        {/* Индикатор паузы */}
        {isPaused && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-16 h-16 bg-black bg-opacity-50 rounded-full flex items-center justify-center">
              <svg className="w-8 h-8 text-white ml-1" viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5v14l11-7z"/>
              </svg>
            </div>
          </div>
        )}
      </div>

      {/* Информация о туре */}
      <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black to-transparent p-6 pt-12">
        {/* Информация об агентстве */}
        <div className="flex items-center mb-3">
          {agency.agency_logo ? (
            <img 
              src={agency.agency_logo} 
              alt={agency.agency_name}
              className="w-8 h-8 rounded-full mr-2"
            />
          ) : (
            <div className="w-8 h-8 rounded-full bg-orange-500 flex items-center justify-center mr-2">
              <span className="text-white text-xs font-bold">{agency.agency_name.charAt(0)}</span>
            </div>
          )}
          <span className="text-white text-sm font-medium font-['Helvetica_Neue']">
            {agency.agency_name}
          </span>
        </div>
        
        <h3 className="text-white text-lg font-semibold mb-1 font-['Helvetica_Neue']">
          {currentStory.title}
        </h3>
        <p className="text-white text-sm opacity-90 mb-4 font-['Helvetica_Neue']">
          {currentStory.description}
        </p>
        
        {/* Информация о туре */}
        <div className="flex items-center justify-between mb-4">
          <div>
            <p className="text-white text-sm font-medium font-['Helvetica_Neue']">
              {currentStory.tour_title}
            </p>
            <p className="text-white text-xs opacity-75 font-['Helvetica_Neue']">
              {currentStory.tour_duration} дней • от {parseInt(currentStory.tour_price).toLocaleString()} сум
            </p>
          </div>
        </div>

        {/* Кнопка перехода к туру */}
        <button
          onClick={handleTourClick}
          className="w-full bg-gradient-to-r from-orange-500 to-red-500 text-white py-3 rounded-xl font-semibold font-['Helvetica_Neue'] hover:from-orange-600 hover:to-red-600 transition-all"
        >
          Подробнее о туре
        </button>
      </div>
    </div>
  );
} 