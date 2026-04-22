from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import redis
import os

app = FastAPI(title="ToolStock Watchdog - Sistema de Alertas")

# --- CONFIGURACIÓN DE CORS ---
# Esto permite que tu Frontend (puerto 80) lea a este microservicio (puerto 8003)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CONEXIÓN A REDIS ---
REDIS_URL = os.getenv("REDIS_URL", "redis://db-watchdog:6379")
try:
    cache = redis.from_url(REDIS_URL, decode_responses=True)
except Exception as e:
    print(f"Error conectando a Redis: {e}")

@app.get("/")
def inicio():
    return {"status": "Vigilante Online", "servicio": "ms-watchdog"}

# --- RUTA DE ALERTAS (La que te daba 404) ---
@app.get("/alertas")
def listar_alertas():
    """
    Este endpoint busca herramientas con stock crítico.
    Por ahora devolvemos datos de prueba para que veas el Frontend funcionando.
    """
    # Datos de ejemplo simulando que vienen de Redis o la DB
    alertas_criticas = [
        {
            "herramienta_id": 101,
            "nombre": "Taladro Percutor Bosch",
            "cantidad": 2,
            "minimo": 5
        },
        {
            "herramienta_id": 105,
            "nombre": "Esmeriladora DeWalt",
            "cantidad": 1,
            "minimo": 3
        }
    ]
    return alertas_criticas

@app.get("/check-redis")
def probar_redis():
    try:
        cache.set("estado", "funcionando")
        valor = cache.get("estado")
        return {"redis": valor}
    except Exception as e:
        return {"error": str(e)}