"""
Stripe Service — LexIA Ecuador
Suscripciones, upgrades, referidos, facturación
"""
import stripe, os, json
from datetime import datetime

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

PLANES_STRIPE = {
    "basico":      {"mensual": "price_basico_mensual",   "anual": "price_basico_anual",   "usd": 9.99,  "usd_anual": 95.88},
    "profesional": {"mensual": "price_prof_mensual",     "anual": "price_prof_anual",     "usd": 19.99, "usd_anual": 191.88},
    "despacho":    {"mensual": "price_despacho_mensual", "anual": "price_despacho_anual", "usd": 39.99, "usd_anual": 383.88},
}


async def crear_checkout_session(
    uid: str,
    email: str,
    plan: str,
    periodo: str = "mensual",
    codigo_referido: str = None
) -> dict:
    """Crea una sesión de checkout de Stripe."""
    
    plan_config = PLANES_STRIPE.get(plan)
    if not plan_config:
        raise ValueError(f"Plan no válido: {plan}")
    
    price_id = plan_config[periodo]
    
    # Aplicar descuento si hay código de referido válido
    descuentos = []
    if codigo_referido:
        try:
            coupon = stripe.Coupon.retrieve(f"ref_{codigo_referido}")
            descuentos = [{"coupon": coupon.id}]
        except:
            pass
    
    session = stripe.checkout.Session.create(
        customer_email=email,
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        discounts=descuentos if descuentos else None,
        success_url=f"{os.getenv('APP_URL', 'https://lexia.ec')}/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{os.getenv('APP_URL', 'https://lexia.ec')}/planes",
        metadata={
            "uid": uid,
            "plan": plan,
            "periodo": periodo,
            "codigo_referido": codigo_referido or ""
        },
        subscription_data={
            "trial_period_days": 30 if plan == "basico" else 14,
            "metadata": {"uid": uid, "plan": plan}
        }
    )
    
    return {"url": session.url, "session_id": session.id}


async def manejar_webhook(payload: bytes, sig_header: str) -> dict:
    """Maneja webhooks de Stripe."""
    
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
    
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except Exception as e:
        raise ValueError(f"Webhook inválido: {e}")
    
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        uid = session["metadata"].get("uid")
        plan = session["metadata"].get("plan")
        codigo_referido = session["metadata"].get("codigo_referido")
        
        # Actualizar plan en Firebase
        resultado = {
            "accion": "activar_plan",
            "uid": uid,
            "plan": plan,
            "subscription_id": session.get("subscription")
        }
        
        # Procesar referido
        if codigo_referido:
            resultado["procesar_referido"] = codigo_referido
        
        return resultado
    
    elif event["type"] == "customer.subscription.deleted":
        sub = event["data"]["object"]
        return {
            "accion": "cancelar_plan",
            "subscription_id": sub["id"],
            "uid": sub["metadata"].get("uid")
        }
    
    elif event["type"] == "invoice.payment_failed":
        invoice = event["data"]["object"]
        return {
            "accion": "pago_fallido",
            "uid": invoice["subscription_details"]["metadata"].get("uid"),
            "intentos": invoice.get("attempt_count", 1)
        }
    
    return {"accion": "ignorado", "tipo": event["type"]}


async def crear_portal_cliente(customer_id: str) -> str:
    """Crea URL del portal de cliente de Stripe."""
    session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=f"{os.getenv('APP_URL', 'https://lexia.ec')}/perfil"
    )
    return session.url


async def generar_codigo_referido(uid: str, db) -> str:
    """Genera o recupera el código de referido del usuario."""
    
    doc = db.collection("referidos").document(uid).get()
    if doc.exists:
        return doc.to_dict().get("codigo")
    
    import random, string
    codigo = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    db.collection("referidos").document(uid).set({
        "uid": uid,
        "codigo": codigo,
        "referidos": [],
        "creditos_ganados": 0,
        "creado_en": datetime.now().isoformat()
    })
    
    # Crear cupón en Stripe
    try:
        stripe.Coupon.create(
            id=f"ref_{codigo}",
            percent_off=100,
            duration="once",
            name=f"Primer mes gratis (referido {codigo})"
        )
    except:
        pass
    
    return codigo


async def procesar_referido_exitoso(codigo: str, nuevo_uid: str, db):
    """Cuando alguien usa un código de referido y paga, dar crédito al referidor."""
    
    docs = db.collection("referidos").where("codigo", "==", codigo).limit(1).get()
    if not docs:
        return
    
    referidor_doc = docs[0]
    referidor_uid = referidor_doc.id
    
    # Actualizar registro del referidor
    db.collection("referidos").document(referidor_uid).update({
        "referidos": referidor_doc.to_dict().get("referidos", []) + [nuevo_uid],
        "creditos_ganados": referidor_doc.to_dict().get("creditos_ganados", 0) + 1
    })
    
    # Aplicar crédito de 1 mes al referidor
    referidor_data = db.collection("usuarios").document(referidor_uid).get().to_dict() or {}
    customer_id = referidor_data.get("stripe_customer_id")
    
    if customer_id:
        try:
            plan_actual = referidor_data.get("plan", "basico")
            monto_credito = int(PLANES_STRIPE.get(plan_actual, {}).get("usd", 9.99) * 100)
            stripe.CustomerBalanceTransaction.create(
                customer_id,
                amount=-monto_credito,
                currency="usd",
                description=f"Crédito por referido exitoso: {codigo}"
            )
        except:
            pass
