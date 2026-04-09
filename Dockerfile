# Usamos una imagen oficial de Python ligera
FROM python:3.10-slim

# Evitar que Python genere archivos .pyc y obligarlo a imprimir logs directamente
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instalar dependencias del sistema y Google Chrome
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list' \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Establecer nuestro directorio de trabajo en el contenedor
WORKDIR /app

# Copiar requirements primero para aprovechar la caché de capas de Docker
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto de los archivos del proyecto (script, config, etc.)
COPY . .

# Al ejecutar el contenedor, lanzamos de forma segura main.py globalmente sin venv
# (En Docker no hace falta venv, el contenedor ES el entorno)
CMD ["python", "main.py"]
