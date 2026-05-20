import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { Providers } from '@/components/providers';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
});

export const metadata: Metadata = {
  title: {
    default: 'RecruiterAI - AI-Powered Recruitment Platform',
    template: '%s | RecruiterAI',
  },
  description:
    'Screen candidates intelligently with AI-powered resume parsing, semantic search, and automated ranking.',
  keywords: ['recruitment', 'AI', 'hiring', 'resume screening', 'candidate ranking'],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans antialiased`}>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
