# Base image oficial de Python ligera
FROM python:3.11-slim

# Variables de entorno para optimizar Python en Docker
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copiamos requerimientos primero para aprovechar la caché de capas de Docker
COPY requirements.txt .

# Instalación de dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el código fuente
COPY . .

# Exponemos el puerto (informativo, Cloud Run inyecta $PORT)
EXPOSE 8000

# Usuario no root para seguridad
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# Comando de ejecución compatible con Cloud Run ($PORT dinámico)
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
