from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import datetime
import os
from fastapi.middleware.cors import CORSMiddleware

# --- CONFIGURACIÓN PARA MYSQL ---
# Nota que usamos 'mysql+mysqldb' y el puerto 3306
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+mysqldb://root:password@db-movimientos:3306/db_movimientos")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- MODELO DE BASE DE DATOS (Historial de movimientos) ---
class MovimientoDB(Base):
    __tablename__ = "movimientos"
    id = Column(Integer, primary_key=True, index=True)
    herramienta_id = Column(Integer) # ID que viene del catálogo
    tipo = Column(String(20))       # "ENTRADA" o "SALIDA"
    cantidad = Column(Integer)
    fecha = Column(DateTime, default=datetime.datetime.utcnow)
    usuario = Column(String(50))    # Quién hizo el movimiento

Base.metadata.create_all(bind=engine)

# --- SCHEMAS ---
class MovimientoBase(BaseModel):
    herramienta_id: int
    tipo: str
    cantidad: int
    usuario: str

# --- APP ---
app = FastAPI(title="Servicio de Movimientos ToolStock")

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

@app.get("/movimientos")
def listar_movimientos(db: Session = Depends(get_db)):
    return db.query(MovimientoDB).all()

@app.post("/movimientos")
def registrar_movimiento(mov: MovimientoBase, db: Session = Depends(get_db)):
    nuevo = MovimientoDB(
        herramienta_id=mov.herramienta_id,
        tipo=mov.tipo.upper(),
        cantidad=mov.cantidad,
        usuario=mov.usuario
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo