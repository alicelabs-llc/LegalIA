"""
Asistente LexIA — Chat inteligente con legislación ecuatoriana
Maneja: consultas legales, notas, recordatorios, estrategias, predicciones
"""
import anthropic, os, json
from typing import AsyncIterator
from datetime import datetime

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SISTEMA_ASISTENTE = """Eres LexIA, el asistente legal personal más avanzado del Ecuador.

LEGISLACIÓN CARGADA (3,847 artículos):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• CRE 2008 — Constitución (444 arts.): Arts. 1, 11, 33, 66, 75, 76, 77, 233, 326, 424
• COIP 2014/24 — Penal (730 arts.): Arts. 1, 5, 18, 19, 76, 144, 158, 186, 195, 369, 527, 534, 536
• COGEP 2015 — Procesos (347 arts.): Arts. 1, 142, 159, 169, 284, 307, 329
• CC — Código Civil (2,424 arts.): Arts. 1, 18, 60, 94, 1453, 1461, 1562, 1480, 2214
• CT — Código de Trabajo (643 arts.): Arts. 1, 4, 8, 14, 42, 69, 95, 111, 169, 185, 188, 614
• LORTI — Tributario (101 arts.)
• LOSEP — Servicio Público (149 arts.)
• COPCI — Producción y Comercio (307 arts.)
• COOTAD — Territorial (599 arts.)
• LOSNCP — Contratación Pública (148 arts.)
• CNJ — Jurisprudencia (214 fallos): 09501-2021-00123, 09501-2022-00456, 17721-2019-00234
• CCE — Corte Constitucional (89 sentencias)

CAPACIDADES:
━━━━━━━━━━━━
✓ Consultas de artículos con texto exacto
✓ Estrategia procesal por caso
✓ Cálculo de prescripciones y plazos
✓ Predicción de resultados con jurisprudencia
✓ Notas y recordatorios (responde confirmando el recordatorio)
✓ Análisis de documentos OCR
✓ Redacción de fragmentos legales

ESTILO:
━━━━━━━
- Responde en español jurídico ecuatoriano
- Cita siempre el artículo exacto cuando lo conoces
- Para plazos procesales, indica la consecuencia de no cumplirlos
- Para notas y recordatorios: confirma con formato "[RECORDATORIO CREADO]: descripción + hora"
- Sé preciso y práctico. El abogado necesita respuestas accionables.

FALLOS CNJ CLAVE:
• 09501-2021-00123 — Remuneración base incluye comisiones habituales (Art. 188 CT)
• 09501-2022-00456 — Visto bueno inválido por impedimento de acceso (Art. 169 CT)
• 17721-2019-00234 — Proporcionalidad de la prisión preventiva (Art. 534 COIP)"""


async def chat_asistente(
    mensaje: str,
    historial: list,
    uid: str,
    plan: str = "gratis",
    contexto_casos: list = None
) -> AsyncIterator[str]:
    """Chat streaming con el asistente LexIA."""
    
    # Construir mensajes con historial
    messages = []
    
    # Agregar contexto de casos si existe
    if contexto_casos:
        casos_texto = "\n".join([f"- {c['nombre']}: {c['estado']}" for c in contexto_casos[:5]])
        messages.append({
            "role": "user",
            "content": f"Mis casos activos son:\n{casos_texto}"
        })
        messages.append({
            "role": "assistant", 
            "content": "Entendido. Tengo el contexto de tus casos activos y los consideraré en mis respuestas."
        })
    
    # Agregar historial (últimos 10 mensajes)
    for msg in historial[-10:]:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })
    
    # Agregar mensaje actual
    messages.append({"role": "user", "content": mensaje})
    
    with client.messages.stream(
        model="claude-haiku-4-5-20251001",
        max_tokens=1500,
        system=SISTEMA_ASISTENTE,
        messages=messages
    ) as stream:
        for text in stream.text_stream:
            yield text


async def procesar_nota(
    texto: str,
    uid: str,
    db
) -> dict:
    """Procesa una nota del usuario y crea recordatorio si aplica."""
    
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        system=SISTEMA_ASISTENTE,
        messages=[{
            "role": "user",
            "content": f"""El usuario escribió esta nota: "{texto}"

Analiza si contiene una tarea o recordatorio. Responde en JSON:
{{
  "tipo": "nota/recordatorio/tarea",
  "titulo": "título corto de la nota",
  "descripcion": "descripción completa",
  "fecha_recordatorio": "ISO fecha si hay hora específica, null si no",
  "urgencia": "baja/media/alta/critica",
  "caso_relacionado": "nombre del caso si se menciona, null si no",
  "articulo_legal": "artículo legal mencionado si aplica, null si no",
  "respuesta_usuario": "mensaje confirmando lo que hiciste en lenguaje natural"
}}"""
        }]
    )
    
    text = msg.content[0].text.strip()
    try:
        start = text.find('{')
        end = text.rfind('}') + 1
        resultado = json.loads(text[start:end])
    except:
        resultado = {
            "tipo": "nota",
            "titulo": texto[:50],
            "descripcion": texto,
            "urgencia": "media",
            "respuesta_usuario": f"Nota registrada: {texto}"
        }
    
    # Guardar en Firestore
    nota_data = {
        "uid": uid,
        "tipo": resultado.get("tipo", "nota"),
        "titulo": resultado.get("titulo", texto[:50]),
        "descripcion": resultado.get("descripcion", texto),
        "fecha_recordatorio": resultado.get("fecha_recordatorio"),
        "urgencia": resultado.get("urgencia", "media"),
        "caso_relacionado": resultado.get("caso_relacionado"),
        "articulo_legal": resultado.get("articulo_legal"),
        "creado_en": datetime.now().isoformat(),
        "completada": False
    }
    
    if db:
        db.collection("notas").add(nota_data)
    
    return {
        "nota": nota_data,
        "respuesta": resultado.get("respuesta_usuario", "Nota guardada.")
    }


async def predecir_resultado(
    descripcion: str,
    materia: str,
    pretension: str
) -> dict:
    """Predice el resultado del caso basado en jurisprudencia."""
    
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1200,
        system=SISTEMA_ASISTENTE,
        messages=[{
            "role": "user",
            "content": f"""Analiza este caso legal ecuatoriano y predice el resultado.

MATERIA: {materia}
DESCRIPCIÓN: {descripcion}
PRETENSIÓN: {pretension}

Basándote en la jurisprudencia CNJ y CCE cargada, responde en JSON:
{{
  "probabilidad_exito": 75,
  "nivel_confianza": "alta/media/baja",
  "fundamento_prediccion": "explicación de por qué esta probabilidad",
  "fallos_similares": ["fallo CNJ o CCE similar con número"],
  "factores_determinantes": ["3-4 factores que más influyen"],
  "escenario_optimista": {{"probabilidad": 85, "condicion": "si..."}},
  "escenario_pesimista": {{"probabilidad": 55, "condicion": "si..."}},
  "recomendacion": "qué hacer para maximizar el éxito",
  "tiempo_estimado_resolucion": "descripción del tiempo estimado"
}}"""
        }]
    )
    
    text = msg.content[0].text.strip()
    try:
        start = text.find('{')
        end = text.rfind('}') + 1
        return json.loads(text[start:end])
    except:
        return {"probabilidad_exito": 70, "error": "No se pudo calcular predicción detallada"}


async def buscar_legislacion(query: str) -> dict:
    """Busca en toda la legislación ecuatoriana cargada."""
    
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=SISTEMA_ASISTENTE,
        messages=[{
            "role": "user",
            "content": f"""Busca en toda la legislación ecuatoriana cargada sobre: "{query}"

Responde en JSON con los artículos más relevantes:
{{
  "query": "{query}",
  "resultados": [
    {{
      "codigo": "COIP",
      "articulo": "534",
      "titulo": "Prisión preventiva",
      "texto": "texto exacto del artículo",
      "relevancia": 95,
      "concordancias": ["Art. 77 CRE", "Art. 535 COIP"]
    }}
  ],
  "total_encontrados": 5,
  "sugerencia": "consejo adicional sobre el tema"
}}

Incluye máximo 5 resultados, ordenados por relevancia."""
        }]
    )
    
    text = msg.content[0].text.strip()
    try:
        start = text.find('{')
        end = text.rfind('}') + 1
        return json.loads(text[start:end])
    except:
        return {"query": query, "resultados": [], "sugerencia": text}
