"""
Routers LexIA Ecuador — FastAPI
Todos los endpoints de la API
"""
from fastapi import APIRouter, HTTPException, Header, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
import json

# ═══════════════════════════════════════════
# MODELOS PYDANTIC
# ═══════════════════════════════════════════

class EscritoRequest(BaseModel):
    nivel: int = 2
    tipo: str
    materia: str = "Laboral"
    actor: str
    demandado: str
    juzgado: str
    hechos: str
    pretension: str
    datos_extra: Optional[dict] = None

class ChatMessage(BaseModel):
    mensaje: str
    historial: List[dict] = []
    contexto_casos: Optional[List[dict]] = None

class EnjambreRequest(BaseModel):
    caso: str
    materia: str = "Civil"

class OCRRequest(BaseModel):
    imagen_base64: str
    mime_type: str = "image/jpeg"

class NotaRequest(BaseModel):
    texto: str

class LiquidacionRequest(BaseModel):
    tipo: str = "despido_intempestivo"
    fecha_ingreso: str
    fecha_salida: str
    remuneracion: float
    datos_extra: Optional[dict] = None

class ExportRequest(BaseModel):
    texto: str
    formato: str = "DOCX"
    titulo: str = "Escrito"
    caso_id: Optional[str] = None

class PrediccionRequest(BaseModel):
    descripcion: str
    materia: str
    pretension: str

class BusquedaLeyRequest(BaseModel):
    query: str

class CheckoutRequest(BaseModel):
    plan: str
    periodo: str = "mensual"
    email: str
    codigo_referido: Optional[str] = None

class CasoCreate(BaseModel):
    nombre: str
    materia: str
    descripcion: str
    actor: Optional[str] = None
    demandado: Optional[str] = None
    juzgado: Optional[str] = None

class CalendarioEvent(BaseModel):
    titulo: str
    fecha: str
    hora: str
    tipo: str = "audiencia"
    caso_id: Optional[str] = None
    descripcion: Optional[str] = None


# ═══════════════════════════════════════════
# HELPER: obtener UID del token
# ═══════════════════════════════════════════

async def get_uid(authorization: str = None) -> str:
    if not authorization:
        return "demo_user"  # En prod: raise HTTPException(401)
    try:
        from core.firebase_service import verify_token
        claims = await verify_token(authorization)
        return claims["uid"]
    except:
        return "demo_user"

async def get_plan(uid: str) -> str:
    try:
        from core.firebase_service import get_user_plan
        return await get_user_plan(uid)
    except:
        return "profesional"

def get_db():
    try:
        from core.firebase_service import get_db as _get_db
        return _get_db()
    except:
        return None


# ═══════════════════════════════════════════
# ROUTER: ESCRITOS
# ═══════════════════════════════════════════
router = APIRouter()

# Se importa en main.py como routes_escritos
from fastapi import APIRouter as _AR

router_escritos = _AR()

@router_escritos.post("/generar")
async def generar_escrito(req: EscritoRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    plan = await get_plan(uid)
    
    from services.escritos_service import generar_escrito as _gen
    
    async def stream():
        async for chunk in _gen(
            nivel=req.nivel, tipo=req.tipo, materia=req.materia,
            actor=req.actor, demandado=req.demandado, juzgado=req.juzgado,
            hechos=req.hechos, pretension=req.pretension, datos_extra=req.datos_extra
        ):
            yield f"data: {json.dumps({'texto': chunk})}\n\n"
        yield "data: [DONE]\n\n"
    
    return StreamingResponse(stream(), media_type="text/event-stream")


@router_escritos.post("/exportar")
async def exportar_escrito(req: ExportRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    plan = await get_plan(uid)
    
    from services.export_service import exportar_escrito as _exp
    resultado = await _exp(
        texto=req.texto, formato=req.formato, titulo=req.titulo,
        uid=uid, plan=plan, caso_id=req.caso_id
    )
    return resultado


@router_escritos.post("/liquidacion")
async def calcular_liquidacion(req: LiquidacionRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    from services.escritos_service import calcular_liquidacion as _calc
    return await _calc(
        tipo=req.tipo, fecha_ingreso=req.fecha_ingreso,
        fecha_salida=req.fecha_salida, remuneracion=req.remuneracion,
        datos_extra=req.datos_extra
    )


@router_escritos.post("/analizar")
async def analizar_caso(req: EnjambreRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    from services.escritos_service import analizar_caso as _analizar
    return {"analisis": await _analizar(req.caso, req.materia)}


# ═══════════════════════════════════════════
# ROUTER: ASISTENTE
# ═══════════════════════════════════════════
router_asistente = _AR()

@router_asistente.post("/chat")
async def chat(req: ChatMessage, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    plan = await get_plan(uid)
    
    from services.asistente_service import chat_asistente
    
    async def stream():
        async for chunk in chat_asistente(
            mensaje=req.mensaje, historial=req.historial,
            uid=uid, plan=plan, contexto_casos=req.contexto_casos
        ):
            yield f"data: {json.dumps({'texto': chunk})}\n\n"
        yield "data: [DONE]\n\n"
    
    return StreamingResponse(stream(), media_type="text/event-stream")


@router_asistente.post("/nota")
async def crear_nota(req: NotaRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    from services.asistente_service import procesar_nota
    return await procesar_nota(req.texto, uid, db)


@router_asistente.post("/predecir")
async def predecir(req: PrediccionRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    from services.asistente_service import predecir_resultado
    return await predecir_resultado(req.descripcion, req.materia, req.pretension)


@router_asistente.post("/buscar")
async def buscar_legislacion(req: BusquedaLeyRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    from services.asistente_service import buscar_legislacion as _buscar
    return await _buscar(req.query)


@router_asistente.get("/notas")
async def listar_notas(authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if not db:
        return {"notas": []}
    notas = db.collection("notas").where("uid", "==", uid).where("completada", "==", False)\
              .order_by("creado_en", direction="DESCENDING").limit(20).get()
    return {"notas": [{"id": n.id, **n.to_dict()} for n in notas]}


# ═══════════════════════════════════════════
# ROUTER: ENJAMBRE
# ═══════════════════════════════════════════
router_enjambre = _AR()

@router_enjambre.post("/analizar")
async def enjambre_analizar(req: EnjambreRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    from services.enjambre_service import ejecutar_enjambre
    return await ejecutar_enjambre(req.caso, req.materia)


# ═══════════════════════════════════════════
# ROUTER: CASOS
# ═══════════════════════════════════════════
router_casos = _AR()

@router_casos.get("/")
async def listar_casos(authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if not db:
        return {"casos": []}
    casos = db.collection("casos").where("uid", "==", uid)\
              .order_by("actualizado_en", direction="DESCENDING").limit(50).get()
    return {"casos": [{"id": c.id, **c.to_dict()} for c in casos]}


@router_casos.post("/")
async def crear_caso(req: CasoCreate, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    from datetime import datetime
    caso_data = {
        "uid": uid, "nombre": req.nombre, "materia": req.materia,
        "descripcion": req.descripcion, "actor": req.actor,
        "demandado": req.demandado, "juzgado": req.juzgado,
        "estado": "activo", "riesgo": "medio",
        "creado_en": datetime.now().isoformat(),
        "actualizado_en": datetime.now().isoformat()
    }
    if db:
        _, doc_ref = db.collection("casos").add(caso_data)
        return {"id": doc_ref.id, **caso_data}
    return {"id": "demo", **caso_data}


@router_casos.get("/{caso_id}")
async def obtener_caso(caso_id: str, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if not db:
        raise HTTPException(404, "Caso no encontrado")
    doc = db.collection("casos").document(caso_id).get()
    if not doc.exists:
        raise HTTPException(404, "Caso no encontrado")
    data = doc.to_dict()
    if data.get("uid") != uid:
        raise HTTPException(403, "Sin acceso")
    return {"id": doc.id, **data}


# ═══════════════════════════════════════════
# ROUTER: OCR
# ═══════════════════════════════════════════
router_ocr = _AR()

@router_ocr.post("/imagen")
async def ocr_imagen(req: OCRRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    plan = await get_plan(uid)
    from core.firebase_service import plan_permite
    if not plan_permite(plan, "ocr"):
        raise HTTPException(403, "OCR no disponible en tu plan")
    from services.ocr_service import extraer_texto_imagen
    return await extraer_texto_imagen(req.imagen_base64, req.mime_type)


# ═══════════════════════════════════════════
# ROUTER: LEYES
# ═══════════════════════════════════════════
router_leyes = _AR()

@router_leyes.get("/")
async def listar_leyes():
    from models.legislacion import LEGISLACION_METADATA
    return {"leyes": LEGISLACION_METADATA}

@router_leyes.get("/{sigla}")
async def obtener_ley(sigla: str):
    from models.legislacion import LEGISLACION_COMPLETA
    ley = LEGISLACION_COMPLETA.get(sigla.upper())
    if not ley:
        raise HTTPException(404, f"Ley {sigla} no encontrada")
    return ley

@router_leyes.get("/{sigla}/art/{numero}")
async def obtener_articulo(sigla: str, numero: str):
    from models.legislacion import LEGISLACION_COMPLETA
    ley = LEGISLACION_COMPLETA.get(sigla.upper())
    if not ley:
        raise HTTPException(404, f"Ley {sigla} no encontrada")
    art = next((a for a in ley["articulos"] if a["n"] == numero), None)
    if not art:
        raise HTTPException(404, f"Art. {numero} no encontrado")
    return {"sigla": sigla, "articulo": art}


# ═══════════════════════════════════════════
# ROUTER: NOTIFICACIONES
# ═══════════════════════════════════════════
router_notificaciones = _AR()

@router_notificaciones.post("/token")
async def registrar_token(data: dict, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if db:
        db.collection("tokens_fcm").document(uid).set({
            "token": data.get("token"),
            "plataforma": data.get("plataforma", "web"),
            "actualizado_en": __import__('datetime').datetime.now().isoformat()
        })
    return {"status": "ok"}


# ═══════════════════════════════════════════
# ROUTER: STRIPE
# ═══════════════════════════════════════════
router_stripe = _AR()

@router_stripe.post("/checkout")
async def checkout(req: CheckoutRequest, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    from services.stripe_service import crear_checkout_session
    return await crear_checkout_session(uid, req.email, req.plan, req.periodo, req.codigo_referido)

@router_stripe.post("/webhook")
async def webhook(request: Request):
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    from services.stripe_service import manejar_webhook
    resultado = await manejar_webhook(payload, sig)
    
    # Ejecutar la acción del webhook
    db = get_db()
    if resultado.get("accion") == "activar_plan" and db:
        db.collection("usuarios").document(resultado["uid"]).set({
            "plan": resultado["plan"],
            "subscription_id": resultado.get("subscription_id"),
            "actualizado_en": __import__('datetime').datetime.now().isoformat()
        }, merge=True)
        
        if resultado.get("procesar_referido") and db:
            from services.stripe_service import procesar_referido_exitoso
            await procesar_referido_exitoso(resultado["procesar_referido"], resultado["uid"], db)
    
    return {"status": "ok"}

@router_stripe.get("/portal")
async def portal(authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if not db:
        raise HTTPException(400, "No disponible")
    user_doc = db.collection("usuarios").document(uid).get()
    customer_id = user_doc.to_dict().get("stripe_customer_id") if user_doc.exists else None
    if not customer_id:
        raise HTTPException(400, "No tienes suscripción activa")
    from services.stripe_service import crear_portal_cliente
    url = await crear_portal_cliente(customer_id)
    return {"url": url}


# ═══════════════════════════════════════════
# ROUTER: REFERIDOS
# ═══════════════════════════════════════════
router_referidos = _AR()

@router_referidos.get("/codigo")
async def mi_codigo(authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    from services.stripe_service import generar_codigo_referido
    codigo = await generar_codigo_referido(uid, db)
    return {"codigo": codigo, "url": f"https://lexia.ec/registro?ref={codigo}"}

@router_referidos.get("/stats")
async def stats_referidos(authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if not db:
        return {"referidos": 0, "creditos": 0}
    doc = db.collection("referidos").document(uid).get()
    if not doc.exists:
        return {"referidos": 0, "creditos": 0, "codigo": None}
    data = doc.to_dict()
    return {
        "codigo": data.get("codigo"),
        "referidos": len(data.get("referidos", [])),
        "creditos_ganados": data.get("creditos_ganados", 0),
        "url": f"https://lexia.ec/registro?ref={data.get('codigo')}"
    }


# ═══════════════════════════════════════════
# ROUTER: CALENDARIO
# ═══════════════════════════════════════════
router_calendario = _AR()

@router_calendario.get("/eventos")
async def listar_eventos(authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    if not db:
        return {"eventos": []}
    eventos = db.collection("calendario").where("uid", "==", uid)\
                .order_by("fecha").limit(50).get()
    return {"eventos": [{"id": e.id, **e.to_dict()} for e in eventos]}

@router_calendario.post("/eventos")
async def crear_evento(req: CalendarioEvent, authorization: str = Header(None)):
    uid = await get_uid(authorization)
    db = get_db()
    from datetime import datetime
    evento_data = {
        "uid": uid, "titulo": req.titulo, "fecha": req.fecha,
        "hora": req.hora, "tipo": req.tipo, "caso_id": req.caso_id,
        "descripcion": req.descripcion,
        "creado_en": datetime.now().isoformat()
    }
    if db:
        _, doc_ref = db.collection("calendario").add(evento_data)
        return {"id": doc_ref.id, **evento_data}
    return {"id": "demo", **evento_data}
