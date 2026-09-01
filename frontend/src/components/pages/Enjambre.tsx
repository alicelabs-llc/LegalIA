'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { useState } from 'react';
import { enjambreAPI } from '@/lib/api';
import { Share2, Zap, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';

export default function EnjambrePage() {
  const [caso, setCaso] = useState('');
  const [materia, setMateria] = useState('Laboral');
  const [loading, setLoading] = useState(false);
  const [resultado, setResultado] = useState<any>(null);

  const handleAnalizar = async () => {
    if (!caso) return alert('Por favor describa el caso');
    setLoading(true);
    setResultado(null);
    try {
      const res = await enjambreAPI.analizar(caso, materia);
      setResultado(res);
    } catch (error: any) {
      alert('Error: ' + error.message);
    } finally {
      setLoading(false);
    }
  };
  const agents = [
    { name: 'Investigador', desc: 'Analiza hechos y jurisprudencia' },
    { name: 'Estratega', desc: 'Define la ruta procesal óptima' },
    { name: 'Redactor', desc: 'Proyecta el texto jurídico' },
    { name: 'Crítico', desc: 'Busca fallas en el argumento' },
    { name: 'Normativo', desc: 'Asegura cumplimiento legal' },
    { name: 'Consolidador', desc: 'Finaliza el documento' },
  ];

  return (
    <div className="page active scroll-hide" id="p2">
      <div className="tnav"><div className="tt">Enjambre IA</div></div>
      
      <div style={{ padding: '20px' }}>
        <div style={{ background: 'var(--goldb)', padding: '20px', borderRadius: '14px', border: '.5px solid var(--goldt)', textAlign: 'center' }}>
          <Share2 width={32} height={32} stroke="var(--gold)" style={{ margin: '0 auto 10px' }} />
          <div style={{ fontFamily: 'var(--fs)', fontSize: '20px', marginBottom: '4px' }}>Análisis Multidisciplinario</div>
          <div style={{ fontSize: '12px', color: 'var(--mid)', lineHeight: 1.4 }}>Seis agentes de IA trabajarán en paralelo para resolver su caso desde diferentes perspectivas legales.</div>
        </div>
      </div>

      <div style={{ padding: '0 20px' }}>
        <div style={{ fontSize: '9px', letterSpacing: '2px', textTransform: 'uppercase', color: 'var(--lt)', marginBottom: '10px' }}>Agentes Activos</div>
        <div className="grid grid-cols-2 gap-3">
          {agents.map((agent) => (
            <div key={agent.name} style={{ background: 'var(--sfc)', padding: '12px', borderRadius: '12px', border: '.5px solid var(--br)' }}>
              <div style={{ fontSize: '13px', fontWeight: 600, marginBottom: '2px' }}>{agent.name}</div>
              <div style={{ fontSize: '10px', color: 'var(--lt)', lineHeight: 1.2 }}>{agent.desc}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="fs" style={{ marginTop: '20px' }}>
        <label className="fl">Descripción del problema</label>
        <textarea 
          className="inp" 
          style={{ minHeight: '120px' }} 
          placeholder="Describa el caso complejo que desea que el Enjambre analice..." 
          value={caso}
          onChange={e => setCaso(e.target.value)}
        />
      </div>

      <button className="pbtn gold" style={{ width: 'calc(100% - 40px)' }} onClick={handleAnalizar} disabled={loading}>
        {loading ? <Loader2 className="animate-spin" width={16} /> : <><Zap width={14} height={14} fill="white" strokeWidth={0} /> Iniciar Enjambre</>}
      </button>

      {resultado && (
        <div className="p-5 animate-fade">
          <div className="text-[9px] uppercase tracking-widest text-var-lt mb-3 flex items-center gap-2">
            <CheckCircle2 width={12} className="text-var-ok" /> Análisis completado
          </div>
          <div className="space-y-4">
            {Object.entries(resultado.analisis || {}).map(([agente, texto]: any) => (
              <div key={agente} className="bg-var-sfc p-4 rounded-xl border border-var-br" style={{ backgroundColor: 'var(--sfc)', borderColor: 'var(--br)' }}>
                <div className="text-[12px] font-bold text-var-gold mb-1 uppercase tracking-wider">{agente}</div>
                <div className="text-[13px] leading-relaxed text-var-ink">{texto}</div>
              </div>
            ))}
          </div>
        </div>
      )}
      
      <div style={{ height: '80px' }}></div>
    </div>
  );
}
