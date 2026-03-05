#!/bin/bash
# Script para ejecutar JobBot desde el entorno virtual

# Colores para mensajes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🤖 JobBot - Iniciando...${NC}"

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "❌ Entorno virtual no encontrado. Creándolo..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    echo -e "${GREEN}✅ Entorno virtual creado${NC}"
else
    source venv/bin/activate
fi

# Verificar argumentos
if [ "$1" == "--once" ]; then
    echo -e "${BLUE}Ejecutando en modo single-shot...${NC}"
    python main.py --once
elif [ "$1" == "--test" ]; then
    echo -e "${BLUE}Ejecutando tests...${NC}"
    python -m pytest -v
elif [ "$1" == "--config" ]; then
    echo -e "${BLUE}Verificando configuración...${NC}"
    python test_config.py
else
    echo -e "${BLUE}Ejecutando en modo continuo (cada hora)...${NC}"
    python main.py
fi
