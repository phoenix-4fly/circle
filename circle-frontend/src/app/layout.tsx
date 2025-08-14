import type { Metadata } from 'next'
import './globals.css'
import ConditionalBottomNav from '../components/Layout/ConditionalBottomNav'
import ConditionalAuthBanner from '../components/Layout/ConditionalAuthBanner'
import MainContent from '../components/Layout/MainContent'
import Providers from '@/components/Providers'

export const metadata: Metadata = {
  title: 'Circle - Путешествия с единомышленниками',
  description: 'Найди свою компанию для незабываемых путешествий',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ru" suppressHydrationWarning>
      <head>
        <script src="https://telegram.org/js/telegram-web-app.js" async></script>
      </head>
      <body className="telegram-webapp" suppressHydrationWarning>
        <Providers>
          <ConditionalAuthBanner />
          <div className="min-h-screen flex flex-col">
            <MainContent>
              {children}
            </MainContent>
            <ConditionalBottomNav />
          </div>
        </Providers>
      </body>
    </html>
  )
} 