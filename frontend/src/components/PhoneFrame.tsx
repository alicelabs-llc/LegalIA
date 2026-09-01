'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { useEffect } from 'react';

export default function PhoneFrame({ children }: { children: React.ReactNode }) {
  const { theme } = useAppStore();

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  return (
    <div className="phone">
      {/* iOS Status Bar */}
      <div className="status" style={{ background: 'var(--sfc)' }}>
        <span style={{ fontSize: '15px', fontWeight: 500, color: 'var(--ink)' }}>9:41</span>
        <div style={{ display: 'flex', gap: '5px', alignItems: 'center' }}>
          <svg width="16" height="11" viewBox="0 0 16 11" fill="var(--ink)">
            <rect x="0" y="3" width="3" height="8" rx="1" opacity=".4" />
            <rect x="4" y="2" width="3" height="9" rx="1" opacity=".7" />
            <rect x="8.5" y="0" width="3" height="11" rx="1" opacity=".9" />
            <rect x="13" y="0" width="3" height="11" rx="1" />
          </svg>
          <svg width="26" height="12" viewBox="0 0 26 12" fill="none">
            <rect x=".5" y=".5" width="22" height="11" rx="3.5" stroke="var(--ink)" strokeOpacity=".3" />
            <rect x="2" y="2" width="18" height="8" rx="2" fill="var(--ink)" />
          </svg>
        </div>
      </div>

      <div className="screen">
        {children}
      </div>

      {/* Tab Bar will be rendered inside components as needed or here if global */}
    </div>
  );
}
