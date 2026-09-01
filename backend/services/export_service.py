"""
Export Service — Genera DOCX, PDF, RTF, TXT
Para planes básico/profesional: descarga local
Para planes despacho+: Firebase Cloud Storage
"""
import os, io, tempfile
from datetime import datetime

async def exportar_escrito(
    texto: str,
    formato: str,
    titulo: str,
    uid: str,
    plan: str = "profesional",
    caso_id: str = None
) -> dict:
    """Exporta un escrito en el formato solicitado."""
    
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"LexIA_{titulo.replace(' ','_')[:30]}_{ts}"
    
    if formato == "DOCX":
        return await _generar_docx(texto, nombre_archivo, uid, plan, caso_id)
    elif formato == "PDF":
        return await _generar_pdf(texto, nombre_archivo, uid, plan, caso_id)
    elif formato == "RTF":
        return await _generar_rtf(texto, nombre_archivo, uid, plan, caso_id)
    elif formato == "TXT":
        return await _generar_txt(texto, nombre_archivo, uid, plan, caso_id)
    else:
        raise ValueError(f"Formato no soportado: {formato}")


async def _generar_docx(texto: str, nombre: str, uid: str, plan: str, caso_id: str) -> dict:
    """Genera archivo Word .docx"""
    try:
        from docx import Document
        from docx.shared import Pt, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        doc = Document()
        
        # Configurar márgenes
        for section in doc.sections:
            section.top_margin = Cm(2.5)
            section.bottom_margin = Cm(2.5)
            section.left_margin = Cm(3)
            section.right_margin = Cm(2.5)
        
        # Estilo base
        style = doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(12)
        
        # Procesar el texto
        lineas = texto.split('\n')
        for linea in lineas:
            linea = linea.strip()
            if not linea:
                doc.add_paragraph()
                continue
            
            if linea.startswith('##') or 'SEÑOR JUEZ' in linea or 'SEÑORA JUEZA' in linea:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(linea.replace('##', '').strip())
                run.bold = True
                run.font.size = Pt(12)
            elif linea.startswith('Cap.') or linea.startswith('I.') or linea.startswith('II.') or linea.startswith('III.'):
                p = doc.add_paragraph()
                run = p.add_run(linea)
                run.bold = True
                run.font.size = Pt(12)
            elif '[' in linea and ']' in linea:
                p = doc.add_paragraph(linea)
                for run in p.runs:
                    if '[' in run.text:
                        run.font.color.rgb = None  # gris sutil
            else:
                doc.add_paragraph(linea)
        
        # Guardar en memoria
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        contenido = buffer.getvalue()
        
        return await _entregar_archivo(
            contenido=contenido,
            nombre=f"{nombre}.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            uid=uid, plan=plan, caso_id=caso_id
        )
    except ImportError:
        # Fallback si python-docx no está instalado
        return await _generar_txt(texto, nombre, uid, plan, caso_id)


async def _generar_pdf(texto: str, nombre: str, uid: str, plan: str, caso_id: str) -> dict:
    """Genera PDF con reportlab"""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=2.5*cm, leftMargin=3*cm,
            topMargin=2.5*cm, bottomMargin=2.5*cm
        )
        
        styles = getSampleStyleSheet()
        style_normal = ParagraphStyle('Normal', parent=styles['Normal'],
            fontName='Times-Roman', fontSize=12, leading=18, spaceAfter=6)
        style_centro = ParagraphStyle('Centro', parent=style_normal,
            alignment=TA_CENTER, fontName='Times-Bold')
        style_titulo = ParagraphStyle('Titulo', parent=style_normal,
            fontName='Times-Bold', fontSize=12)
        
        story = []
        for linea in texto.split('\n'):
            linea = linea.strip()
            if not linea:
                story.append(Spacer(1, 0.3*cm))
                continue
            linea_safe = linea.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
            if 'SEÑOR JUEZ' in linea or 'SEÑORA JUEZA' in linea:
                story.append(Paragraph(f'<b>{linea_safe}</b>', style_centro))
            elif linea.startswith('Cap.') or (len(linea) < 60 and linea.isupper()):
                story.append(Paragraph(f'<b>{linea_safe}</b>', style_titulo))
            else:
                story.append(Paragraph(linea_safe, style_normal))
        
        doc.build(story)
        buffer.seek(0)
        
        return await _entregar_archivo(
            contenido=buffer.getvalue(),
            nombre=f"{nombre}.pdf",
            mime="application/pdf",
            uid=uid, plan=plan, caso_id=caso_id
        )
    except ImportError:
        return await _generar_txt(texto, nombre, uid, plan, caso_id)


async def _generar_rtf(texto: str, nombre: str, uid: str, plan: str, caso_id: str) -> dict:
    """Genera RTF básico compatible con LibreOffice y Word"""
    rtf = r'{\rtf1\ansi\ansicpg1252\deff0\deflang3082'
    rtf += r'{\fonttbl{\f0\froman\fcharset0 Times New Roman;}}'
    rtf += r'\viewkind4\uc1\pard\f0\fs24 '
    
    for linea in texto.split('\n'):
        linea_rtf = linea.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        rtf += linea_rtf + r'\par '
    
    rtf += '}'
    contenido = rtf.encode('latin-1', errors='replace')
    
    return await _entregar_archivo(
        contenido=contenido,
        nombre=f"{nombre}.rtf",
        mime="application/rtf",
        uid=uid, plan=plan, caso_id=caso_id
    )


async def _generar_txt(texto: str, nombre: str, uid: str, plan: str, caso_id: str) -> dict:
    contenido = texto.encode('utf-8')
    return await _entregar_archivo(
        contenido=contenido,
        nombre=f"{nombre}.txt",
        mime="text/plain",
        uid=uid, plan=plan, caso_id=caso_id
    )


async def _entregar_archivo(contenido: bytes, nombre: str, mime: str,
                             uid: str, plan: str, caso_id: str) -> dict:
    """Entrega el archivo: local para planes básicos, nube para despacho+"""
    
    planes_nube = ["despacho", "corporativo"]
    
    if plan in planes_nube:
        # Subir a Firebase Cloud Storage
        try:
            from firebase_admin import storage as fb_storage
            bucket = fb_storage.bucket()
            blob = bucket.blob(f"escritos/{uid}/{caso_id or 'general'}/{nombre}")
            blob.upload_from_string(contenido, content_type=mime)
            blob.make_public()
            return {
                "tipo": "nube",
                "url": blob.public_url,
                "nombre": nombre,
                "tamanio_bytes": len(contenido),
                "mime": mime
            }
        except Exception as e:
            pass  # Fallback a base64
    
    # Para planes locales: retornar base64
    import base64
    return {
        "tipo": "local",
        "contenido_base64": base64.b64encode(contenido).decode(),
        "nombre": nombre,
        "tamanio_bytes": len(contenido),
        "mime": mime
    }
