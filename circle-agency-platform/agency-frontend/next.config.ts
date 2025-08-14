import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  experimental: {
    optimizePackageImports: ['@heroicons/react']
  },
  images: {
    domains: ['localhost', 'api.platform.circles.uz', 'platform.circles.uz'],
    remotePatterns: [
      {
        protocol: 'http',
        hostname: 'localhost',
        port: '8002',
        pathname: '/media/**',
      },
      {
        protocol: 'https',
        hostname: 'api.platform.circles.uz',
        pathname: '/media/**',
      },
    ],
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: `${process.env.NEXT_PUBLIC_API_URL}/:path*`,
      },
    ];
  },
  output: 'standalone',
};

export default nextConfig;