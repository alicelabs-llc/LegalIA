"""
LegalIA — Backend FastAPI
Suite Legal de Inteligencia Artificial para el Derecho Ecuatoriano
AliceLabs LLC — contact@alicelabs.site
"""
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import os, json
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="LegalIA API — AliceLabs Legal Engine",
    description="Motor de Inteligencia Artificial Legal especializado en Derecho Ecuatoriano (Enjambre de 6 Agentes, Escritos I-IV, OCR y Jurisprudencia)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Importar routers
from api.routes_escritos import router as escritos_router
from api.routes_asistente import router as asistente_router
from api.routes_enjambre import router as enjambre_router
from api.routes_casos import router as casos_router
from api.routes_ocr import router as ocr_router
from api.routes_leyes import router as leyes_router
from api.routes_notificaciones import router as notif_router
from api.routes_stripe import router as stripe_router
from api.routes_referidos import router as referidos_router
from api.routes_calendario import router as calendario_router

app.include_router(escritos_router, prefix="/api/escritos", tags=["Escritos"])
app.include_router(asistente_router, prefix="/api/asistente", tags=["Asistente IA"])
app.include_router(enjambre_router, prefix="/api/enjambre", tags=["Enjambre"])
app.include_router(casos_router, prefix="/api/casos", tags=["Casos"])
app.include_router(ocr_router, prefix="/api/ocr", tags=["OCR"])
app.include_router(leyes_router, prefix="/api/leyes", tags=["Legislación"])
app.include_router(notif_router, prefix="/api/notificaciones", tags=["Notificaciones"])
app.include_router(stripe_router, prefix="/api/stripe", tags=["Pagos"])
app.include_router(referidos_router, prefix="/api/referidos", tags=["Referidos"])
app.include_router(calendario_router, prefix="/api/calendario", tags=["Calendario"])

@app.get("/health")
async def health():
    return {"status": "ok", "version": "3.1.0", "app": "LexIA Ecuador"}

@app.get("/")
async def root():
    return {"app": "LexIA Ecuador", "docs": "/docs"}
