# 1. Usar una imagen de Python ligera
FROM python:3.11-slim

# 2. Crear carpeta de trabajo
WORKDIR /app

# 3. Copiar el archivo de requisitos e instalar dependencias
# Asegúrate de tener un archivo llamado requirements.txt en la misma carpeta
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copiar tu código (main.py)
COPY . .

# 5. Exponer el puerto que usa FastAPI
EXPOSE 8000

# 6. Comando para arrancar la app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]