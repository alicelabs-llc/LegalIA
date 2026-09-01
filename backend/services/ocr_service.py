"""
OCR Service — Google Vision API
Extrae texto y entidades legales de documentos escaneados
"""
import anthropic, os, base64, json
from google.cloud import vision

client_anthropic = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def get_vision_client():
    return vision.ImageAnnotatorClient()

async def extraer_texto_imagen(imagen_base64: str, mime_type: str = "image/jpeg") -> dict:
    """Extrae texto de una imagen con Google Vision y analiza entidades legales."""
    
    # 1. OCR con Google Vision
    vision_client = get_vision_client()
    imagen_bytes = base64.b64decode(imagen_base64)
    image = vision.Image(content=imagen_bytes)
    response = vision_client.document_text_detection(image=image)
    texto_extraido = response.full_text_annotation.text if response.full_text_annotation else ""
    
    if not texto_extraido:
        return {"error": "No se pudo extraer texto de la imagen", "texto": ""}
    
    # 2. Análisis legal con Claude
    msg = client_anthropic.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": f"""Analiza este texto extraído de un documento legal ecuatoriano y extrae las entidades:

TEXTO EXTRAÍDO:
{texto_extraido}

Responde en JSON:
{{
  "tipo_documento": "contrato/sentencia/demanda/auto/notificacion/otro",
  "partes": {{
    "actores": ["nombres de los actores/demandantes"],
    "demandados": ["nombres de los demandados"],
    "juez": "nombre del juez si aparece",
    "abogados": ["nombres de abogados mencionados"]
  }},
  "fechas": ["todas las fechas encontradas en formato DD/MM/YYYY"],
  "numeros_causa": ["números de causa o expediente encontrados"],
  "articulos_citados": ["artículos legales mencionados"],
  "montos": ["montos en USD encontrados"],
  "plazos": ["plazos o términos procesales mencionados"],
  "juzgado": "nombre del juzgado si aparece",
  "resumen": "resumen ejecutivo del documento en 2-3 oraciones",
  "acciones_sugeridas": ["acciones procesales recomendadas basadas en el documento"]
}}"""
        }]
    )
    
    text = msg.content[0].text.strip()
    try:
        start = text.find('{')
        end = text.rfind('}') + 1
        entidades = json.loads(text[start:end])
    except:
        entidades = {"resumen": text}
    
    return {
        "texto_completo": texto_extraido,
        "entidades": entidades,
        "caracteres_extraidos": len(texto_extraido),
        "confianza": 0.95
    }


async def analizar_pdf_legal(pdf_base64: str) -> dict:
    """Analiza un PDF legal completo."""
    
    vision_client = get_vision_client()
    pdf_bytes = base64.b64decode(pdf_base64)
    
    input_config = vision.InputConfig(
        content=pdf_bytes,
        mime_type="application/pdf"
    )
    feature = vision.Feature(type_=vision.Feature.Type.DOCUMENT_TEXT_DETECTION)
    request = vision.AnnotateFileRequest(
        input_config=input_config,
        features=[feature]
    )
    
    operation = vision_client.async_batch_annotate_files(requests=[request])
    response = operation.result(timeout=120)
    
    texto_completo = ""
    for page_response in response.responses[0].responses:
        if page_response.full_text_annotation:
            texto_completo += page_response.full_text_annotation.text + "\n"
    
    return await extraer_texto_imagen(
        base64.b64encode(texto_completo.encode()).decode(),
        "text/plain"
    )
