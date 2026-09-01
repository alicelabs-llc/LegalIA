"""
Modo Enjambre — 6 agentes Claude en paralelo
Análisis multi-perspectiva de casos legales ecuatorianos
"""
import anthropic, asyncio, os, json
from typing import Optional

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SISTEMA = """Eres un especialista legal ecuatoriano experto en el sistema jurídico del Ecuador.
Tienes acceso a toda la legislación vigente: CRE, COIP, COGEP, CC, CT, LORTI y jurisprudencia CNJ/CCE.
Responde SIEMPRE en JSON válido según las instrucciones. Sin texto adicional."""

AGENTES = [
    {
        "id": "investigador",
        "nombre": "Investigador Legal",
        "emoji": "🔍",
        "modelo": "claude-haiku-4-5-20251001",
        "instruccion": """Actúa como INVESTIGADOR LEGAL. Analiza el caso e identifica:
{
  "articulos_aplicables": ["lista de artículos exactos con número"],
  "jurisprudencia_relevante": ["fallos CNJ y CCE aplicables con número"],
  "convenios_internacionales": ["si aplican"],
  "doctrina": ["autores y obras relevantes si aplica"],
  "precedentes": ["casos similares resueltos"]
}"""
    },
    {
        "id": "estratega",
        "nombre": "Estratega Procesal",
        "emoji": "♟️",
        "modelo": "claude-haiku-4-5-20251001",
        "instruccion": """Actúa como ESTRATEGA PROCESAL. Define la estrategia óptima:
{
  "estrategia_principal": "descripción clara",
  "teoria_del_caso": "narrativa del caso para el juez",
  "fortalezas": ["lista de fortalezas"],
  "via_procesal_recomendada": "procedimiento a seguir",
  "juez_o_tribunal_competente": "descripción",
  "medidas_cautelares": "si aplican y cuáles"
}"""
    },
    {
        "id": "redactor",
        "nombre": "Redactor de Escritos",
        "emoji": "✍️",
        "modelo": "claude-sonnet-4-20250514",
        "instruccion": """Actúa como REDACTOR de escritos jurídicos. Indica:
{
  "escritos_necesarios": [
    {"tipo": "nombre del escrito", "urgencia": "inmediata/esta semana/próximo mes", "plazo_dias": 10}
  ],
  "primer_escrito_sugerido": "descripción del escrito más urgente",
  "nivel_recomendado": 2,
  "clausulas_clave": ["elementos que no pueden faltar"]
}"""
    },
    {
        "id": "contraargumentador",
        "nombre": "Contraargumentador",
        "emoji": "🛡️",
        "modelo": "claude-haiku-4-5-20251001",
        "instruccion": """Actúa como CONTRAARGUMENTADOR. Identifica debilidades y riesgos:
{
  "debilidades": ["lista de puntos débiles de la posición"],
  "argumentos_contrarios": ["lo que dirá la parte contraria"],
  "riesgos_procesales": ["riesgos durante el proceso"],
  "como_neutralizar": ["cómo contrarrestar cada debilidad"],
  "escenario_pesimista": "qué puede salir mal"
}"""
    },
    {
        "id": "plazos",
        "nombre": "Especialista en Plazos",
        "emoji": "⏱️",
        "modelo": "claude-haiku-4-5-20251001",
        "instruccion": """Actúa como ESPECIALISTA EN PLAZOS. Calcula todos los términos procesales:
{
  "plazos_urgentes": [
    {"accion": "qué hacer", "plazo": "X días", "articulo": "Art. N del cuerpo legal", "consecuencia_si_vence": "qué pasa si no se hace"}
  ],
  "prescripcion": {"plazo": "tiempo", "articulo": "Art. N", "fecha_estimada": "cálculo"},
  "caducidad": {"aplica": true/false, "plazo": "si aplica"},
  "recomendacion": "acción más urgente hoy"
}"""
    },
    {
        "id": "riesgo",
        "nombre": "Evaluador de Riesgo",
        "emoji": "📊",
        "modelo": "claude-haiku-4-5-20251001",
        "instruccion": """Actúa como EVALUADOR DE RIESGO. Evalúa las probabilidades:
{
  "probabilidad_exito": 72,
  "nivel_riesgo": "bajo/medio/alto/muy alto",
  "factores_positivos": ["elementos que favorecen el éxito"],
  "factores_negativos": ["elementos que dificultan el éxito"],
  "costo_estimado_proceso": "descripción",
  "tiempo_estimado_resolucion": "descripción",
  "recomendacion_final": "proceder/negociar/mediar/desistir"
}"""
    }
]


async def ejecutar_agente(agente: dict, caso: str, materia: str) -> dict:
    """Ejecuta un agente individual de manera asíncrona."""
    loop = asyncio.get_event_loop()
    
    def llamar_claude():
        msg = client.messages.create(
            model=agente["modelo"],
            max_tokens=800,
            system=SISTEMA,
            messages=[{
                "role": "user",
                "content": f"""{agente['instruccion']}

MATERIA: {materia}
CASO: {caso}

Responde SOLO con el JSON indicado. Sin texto adicional."""
            }]
        )
        text = msg.content[0].text.strip()
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0:
                return json.loads(text[start:end])
        except:
            pass
        return {"raw": text, "error": "No se pudo parsear el JSON"}
    
    try:
        resultado = await loop.run_in_executor(None, llamar_claude)
        return {
            "agente_id": agente["id"],
            "nombre": agente["nombre"],
            "emoji": agente["emoji"],
            "status": "completado",
            "resultado": resultado
        }
    except Exception as e:
        return {
            "agente_id": agente["id"],
            "nombre": agente["nombre"],
            "emoji": agente["emoji"],
            "status": "error",
            "resultado": {"error": str(e)}
        }


async def ejecutar_enjambre(caso: str, materia: str) -> dict:
    """Ejecuta los 6 agentes en paralelo y sintetiza los resultados."""
    
    # Ejecutar todos los agentes en paralelo
    tareas = [ejecutar_agente(agente, caso, materia) for agente in AGENTES]
    resultados = await asyncio.gather(*tareas)
    
    # Sintetizar con Claude Sonnet
    resumen_agentes = json.dumps(resultados, ensure_ascii=False, indent=2)
    
    sintesis_msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        system=SISTEMA,
        messages=[{
            "role": "user",
            "content": f"""Sintetiza los análisis de 6 agentes especializados sobre este caso legal ecuatoriano.

MATERIA: {materia}
CASO: {caso}

ANÁLISIS DE LOS 6 AGENTES:
{resumen_agentes}

Genera una síntesis ejecutiva en JSON:
{{
  "resumen_ejecutivo": "párrafo de 2-3 oraciones con el veredicto global",
  "probabilidad_exito_final": 72,
  "nivel_riesgo": "medio",
  "accion_mas_urgente": "qué debe hacer el abogado HOY",
  "plazo_urgente": "en cuántos días y qué artículo",
  "proximos_pasos": [
    {{"paso": 1, "accion": "descripción", "plazo": "X días", "articulo": "Art. N"}},
    {{"paso": 2, "accion": "descripción", "plazo": "X días", "articulo": "Art. N"}},
    {{"paso": 3, "accion": "descripción", "plazo": "X días", "articulo": "Art. N"}},
    {{"paso": 4, "accion": "descripción", "plazo": "X días", "articulo": "Art. N"}}
  ],
  "escrito_sugerido": "tipo de escrito a generar",
  "nivel_escrito_sugerido": 2,
  "articulos_clave": ["los 3 artículos más importantes"],
  "fallo_cnj_relevante": "número y resumen si aplica"
}}"""
        }]
    )
    
    sintesis_text = sintesis_msg.content[0].text.strip()
    try:
        start = sintesis_text.find('{')
        end = sintesis_text.rfind('}') + 1
        sintesis = json.loads(sintesis_text[start:end])
    except:
        sintesis = {"resumen_ejecutivo": sintesis_text, "probabilidad_exito_final": 70}
    
    return {
        "caso": caso,
        "materia": materia,
        "agentes": resultados,
        "sintesis": sintesis,
        "total_agentes": len(AGENTES),
        "completados": sum(1 for r in resultados if r["status"] == "completado")
    }
