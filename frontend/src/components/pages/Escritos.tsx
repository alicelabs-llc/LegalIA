'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { useState } from 'react';
import { escritosAPI, descargarArchivo } from '@/lib/api';
import { Loader2, Download, CheckCircle2 } from 'lucide-react';

export default function EscritosPage() {
  const [nivel, setNivel] = useState(1);
  const [materia, setMateria] = useState('Laboral');
  const [tipo, setTipo] = useState('Demanda laboral — despido intempestivo');
  const [actor, setActor] = useState('María Elena Torres Vega');
  const [demandado, setDemandado] = useState('Empresa ABC S.A.');
  const [juzgado, setJuzgado] = useState('Unidad Judicial de Trabajo de Quito');
  const [hechos, setHechos] = useState('La actora prestó servicios desde el 15 de enero de 2016 hasta el 3 de marzo de 2024, cuando fue despedida intempestivamente sin causa ni liquidación.');
  const [pretension, setPretension] = useState('Se condene al pago de indemnización por despido intempestivo, desahucio y beneficios de ley con intereses.');
  
  const [loading, setLoading] = useState(false);
  const [generado, setGenerado] = useState('');
  const [step, setStep] = useState<'form' | 'result'>('form');

  const handleGenerar = async () => {
    setLoading(true);
    setGenerado('');
    setStep('result');
    
    try {
      await escritosAPI.generar({
        nivel, tipo, materia, actor, demandado, juzgado, hechos, pretension
      }, (chunk) => {
        setGenerado(prev => prev + chunk);
      });
    } catch (error: any) {
      alert('Error: ' + error.message);
      setStep('form');
    } finally {
      setLoading(false);
    }
  };

  const handleExportar = async (formato: 'DOCX' | 'PDF') => {
    try {
      const res = await escritosAPI.exportar({
        texto: generado,
        formato,
        titulo: tipo
      });
      if (res.contenido_base64) {
        descargarArchivo(res.contenido_base64, res.nombre, res.mime);
      }
    } catch (error: any) {
      alert('Error al exportar: ' + error.message);
    }
  };

  const niveles = [
    { id: 0, label: 'Nivel I', title: 'Estándar' },
    { id: 1, label: 'Nivel II', title: 'Profesional', badge: 'Popular' },
    { id: 2, label: 'Nivel III', title: 'Litigación' },
    { id: 3, label: 'Nivel IV', title: 'Litis Plena' },
  ];

  if (step === 'result') {
    return (
      <div className="page active scroll-hide flex flex-col h-full" id="p1-res">
        <div className="tnav">
          <button className="text-[12px] text-var-gold" onClick={() => setStep('form')}>← Volver</button>
          <div className="tt flex-1 text-center pr-10">Resultado</div>
        </div>
        
        <div className="flex-1 p-5 overflow-y-auto">
          <div 
            className="bg-var-sfc p-6 rounded-2xl border border-var-br shadow-sm min-h-full font-serif text-[14px] leading-relaxed whitespace-pre-wrap animate-fade"
            style={{ backgroundColor: 'var(--sfc)', borderColor: 'var(--br)' }}
          >
            {generado || (loading && <div className="flex items-center gap-2 text-var-lt"><Loader2 className="animate-spin" width={16} /> Generando escrito jurídico...</div>)}
          </div>
        </div>

        {!loading && generado && (
          <div className="p-4 bg-var-sfc border-t border-var-br mb-20 flex gap-2">
            <button 
              className="flex-1 flex items-center justify-center gap-2 p-3 bg-var-gold text-white rounded-xl text-[13px] font-medium"
              style={{ backgroundColor: 'var(--gold)' }}
              onClick={() => handleExportar('DOCX')}
            >
              <Download width={16} /> Word
            </button>
            <button 
              className="flex-1 flex items-center justify-center gap-2 p-3 bg-var-ink text-white rounded-xl text-[13px] font-medium"
              style={{ backgroundColor: 'var(--ink)' }}
              onClick={() => handleExportar('PDF')}
            >
              <Download width={16} /> PDF
            </button>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="page active scroll-hide" id="p1">
      <div className="tnav"><div className="tt">Escritos Jurídicos</div></div>
      
      <div style={{ padding: '13px 20px 4px' }}>
        <span style={{ fontSize: '9px', letterSpacing: '2px', textTransform: 'uppercase', color: 'var(--lt)' }}>Nivel de profundidad</span>
      </div>
      
      <div className="nscr">
        {niveles.map((n) => (
          <div 
            key={n.id} 
            className={clsx('nc', nivel === n.id && 'sel')} 
            onClick={() => setNivel(n.id)}
          >
            {n.badge && <div className="nc-b">{n.badge}</div>}
            <div className="ncl">{n.label}</div>
            <div className="ncn">{n.title}</div>
          </div>
        ))}
      </div>

      <div className="fs">
        <label className="fl">Tipo de escrito</label>
        <select 
          className="inp" 
          value={tipo} 
          onChange={(e) => setTipo(e.target.value)}
        >
          <option>Demanda laboral — despido intempestivo</option>
          <option>Demanda civil — cobro de obligación</option>
          <option>Contestación a la demanda</option>
          <option>Recurso de apelación</option>
          <option>Medida cautelar</option>
          <option>Poder especial</option>
          <option>Acusación particular</option>
        </select>
      </div>

      <div className="fs">
        <label className="fl">Materia</label>
        <select 
          className="inp" 
          value={materia} 
          onChange={(e) => setMateria(e.target.value)}
        >
          <option>Laboral</option>
          <option>Civil</option>
          <option>Penal</option>
          <option>Mercantil</option>
        </select>
      </div>

      <div className="fs">
        <label className="fl">Actor</label>
        <input className="inp" value={actor} onChange={e => setActor(e.target.value)} />
      </div>

      <div className="fs">
        <label className="fl">Demandado</label>
        <input className="inp" value={demandado} onChange={e => setDemandado(e.target.value)} />
      </div>

      <div className="fs">
        <label className="fl">Juzgado</label>
        <input className="inp" value={juzgado} onChange={e => setJuzgado(e.target.value)} />
      </div>

      <div className="fs">
        <label className="fl">Hechos</label>
        <textarea className="inp" style={{ minHeight: '80px' }} value={hechos} onChange={e => setHechos(e.target.value)} />
      </div>

      <div className="fs">
        <label className="fl">Pretensión</label>
        <textarea className="inp" style={{ minHeight: '60px' }} value={pretension} onChange={e => setPretension(e.target.value)} />
      </div>

      <button className="pbtn gold" style={{ width: 'calc(100% - 40px)' }} onClick={handleGenerar}>
        {loading ? <Loader2 className="animate-spin" width={16} /> : 'Generar escrito'}
      </button>
      
      <div style={{ height: '40px' }}></div>
    </div>
  );
}
