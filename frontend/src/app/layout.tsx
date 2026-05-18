import type { Metadata } from 'next';
import './globals.css';
import { MainLayout } from '@/components/layout/main';

export const metadata: Metadata = {
  title: 'OperaiQ - Operational Intelligence Platform',
  description: 'AI-powered operational intelligence and workflow automation for manufacturing',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <MainLayout>{children}</MainLayout>
      </body>
    </html>
  );
}
