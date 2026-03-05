#!/bin/bash
# Script de instalación de dependencias para Job Bot

echo "🔧 Instalando dependencias del Job Bot..."
echo ""

# Verificar si existe requirements.txt
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: No se encuentra requirements.txt"
    exit 1
fi

# Instalar dependencias
echo "📦 Instalando paquetes de Python..."
pip install -r requirements.txt

# Verificar instalación
echo ""
echo "✓ Verificando instalación..."
python -c "import requests, bs4, schedule, pytest; print('✅ Todas las dependencias instaladas correctamente')" 2>/dev/null

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Instalación completada con éxito"
    echo ""
    echo "Siguiente paso:"
    echo "  1. Configura tu archivo .env con las credenciales de Telegram"
    echo "  2. Ejecuta: python test_config.py"
    echo "  3. Ejecuta: python main.py --once"
else
    echo ""
    echo "⚠️  Algunas dependencias pueden no haberse instalado correctamente"
    echo "Intenta: pip install --upgrade pip"
    echo "Y luego: pip install -r requirements.txt"
fi
