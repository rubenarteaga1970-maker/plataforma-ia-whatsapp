import os
import requests
from fastapi import FastAPI, Request, HTTPException, status
from sqlalchemy import create_engine, Column, String, Integer, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Configuración de Base de Datos PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL")

# Manejo de compatibilidad de la URL para SQLAlchemy
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL) if DATABASE_URL else None
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) if engine else None
Base = declarative_base()

# Modelo de la tabla de Clientes (Tenants)
class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    phone_number_id = Column(String, unique=True, index=True)
    whatsapp_token = Column(String)
    system_prompt = Column(Text, default="Eres un asistente virtual servicial y profesional.")

# Crear las tablas al iniciar
if engine:
    Base.metadata.create_all(bind=engine)

# 2. Inicialización de la App
app = FastAPI(title="Plataforma Multi-tenant WhatsApp IA")

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "mi_token_secreto_123")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

@app.get("/")
def home():
    return {"status": "online", "database": "connected" if engine else "disconnected"}

# 3. Webhook Verificación
@app.get("/webhook/whatsapp")
async def verify_webhook(request: Request):
    params = request.query_params
    if params.get("hub.mode") == "subscribe" and params.get("hub.verify_token") == VERIFY_TOKEN:
        return int(params.get("hub.challenge"))
    raise HTTPException(status_code=403, detail="Token de verificación inválido")

# 4. Recepción y Procesamiento de Mensajes
@app.post("/webhook/whatsapp")
async def receive_whatsapp_message(request: Request):
    data = await request.json()
    
    try:
        entry = data["entry"][0]["changes"][0]["value"]
        messages = entry.get("messages")
        
        if messages:
            phone_number_id = entry["metadata"]["phone_number_id"]
            user_phone = messages[0]["from"]
            user_message = messages[0]["text"]["body"]
            
            print(f"📩 Mensaje recibido de {user_phone}: {user_message}")

            # Generar respuesta dinámica o básica por defecto
            ai_reply = f"¡Hola! He recibido tu mensaje: '{user_message}'. Mi sistema de IA está listo para ayudarte."

            # Enviar respuesta de vuelta a Meta Cloud API
            whatsapp_token = os.getenv("WHATSAPP_TOKEN")  # Token temporal o permanente
            if whatsapp_token:
                send_whatsapp_message(phone_number_id, whatsapp_token, user_phone, ai_reply)

    except Exception as e:
        print(f"Error procesando mensaje: {e}")

    return {"status": "received"}

def send_whatsapp_message(phone_number_id, token, recipient, text):
    url = f"https://graph.facebook.com/v19.0/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": recipient,
        "type": "text",
        "text": {"body": text}
    }
    response = requests.post(url, json=payload, headers=headers)
    print(f"📤 Respuesta enviada a WhatsApp: {response.status_code}")
