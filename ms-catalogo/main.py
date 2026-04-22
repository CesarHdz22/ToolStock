from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from typing import List
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os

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

# Crear tablas automáticamente al iniciar
Base.metadata.create_all(bind=engine)

# --- MODELO PARA SWAGGER / VALIDACIÓN (Pydantic) ---
class HerramientaBase(BaseModel):
    nombre: str
    descripcion: str
    categoria: str
    serie: str

    class Config:
        from_attributes = True

# --- INICIALIZACIÓN DE APP ---
app = FastAPI(title="Servicio de Catálogo ToolStock")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # En producción pondrías tu IP o dominio
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependencia para obtener la sesión de la DB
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
    # Verificar si el número de serie ya existe
    existe = db.query(HerramientaDB).filter(HerramientaDB.serie == herramienta.serie).first()
    if existe:
        raise HTTPException(status_code=400, detail="El número de serie ya está registrado")
    
    nueva_herramienta = HerramientaDB(
        nombre=herramienta.nombre,
        descripcion=herramienta.descripcion,
        categoria=herramienta.categoria,
        serie=herramienta.serie
    )
    db.add(nueva_herramienta)
    db.commit()
    db.refresh(nueva_herramienta)
    return nueva_herramientax