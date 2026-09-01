/**
 * LexIA Ecuador — API Client (V6 Restoration)
 * Conecta el frontend Next.js 14 con el backend FastAPI
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ─── Helper base ───────────────────────────────────────────────

async function apiFetch(path: string, options: RequestInit = {}) {
  const token = typeof window !== 'undefined' 
    ? localStorage.getItem('lexia_token') 
    : null;
  
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });
  
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || `Error ${res.status}`);
  }
  
  return res;
}

async function apiJSON<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await apiFetch(path, options);
  return res.json();
}


// ─── Streaming helper ──────────────────────────────────────────

export async function streamResponse(
  path: string,
  body: object,
  onChunk: (text: string) => void,
  onDone?: () => void
): Promise<void> {
  const res = await apiFetch(path, {
    method: 'POST',
    body: JSON.stringify(body),
  });
  
  if (!res.body) return;
  
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    
    const chunk = decoder.decode(value, { stream: true });
    buffer += chunk;
    
    const lines = buffer.split('\n');
    buffer = lines.pop() || ''; // Keep the incomplete line in the buffer

    for (const line of lines) {
      if (!line.trim() || !line.startsWith('data: ')) continue;
      
      const data = line.replace('data: ', '');
      if (data === '[DONE]') {
        onDone?.();
        return;
      }
      try {
        const parsed = JSON.parse(data);
        if (parsed.texto) onChunk(parsed.texto);
      } catch (e) {
        // Silently fail for malformed JSON chunks
      }
    }
  }
  
  onDone?.();
}


// ─── ESCRITOS ──────────────────────────────────────────────────

export const escritosAPI = {
  
  async generar(params: {
    nivel: number;
    tipo: string;
    materia: string;
    actor: string;
    demandado: string;
    juzgado: string;
    hechos: string;
    pretension: string;
  }, onChunk: (t: string) => void, onDone?: () => void) {
    return streamResponse('/api/escritos/generar', params, onChunk, onDone);
  },

  async exportar(params: {
    texto: string;
    formato: 'DOCX' | 'PDF' | 'RTF' | 'TXT';
    titulo: string;
    caso_id?: string;
  }) {
    return apiJSON<{
      tipo: 'local' | 'nube';
      contenido_base64?: string;
      url?: string;
      nombre: string;
      mime: string;
    }>('/api/escritos/exportar', { method: 'POST', body: JSON.stringify(params) });
  },
};


// ─── ASISTENTE ─────────────────────────────────────────────────

export const asistenteAPI = {
  
  async chat(mensaje: string, historial: any[], onChunk: (t: string) => void, onDone?: () => void) {
    return streamResponse('/api/asistente/chat', { mensaje, historial }, onChunk, onDone);
  },

  async buscarLeyes(query: string) {
    return apiJSON('/api/asistente/buscar', {
      method: 'POST', body: JSON.stringify({ query })
    });
  },
};


// ─── ENJAMBRE ──────────────────────────────────────────────────

export const enjambreAPI = {
  async analizar(caso: string, materia: string) {
    return apiJSON('/api/enjambre/analizar', {
      method: 'POST', body: JSON.stringify({ caso, materia })
    });
  },
};

// ─── Descarga local de archivos ────────────────────────────────

export function descargarArchivo(base64: string, nombre: string, mime: string) {
  const blob = new Blob([
    Uint8Array.from(atob(base64), c => c.charCodeAt(0))
  ], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = nombre;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
