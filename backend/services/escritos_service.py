"""
Servicio de escritos jurídicos — LexIA Ecuador
Genera escritos de nivel I-IV usando Claude con legislación ecuatoriana
"""
import anthropic, os
from typing import AsyncIterator

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SISTEMA_LEGAL = """Eres LexIA, el asistente legal especializado en derecho ecuatoriano.
Tienes cargada toda la legislación vigente:
- CRE 2008 (444 arts.) — Constitución de la República
- COIP 2014/2024 (730 arts.) — Código Orgánico Integral Penal  
- COGEP 2015 (347 arts.) — Código Orgánico General de Procesos
- CC — Código Civil (2,424 arts.)
- CT — Código de Trabajo (643 arts.)
- LORTI — Ley Org. Régimen Tributario (101 arts.)
- LOSEP — Ley Org. Servicio Público (149 arts.)
- COPCI — Código Org. Producción y Comercio (307 arts.)
- COOTAD — Código Org. Territorial (599 arts.)
- LOSNCP — Ley Org. Contratación Pública (148 arts.)
- CNJ — Jurisprudencia Corte Nacional (214 fallos)
- CCE — Sentencias Corte Constitucional (89 sentencias)

Siempre citas los artículos exactos con su numeración correcta.
Redactas en español jurídico ecuatoriano formal.
Los campos que el abogado debe completar los marcas como [CAMPO].
"""

NIVELES = {
    1: {
        "nombre": "Estándar",
        "modelo": "claude-haiku-4-5-20251001",
        "instruccion": """Redacta un escrito jurídico básico con:
- Encabezado al juzgado
- Narración numerada de hechos
- Fundamentos de derecho (2-3 artículos)
- Petición concreta
Usa formato estándar ecuatoriano. Conciso y directo."""
    },
    2: {
        "nombre": "Profesional",
        "modelo": "claude-sonnet-4-20250514",
        "instruccion": """Redacta un escrito jurídico profesional con:
- Encabezado formal completo con cuantía
- Datos procesales completos
- Antecedentes de hecho numerados y detallados
- Fundamentos de derecho con 4-6 artículos citados exactamente
- Liquidación provisional si aplica
- Petición formal clara
Cita jurisprudencia CNJ relevante cuando aplique."""
    },
    3: {
        "nombre": "Litigación Avanzada", 
        "modelo": "claude-sonnet-4-20250514",
        "instruccion": """Redacta un escrito de litigación avanzada con:
CAP. I — Legitimación activa y pasiva con fundamento legal
CAP. II — Competencia y procedimiento aplicable
CAP. III — Teoría del caso desarrollada
CAP. IV — Fundamentos de derecho con 6-10 artículos y jurisprudencia CNJ/CCE
CAP. V — Liquidación detallada si aplica
CAP. VI — Pretensión con costas y honorarios
Cita fallos CNJ y sentencias CCE específicas. Máxima profundidad jurídica."""
    },
    4: {
        "nombre": "Litis Plena",
        "modelo": "claude-opus-4-20250514",
        "instruccion": """Redacta el escrito de LITIS PLENA más completo posible con:
CAP. I — Marco jurídico constitucional e internacional (CADH, PIDCP, Convenios OIT)
CAP. II — Control de convencionalidad con jurisprudencia de la CIDH
CAP. III — Cronología detallada de hechos con prueba anunciada
CAP. IV — Fundamentos de derecho exhaustivos (10+ artículos, todos los niveles normativos)
CAP. V — Doctrina relevante citada (autores ecuatorianos y latinoamericanos)
CAP. VI — Jurisprudencia vinculante CNJ y CCE con número de fallo
CAP. VII — Liquidación actuarial completa con todos los componentes
CAP. VIII — Anuncio de prueba conforme Art. 142 n.7 COGEP (documental, testimonial, pericial, exhibición)
CAP. IX — Petición ejecutoriada con todos los accesorios legales
Este es el escrito más completo del sistema. Máxima profundidad y detalle."""
    }
}

async def generar_escrito(
    nivel: int,
    tipo: str,
    materia: str,
    actor: str,
    demandado: str,
    juzgado: str,
    hechos: str,
    pretension: str,
    datos_extra: dict = None
) -> AsyncIterator[str]:
    """Genera un escrito jurídico de manera streaming."""
    
    cfg = NIVELES.get(nivel, NIVELES[2])
    
    prompt = f"""
{cfg['instruccion']}

DATOS DEL CASO:
- Tipo de escrito: {tipo}
- Materia: {materia}
- Actor/Solicitante: {actor}
- Demandado/Requerido: {demandado}
- Juzgado: {juzgado}
- Hechos: {hechos}
- Pretensión: {pretension}
{f"- Datos adicionales: {datos_extra}" if datos_extra else ""}

Genera el escrito completo en formato jurídico ecuatoriano.
Los campos que el abogado debe completar márcalos como [DESCRIPCIÓN DEL CAMPO].
NO incluyas notas ni explicaciones fuera del escrito.
"""

    with client.messages.stream(
        model=cfg["modelo"],
        max_tokens=4000,
        system=SISTEMA_LEGAL,
        messages=[{"role": "user", "content": prompt}]
    ) as stream:
        for text in stream.text_stream:
            yield text


async def analizar_caso(descripcion: str, materia: str) -> str:
    """Analiza un caso y sugiere la estrategia óptima."""
    
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=SISTEMA_LEGAL,
        messages=[{
            "role": "user",
            "content": f"""Analiza este caso legal ecuatoriano y proporciona:
1. Fortalezas de la posición
2. Debilidades y riesgos procesales
3. Artículos legales aplicables (exactos)
4. Fallos CNJ o sentencias CCE relevantes
5. Estrategia procesal recomendada
6. Probabilidad de éxito estimada (%)
7. Próximos pasos urgentes con plazos

MATERIA: {materia}
DESCRIPCIÓN: {descripcion}

Responde en JSON estructurado."""
        }]
    )
    return msg.content[0].text


async def calcular_liquidacion(
    tipo: str,
    fecha_ingreso: str,
    fecha_salida: str,
    remuneracion: float,
    datos_extra: dict = None
) -> dict:
    """Calcula liquidación laboral completa."""
    
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1500,
        system=SISTEMA_LEGAL,
        messages=[{
            "role": "user",
            "content": f"""Calcula la liquidación laboral ecuatoriana completa.
Tipo de terminación: {tipo}
Fecha de ingreso: {fecha_ingreso}
Fecha de salida: {fecha_salida}
Última remuneración mensual: ${remuneracion}
{f"Datos adicionales: {datos_extra}" if datos_extra else ""}

Calcula y retorna en JSON:
- años_servicio, meses_dias
- indemnizacion_art188 (si aplica)
- desahucio_art185
- decimotercer_proporcional
- decimocuarto_proporcional  
- vacaciones_proporcionales_art69
- fondos_reserva (si aplica)
- intereses_bce_estimados
- total_liquidacion
- articulos_aplicados
Todos los valores en USD con 2 decimales."""
        }]
    )
    
    import json
    text = msg.content[0].text
    try:
        start = text.find('{')
        end = text.rfind('}') + 1
        return json.loads(text[start:end])
    except:
        return {"error": "No se pudo calcular", "raw": text}
