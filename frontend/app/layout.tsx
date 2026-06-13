import type { Metadata } from 'next';
import { Providers } from './providers';
import '@/styles/globals.css';

export const metadata: Metadata = {
  title: process.env.NEXT_PUBLIC_APP_NAME || 'VectraMind',
  description: process.env.NEXT_PUBLIC_APP_DESCRIPTION || 'AI-Powered PDF Chat Agent',
  icons: {
    icon: '/favicon.ico',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="bg-white dark:bg-slate-900 transition-colors duration-200">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
