# Dockerfile para despliegue del Bot de Empleos

FROM python:3.13-slim

# crear usuario sin privilegios
RUN useradd --create-home --shell /bin/bash botuser

# establecer directorio de trabajo
WORKDIR /app

# copiar dependencias primero (caching de capas)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# copiar el resto de la aplicación
COPY . .

# cambiar propiedad de archivos al usuario no root
RUN chown -R botuser:botuser /app

USER botuser

# por defecto ejecuta el bot en modo monitor
CMD ["python", "main.py"]
