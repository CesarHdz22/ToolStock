from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os

# --- CONEXIÓN A MYSQL ---
DATABASE_URL = os.getenv("DATABASE_URL", "mysql://root:password@db-movimientos/db_movimientos")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- MODELO DE MOVIMIENTOS ---
class MovimientoDB(Base):
    __tablename__ = "movimientos"
    id = Column(Integer, primary_key=True, index=True)
    herramienta_id = Column(Integer)
    cantidad = Column(Integer)
    tipo = Column(String)  # "entrada" o "salida"
    usuario = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Servicio de Movimientos ToolStock")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # En producción pondrías tu IP o dominio
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

class MovimientoCreate(BaseModel):
    herramienta_id: int
    cantidad: int
    tipo: str
    usuario: str

@app.post("/registrar")
def registrar_movimiento(mov: MovimientoCreate, db: Session = Depends(get_db)):
    nuevo = MovimientoDB(**mov.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return {"status": "Movimiento registrado", "detalle": nuevo}