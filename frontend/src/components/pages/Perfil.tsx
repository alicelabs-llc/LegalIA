'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { Settings, CreditCard, Shield, Book, LogOut, Moon, Sun, Palette } from 'lucide-react';

export default function PerfilPage() {
  const { theme, setTheme } = useAppStore();

  const themes = [
    { id: 'marfil', label: 'Marfil', icon: Sun, color: '#F7F5F1' },
    { id: 'dark', label: 'Oscuro', icon: Moon, color: '#141414' },
    { id: 'blue', label: 'Azul', icon: Palette, color: '#1A2035' },
  ];

  return (
    <div className="page active scroll-hide" id="p4">
      <div className="tnav"><div className="tt">Configuración</div></div>
      
      <div className="flex flex-col items-center p-6 border-bottom border-var-br" style={{ borderBottom: '.5px solid var(--br)' }}>
        <div className="w-20 h-20 bg-var-gold rounded-full flex items-center justify-center text-white text-2xl font-serif mb-3" style={{ backgroundColor: 'var(--gold)' }}>EF</div>
        <div className="font-serif text-xl">Dr. Edison Flores</div>
        <div className="text-[11px] text-var-lt uppercase tracking-widest mt-1">Quito, Ecuador</div>
      </div>

      <div className="p-5">
        <div className="text-[9px] uppercase tracking-widest text-var-lt mb-3">Apariencia</div>
        <div className="flex gap-3">
          {themes.map((t) => (
            <div 
              key={t.id} 
              className={clsx(
                'flex-1 p-3 rounded-xl border flex flex-col items-center gap-2 cursor-pointer transition-all',
                theme === t.id ? 'border-var-gold bg-var-goldb' : 'border-var-br bg-var-sfc'
              )}
              style={{
                borderColor: theme === t.id ? 'var(--gold)' : 'var(--br)',
                backgroundColor: theme === t.id ? 'var(--goldb)' : 'var(--sfc)'
              }}
              onClick={() => setTheme(t.id as any)}
            >
              <t.icon width={18} height={18} stroke={theme === t.id ? 'var(--gold)' : 'var(--lt)'} />
              <div className="text-[11px]" style={{ color: theme === t.id ? 'var(--gold)' : 'var(--ink)' }}>{t.label}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="px-5 space-y-1">
        <div className="text-[9px] uppercase tracking-widest text-var-lt mb-3">Cuenta y Seguridad</div>
        <MenuItem icon={Book} label="Leyes guardadas" count="12" />
        <MenuItem icon={CreditCard} label="Suscripción" sub="Plan Profesional" />
        <MenuItem icon={Shield} label="Seguridad" />
        <MenuItem icon={Settings} label="Preferencias" />
        <MenuItem icon={LogOut} label="Cerrar sesión" color="var(--err)" />
      </div>

      <div style={{ height: '100px' }}></div>
    </div>
  );
}

function MenuItem({ icon: Icon, label, sub, count, color }: any) {
  return (
    <div className="flex items-center gap-4 p-3 bg-var-sfc rounded-xl border border-transparent hover:border-var-br cursor-pointer" style={{ backgroundColor: 'var(--sfc)' }}>
      <div className="p-2 rounded-lg" style={{ backgroundColor: 'var(--bg)' }}>
        <Icon width={16} height={16} stroke={color || 'var(--gold)'} />
      </div>
      <div className="flex-1">
        <div className="text-[13px] font-medium" style={{ color: color || 'var(--ink)' }}>{label}</div>
        {sub && <div className="text-[10px] text-var-lt">{sub}</div>}
      </div>
      {count && <div className="text-[10px] bg-var-gold text-white px-2 py-0.5 rounded-full" style={{ backgroundColor: 'var(--gold)' }}>{count}</div>}
    </div>
  );
}
