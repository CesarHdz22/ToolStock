from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import redis
import os
import httpx  # <--- Instala esto: pip install httpx

app = FastAPI(title="ToolStock Watchdog - Dinámico")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CONFIGURACIÓN ---
REDIS_URL = os.getenv("REDIS_URL", "redis://db-watchdog:6379")
# URL interna de Docker para comunicarse con el otro microservicio
CATALOGO_URL = "http://ms-catalogo:8000/herramientas" 

cache = redis.from_url(REDIS_URL, decode_responses=True)

@app.get("/")
def inicio():
    return {"status": "Vigilante Online", "servicio": "ms-watchdog"}

@app.get("/alertas")
async def listar_alertas():
    """
    Busca en tiempo real herramientas con stock crítico (< 3 unidades).
    """
    async with httpx.AsyncClient() as client:
        try:
            # 1. Le pedimos la lista completa al microservicio de Catálogo
            respuesta = await client.get(CATALOGO_URL)
            herramientas = respuesta.json()

            # 2. Filtramos: solo las que tengan menos de 3 piezas
            alertas_reales = []
            for h in herramientas:
                if h["cantidad"] < 3:
                    alertas_reales.append({
                        "herramienta_id": h.get("id"),
                        "nombre": h["nombre"],
                        "cantidad": h["cantidad"],
                        "mensaje": "¡Nivel crítico en almacén!"
                    })

            # 3. (Opcional) Guardamos el conteo en Redis para estadísticas rápidas
            cache.set("total_alertas", len(alertas_reales))
            
            return alertas_reales

        except Exception as e:
            return {"error": f"No pude contactar al Catálogo: {str(e)}"}

@app.get("/stats")
def ver_estadisticas():
    # Consultamos Redis para ver cuántas alertas hubo en el último chequeo
    total = cache.get("total_alertas")
    return {"alertas_actuales": total or 0}