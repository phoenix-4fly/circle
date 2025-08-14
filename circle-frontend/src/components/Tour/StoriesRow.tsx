'use client';

import React, { useState, useEffect } from 'react';
import { httpClient } from '@/lib/api';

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

interface StoriesData {
  agencies: Agency[];
  count: number;
}

interface StoriesRowProps {
  onAgencyClick: (agency: Agency, storyIndex: number) => void;
  onStoriesLoaded?: (agencies: Agency[]) => void;
}

export default function StoriesRow({ onAgencyClick, onStoriesLoaded }: StoriesRowProps) {
  const [agencies, setAgencies] = useState<Agency[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadStories = async () => {
      try {
        setLoading(true);
        const response = await httpClient.get('/tours/stories/');
        setAgencies(response.agencies);
        onStoriesLoaded?.(response.agencies);
      } catch (err) {
        console.error('Error loading stories:', err);
        setError('Не удалось загрузить сторисы');
      } finally {
        setLoading(false);
      }
    };

    loadStories();
  }, []);

  if (loading) {
    return (
      <section className="px-4 py-3">
        <div className="flex space-x-3 overflow-x-auto">
          {Array.from({ length: 4 }).map((_, index) => (
            <div key={index} className="flex-shrink-0">
              <div className="w-12 h-12 bg-gray-200 rounded-full animate-pulse"></div>
              <div className="mt-1 w-10 h-2 bg-gray-200 rounded animate-pulse mx-auto"></div>
            </div>
          ))}
        </div>
      </section>
    );
  }

  if (error || agencies.length === 0) {
    return null; // Не показываем блок если нет сторисов или ошибка
  }

  return (
    <section className="px-4 py-3 bg-white">
      <h2 className="text-sm font-medium text-gray-700 mb-2 font-['Helvetica_Neue']">
        Новые туры
      </h2>
      
      <div className="flex space-x-3 overflow-x-auto pb-2">
        {agencies.map((agency) => (
          <div 
            key={agency.agency_id}
            className="flex-shrink-0 cursor-pointer"
            onClick={() => onAgencyClick(agency, 0)}
          >
            {/* Маленький кружок с логотипом агентства */}
            <div className="relative">
              <div className="w-12 h-12 rounded-full bg-gradient-to-r from-orange-400 via-red-500 to-pink-500 p-0.5">
                <div className="w-full h-full rounded-full bg-white p-0.5">
                  {agency.agency_logo ? (
                    <img 
                      src={agency.agency_logo} 
                      alt={agency.agency_name}
                      className="w-full h-full rounded-full object-cover"
                    />
                  ) : (
                    <div className="w-full h-full rounded-full bg-gradient-to-br from-orange-400 to-red-500 flex items-center justify-center text-white font-semibold text-sm font-['Helvetica_Neue']">
                      {agency.agency_name.charAt(0)}
                    </div>
                  )}
                </div>
              </div>
              
              {/* Индикатор количества сторисов */}
              {agency.stories.length > 1 && (
                <div className="absolute -top-1 -right-1 w-5 h-5 bg-orange-500 rounded-full flex items-center justify-center">
                  <span className="text-white text-xs font-bold">{agency.stories.length}</span>
                </div>
              )}
              
              {/* Иконка медиа типа */}
              <div className="absolute bottom-0 right-0 w-4 h-4 bg-white rounded-full flex items-center justify-center shadow-sm">
                <div className="w-2.5 h-2.5 bg-gradient-to-r from-orange-500 to-red-500 rounded-full flex items-center justify-center">
                  {agency.stories[0]?.media_type === 'video' ? (
                    <svg className="w-1.5 h-1.5 text-white ml-0.5" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M8 5v14l11-7z"/>
                    </svg>
                  ) : (
                    <svg className="w-1.5 h-1.5 text-white" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/>
                    </svg>
                  )}
                </div>
              </div>
            </div>
            
            {/* Название агентства */}
            <p className="text-xs text-gray-600 text-center mt-1 max-w-[48px] truncate font-['Helvetica_Neue']">
              {agency.agency_name}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
} 