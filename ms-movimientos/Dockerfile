# 1. Imagen base de Python ligera
FROM python:3.11-slim

# 2. Directorio de trabajo
WORKDIR /app

# 3. INSTALACIÓN DE DEPENDENCIAS DE SISTEMA (Crítico para MySQL)
# Necesitamos gcc y librerías de cliente de mysql para que mysqlclient compile
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 4. Copiar y cargar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copiar el código fuente
COPY . .

# 6. Exponer el puerto (FastAPI por defecto usa el 8000 dentro del contenedor)
EXPOSE 8000

# 7. Comando para ejecutar el servicio
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]