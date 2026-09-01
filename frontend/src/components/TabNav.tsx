'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { Home, FileText, Share2, MessageSquare, User } from 'lucide-react';

export default function TabNav() {
  const { activeTab, setActiveTab, pushPage } = useAppStore();

  const tabs = [
    { id: 0, label: 'Inicio', icon: Home, page: 'p0' },
    { id: 1, label: 'Escritos', icon: FileText, page: 'p1' },
    { id: 2, label: 'Enjambre', icon: Share2, page: 'p2' },
    { id: 3, label: 'LexIA', icon: MessageSquare, page: 'p3' },
    { id: 4, label: 'Perfil', icon: User, page: 'p4' },
  ];

  return (
    <div className="tabbar" style={{ background: 'var(--sfc)' }}>
      {tabs.map((tab) => (
        <button
          key={tab.id}
          className={clsx('ti', activeTab === tab.id && 'on')}
          onClick={() => {
            setActiveTab(tab.id);
            pushPage(tab.page);
          }}
        >
          <div className="tic">
            <tab.icon 
              width={20} 
              height={20} 
              stroke={activeTab === tab.id ? 'var(--gold)' : 'var(--ghost)'} 
              strokeWidth={1.3} 
            />
          </div>
          <div className="tlb">{tab.label}</div>
        </button>
      ))}
    </div>
  );
}
