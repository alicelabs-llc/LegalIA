'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { FileText, Share2, MessageSquare, User } from 'lucide-react';

export default function HomePage() {
  const { setActiveTab, pushPage } = useAppStore();

  const quickActions = [
    { id: 1, title: 'Escritos', sub: '4 niveles · Word · PDF', icon: FileText, color: 'gold', page: 'p1', tab: 1 },
    { id: 2, title: 'Enjambre IA', sub: '6 agentes', icon: Share2, color: 'gray', page: 'p2', tab: 2 },
    { id: 3, title: 'Asistente', sub: 'Chat + notas + voz', icon: MessageSquare, color: 'gray', page: 'p3', tab: 3 },
    { id: 4, title: 'Perfil', sub: 'Ajustes · leyes · cuentas', icon: User, color: 'gray', page: 'p4', tab: 4 },
  ];

  return (
    <div className="page active scroll-hide" id="p0">
      <div className="hhdr">
        <div style={{ fontSize: '10px', color: 'rgba(255,255,255,0.4)', letterSpacing: '2px', textTransform: 'uppercase', marginBottom: '4px' }}>Buenos días</div>
        <div style={{ fontFamily: 'var(--fs)', fontSize: '25px', color: '#fff', marginBottom: '4px' }}>Dr. Edison Flores</div>
        <div style={{ fontSize: '10px', color: 'var(--goldt)', letterSpacing: '1px', textTransform: 'uppercase' }}>Plan Profesional · Activo</div>
      </div>

      <div style={{ padding: '14px 20px 0' }}>
        <div style={{ fontSize: '9px', letterSpacing: '2px', textTransform: 'uppercase', color: 'var(--lt)', marginBottom: '8px' }}>Hoy</div>
        <div style={{ background: 'var(--sfc)', borderRadius: '14px', border: '.5px solid var(--br)', overflow: 'hidden' }}>
          <div style={{ padding: '12px 16px', borderBottom: '.5px solid var(--br)', display: 'flex', gap: '10px', alignItems: 'center', cursor: 'pointer' }}>
            <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--err)' }}></div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '13px', fontWeight: 500, color: 'var(--ink)' }}>Audiencia González vs. ABC</div>
              <div style={{ fontSize: '11px', color: 'var(--lt)' }}>Trabajo · hoy 15:00 · Quito</div>
            </div>
            <span style={{ fontFamily: 'var(--fm)', fontSize: '11px', color: 'var(--err)', fontWeight: 700 }}>15:00</span>
          </div>
          <div style={{ padding: '12px 16px', display: 'flex', gap: '10px', alignItems: 'center', cursor: 'pointer' }}>
            <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--gold)' }}></div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '13px', fontWeight: 500, color: 'var(--ink)' }}>Plazo apelación — Rodríguez</div>
              <div style={{ fontSize: '11px', color: 'var(--lt)' }}>Art. 307 COGEP · vence hoy</div>
            </div>
            <span style={{ fontFamily: 'var(--fm)', fontSize: '11px', color: 'var(--gold)', fontWeight: 700 }}>¡HOY!</span>
          </div>
        </div>
      </div>

      <div className="qgrid">
        {quickActions.map((action) => (
          <div 
            key={action.id} 
            className={clsx('qc', action.color === 'gold' && 'gld')} 
            onClick={() => {
              setActiveTab(action.tab);
              pushPage(action.page);
            }}
          >
            <div className="qi">
              <action.icon 
                width={16} 
                height={16} 
                stroke={action.color === 'gold' ? '#fff' : 'var(--gold)'} 
                strokeWidth={1.3} 
              />
            </div>
            <div className="qt">{action.title}</div>
            <div className="qs">{action.sub}</div>
          </div>
        ))}
      </div>

      <div style={{ padding: '14px 20px 6px' }}>
        <span style={{ fontSize: '9px', letterSpacing: '2px', textTransform: 'uppercase', color: 'var(--lt)' }}>Casos activos</span>
      </div>
      <div style={{ background: 'var(--sfc)', borderRadius: '14px', border: '.5px solid var(--br)', margin: '0 20px', overflow: 'hidden' }}>
        <div style={{ padding: '13px 16px', borderBottom: '.5px solid var(--br)', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{ width: '7px', height: '7px', borderRadius: '50%', background: 'var(--gold)' }}></div>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: 'var(--fs)', fontSize: '15px' }}>González vs. Empresa ABC</div>
            <div style={{ display: 'flex', gap: '5px', marginTop: '3px' }}>
              <span style={{ fontSize: '9px', padding: '2px 8px', borderRadius: '20px', background: 'var(--bg)', color: 'var(--mid)' }}>Laboral</span>
              <span style={{ fontSize: '9px', padding: '2px 8px', borderRadius: '20px', background: '#E5F3EC', color: 'var(--ok)' }}>Activo</span>
              <span style={{ fontSize: '9px', padding: '2px 8px', borderRadius: '20px', background: 'var(--goldb)', color: 'var(--gold)' }}>Riesgo medio</span>
            </div>
          </div>
        </div>
        <div style={{ padding: '13px 16px', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{ width: '7px', height: '7px', borderRadius: '50%', background: 'var(--err)' }}></div>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: 'var(--fs)', fontSize: '15px' }}>Denuncia penal — estafa</div>
            <div style={{ display: 'flex', gap: '5px', marginTop: '3px' }}>
              <span style={{ fontSize: '9px', padding: '2px 8px', borderRadius: '20px', background: 'var(--bg)', color: 'var(--mid)' }}>Penal</span>
              <span style={{ fontSize: '9px', padding: '2px 8px', borderRadius: '20px', background: '#E5F3EC', color: 'var(--ok)' }}>Activo</span>
              <span style={{ fontSize: '9px', padding: '2px 8px', borderRadius: '20px', background: '#FAECEC', color: 'var(--err)' }}>Riesgo alto</span>
            </div>
          </div>
        </div>
      </div>
      <div style={{ height: '20px' }}></div>
    </div>
  );
}
