'use client';

import { useAppStore } from '@/lib/store';
import { clsx } from 'clsx';
import { useState, useRef, useEffect } from 'react';
import { asistenteAPI } from '@/lib/api';
import { Send, Mic, Paperclip, Loader2 } from 'lucide-react';

export default function LexIAPage() {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hola, soy LexIA. ¿En qué puedo ayudarte con tu investigación legal hoy?' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', text: userMsg }]);
    setLoading(true);

    try {
      let fullResponse = '';
      setMessages(prev => [...prev, { role: 'assistant', text: '' }]);
      
      await asistenteAPI.chat(userMsg, messages, (chunk) => {
        fullResponse += chunk;
        setMessages(prev => {
          const last = prev[prev.length - 1];
          return [...prev.slice(0, -1), { ...last, text: fullResponse }];
        });
      });
    } catch (error: any) {
      alert('Error: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page active scroll-hide flex flex-col h-full" id="p3">
      <div className="tnav"><div className="tt">LexIA Asistente</div></div>
      
      <div className="flex-1 overflow-y-auto p-5 space-y-4" ref={scrollRef}>
        {messages.map((m, i) => (
          <div key={i} className={clsx('flex', m.role === 'user' ? 'justify-end' : 'justify-start')}>
            <div 
              className={clsx(
                'max-w-[80%] p-3 rounded-2xl text-[13px] leading-relaxed',
                m.role === 'user' ? 'bg-var-gold text-white rounded-br-none' : 'bg-var-sfc border border-var-br rounded-bl-none text-var-ink'
              )}
              style={{
                backgroundColor: m.role === 'user' ? 'var(--gold)' : 'var(--sfc)',
                color: m.role === 'user' ? '#fff' : 'var(--ink)',
                borderColor: 'var(--br)'
              }}
            >
              {m.text || (loading && i === messages.length - 1 && <Loader2 className="animate-spin" width={14} />)}
            </div>
          </div>
        ))}
      </div>

      <div className="p-4 bg-var-sfc border-t border-var-br mb-20" style={{ backgroundColor: 'var(--sfc)', borderColor: 'var(--br)' }}>
        <div className="flex items-center gap-2 bg-var-bg p-2 rounded-full border border-var-br" style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--br)' }}>
          <button className="p-2 text-var-lt"><Paperclip width={18} height={18} /></button>
          <input 
            className="flex-1 bg-transparent border-none outline-none text-[13px] text-var-ink" 
            placeholder="Escribe tu consulta legal..."
            style={{ color: 'var(--ink)' }}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
          />
          <button className="p-2 text-var-gold"><Mic width={18} height={18} /></button>
          <button 
            className="p-2 bg-var-gold rounded-full text-white" 
            style={{ backgroundColor: 'var(--gold)' }}
            onClick={handleSend}
            disabled={loading}
          >
            {loading ? <Loader2 className="animate-spin" width={16} /> : <Send width={16} height={16} />}
          </button>
        </div>
      </div>
    </div>
  );
}
