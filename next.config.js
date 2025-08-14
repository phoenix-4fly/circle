/** @type {import('next').NextConfig} */
const nextConfig = {
  // Настройки для Telegram WebApp - только для production
  assetPrefix: process.env.NODE_ENV === 'production' ? '/webapp' : '',
  trailingSlash: true,
  
  // Standalone mode для Docker - только для production
  output: process.env.NODE_ENV === 'production' ? 'standalone' : undefined,
  
  // Базовые оптимизации
  poweredByHeader: false,
  compress: true,
  
  // Оптимизация изображений
  images: {
    unoptimized: true,
    formats: ['image/webp', 'image/avif'],
    minimumCacheTTL: 60,
  },

  // Алиасы
  webpack: (config, { dev }) => {
    config.resolve.alias = {
      ...config.resolve.alias,
      '@': require('path').resolve(__dirname, './src'),
    };
    return config;
  },

  // Компрессия и кеширование
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          {
            key: 'X-Content-Type-Options',
            value: 'nosniff',
          },
          {
            key: 'X-Frame-Options',
            value: 'DENY',
          },
          {
            key: 'X-XSS-Protection',
            value: '1; mode=block',
          },
        ],
      },
    ];
  },
}

module.exports = nextConfig 