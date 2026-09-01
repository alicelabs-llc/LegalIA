"""Firebase Admin SDK — LexIA Ecuador"""
import firebase_admin
from firebase_admin import credentials, firestore, auth, storage
import os, json

_app = None
_db = None

def get_firebase():
    global _app, _db
    if _app is None:
        cred_json = os.getenv("FIREBASE_CREDENTIALS_JSON")
        if cred_json:
            cred = credentials.Certificate(json.loads(cred_json))
        else:
            cred = credentials.ApplicationDefault()
        _app = firebase_admin.initialize_app(cred, {
            "storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET", "lexia-ecuador.appspot.com")
        })
    if _db is None:
        _db = firestore.client()
    return _db

def get_db():
    return get_firebase()

async def verify_token(authorization: str = None) -> dict:
    """Verifica el token de Firebase Auth y retorna los claims del usuario."""
    if not authorization or not authorization.startswith("Bearer "):
        raise Exception("Token requerido")
    token = authorization.replace("Bearer ", "")
    try:
        decoded = auth.verify_id_token(token)
        return decoded
    except Exception as e:
        raise Exception(f"Token inválido: {e}")

async def get_user_plan(uid: str) -> str:
    """Obtiene el plan activo del usuario."""
    db = get_db()
    doc = db.collection("usuarios").document(uid).get()
    if doc.exists:
        return doc.to_dict().get("plan", "gratis")
    return "gratis"

PLANES = {
    "gratis":       {"escritos": 5,  "enjambres": 3,  "ocr": 10, "voz": False, "nube": False},
    "basico":       {"escritos": 30, "enjambres": 20, "ocr": -1, "voz": False, "nube": False},
    "profesional":  {"escritos": -1, "enjambres": -1, "ocr": -1, "voz": False, "nube": False},
    "despacho":     {"escritos": -1, "enjambres": -1, "ocr": -1, "voz": True,  "nube": True},
    "corporativo":  {"escritos": -1, "enjambres": -1, "ocr": -1, "voz": True,  "nube": True},
}

def plan_permite(plan: str, feature: str) -> bool:
    permisos = PLANES.get(plan, PLANES["gratis"])
    val = permisos.get(feature, 0)
    if isinstance(val, bool):
        return val
    return val == -1 or val > 0
