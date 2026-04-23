from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from typing import List
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os
from fastapi.middleware.cors import CORSMiddleware

# --- CONFIGURACIÓN DE BASE DE DATOS ---
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db-catalogo/db_catalogo")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- MODELO DE BASE DE DATOS (SQLAlchemy) ---
class HerramientaDB(Base):
    __tablename__ = "herramientas"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    descripcion = Column(String)
    categoria = Column(String)
    serie = Column(String, unique=True)
    cantidad = Column(Integer)  # <--- CRÍTICO: Faltaba esta línea en la DB

# Crear tablas automáticamente
Base.metadata.create_all(bind=engine)

# --- MODELO PARA SWAGGER / VALIDACIÓN (Pydantic) ---
class HerramientaBase(BaseModel):
    nombre: str
    descripcion: str
    categoria: str
    serie: str
    cantidad: int # Esto está perfecto

    class Config:
        from_attributes = True

# --- INICIALIZACIÓN DE APP ---
app = FastAPI(title="Servicio de Catálogo ToolStock")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- RUTAS ---

@app.get("/")
def inicio():
    return {"mensaje": "Servicio de Catálogo ToolStock - Conectado a Postgres"}

@app.get("/herramientas", response_model=List[HerramientaBase])
def obtener_herramientas(db: Session = Depends(get_db)):
    return db.query(HerramientaDB).all()

@app.post("/herramientas", response_model=HerramientaBase)
def registrar_herramienta(herramienta: HerramientaBase, db: Session = Depends(get_db)):
    # Verificar serie duplicada
    existe = db.query(HerramientaDB).filter(HerramientaDB.serie == herramienta.serie).first()
    if existe:
        raise HTTPException(status_code=400, detail="El número de serie ya está registrado")
    
    # Mapeo de Pydantic a SQLAlchemy
    nueva_herramienta = HerramientaDB(
        nombre=herramienta.nombre,
        descripcion=herramienta.descripcion,
        categoria=herramienta.categoria,
        serie=herramienta.serie,
        cantidad=herramienta.cantidad # Ahora sí funcionará
    )
    db.add(nueva_herramienta)
    db.commit()
    db.refresh(nueva_herramienta)
    return nueva_herramienta

# --- AGREGAR ESTO PARA EDITAR ---
# --- RUTA PARA EDITAR (PUT) ---
# Quitamos el response_model o devolvemos el objeto db_h para que coincida
@app.put("/herramientas/{h_id}")
def actualizar_herramienta(h_id: int, herramienta: HerramientaBase, db: Session = Depends(get_db)):
    db_h = db.query(HerramientaDB).filter(HerramientaDB.id == h_id).first()
    
    if not db_h:
        raise HTTPException(status_code=404, detail="Herramienta no encontrada")
    
    # Actualizamos los campos uno por uno
    db_h.nombre = herramienta.nombre
    db_h.descripcion = herramienta.descripcion
    db_h.categoria = herramienta.categoria
    db_h.serie = herramienta.serie
    db_h.cantidad = herramienta.cantidad
    
    db.commit()
    db.refresh(db_h) # Refrescamos para obtener los datos actualizados de la DB
    return {"mensaje": "Actualizado correctamente", "id": h_id}

# --- RUTA PARA ELIMINAR (DELETE) ---
@app.delete("/herramientas/{h_id}")
def eliminar_herramienta(h_id: int, db: Session = Depends(get_db)):
    db_h = db.query(HerramientaDB).filter(HerramientaDB.id == h_id).first()
    
    if not db_h:
        raise HTTPException(status_code=404, detail="No existe la herramienta con ese ID")
    
    db.delete(db_h)
    db.commit()
    return {"mensaje": "Eliminado con éxito"}