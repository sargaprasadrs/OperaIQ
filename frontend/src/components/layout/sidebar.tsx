'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { BarChart3, Upload, CheckSquare, FileText, Search, Settings } from 'lucide-react';

export function Sidebar() {
  const pathname = usePathname();

  const links = [
    { href: '/', label: 'Dashboard', icon: BarChart3 },
    { href: '/upload', label: 'Upload', icon: Upload },
    { href: '/review', label: 'Review Queue', icon: CheckSquare },
    { href: '/search', label: 'Search & History', icon: Search },
  ];

  return (
    <aside className="fixed left-0 top-0 h-screen w-64 border-r border-gray-200 bg-white p-6">
      <div className="mb-8">
        <Link href="/">
          <div className="flex items-center space-x-2">
            <div className="flex items-center justify-center w-8 h-8 rounded bg-blue-600">
              <BarChart3 className="w-5 h-5 text-white" />
            </div>
            <span className="text-lg font-bold text-gray-900">OperaiQ</span>
          </div>
        </Link>
      </div>

      <nav className="space-y-2">
        {links.map((link) => {
          const Icon = link.icon;
          const isActive = pathname === link.href;

          return (
            <Link key={link.href} href={link.href}>
              <div
                className={`flex items-center space-x-3 rounded-lg px-4 py-2.5 transition-colors ${
                  isActive ? 'bg-blue-50 text-blue-600' : 'text-gray-700 hover:bg-gray-50'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span className="text-sm font-medium">{link.label}</span>
              </div>
            </Link>
          );
        })}
      </nav>

      <div className="absolute bottom-6 left-6 right-6">
        <Link href="/settings">
          <div className="flex items-center space-x-3 rounded-lg px-4 py-2.5 text-gray-700 hover:bg-gray-50 transition-colors">
            <Settings className="w-5 h-5" />
            <span className="text-sm font-medium">Settings</span>
          </div>
        </Link>
      </div>
    </aside>
  );
}
