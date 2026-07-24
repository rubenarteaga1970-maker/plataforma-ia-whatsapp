import os
from fastapi import FastAPI, Request, HTTPException, status

app = FastAPI(
    title="Plataforma Multi-tenant de Agentes de IA",
    version="1.0.0"
)

# Token de verificación que inventes (debes poner el mismo en la consola de Meta)
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "mi_token_secreto_123")

@app.get("/")
def home():
    return {"status": "online", "message": "Servidor de IA para WhatsApp activo"}

# 1. Endpoint para verificación del Webhook de Meta
@app.get("/webhook/whatsapp")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return int(challenge)
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN, 
        detail="Token de verificación incorrecto"
    )

# 2. Endpoint que recibirá las conversaciones entrantes
@app.post("/webhook/whatsapp")
async def receive_whatsapp_message(request: Request):
    data = await request.json()
    print("Mensaje entrante de WhatsApp:", data)
    
    # Responder 200 OK de inmediato a Meta
    return {"status": "received"}