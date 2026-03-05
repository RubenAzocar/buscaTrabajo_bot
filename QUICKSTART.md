# 🚀 Guía de Inicio Rápido (Quick Start)

## Instalación en 5 Minutos

### 1. Clonar o Descargar el Proyecto

```bash
cd /ruta/al/proyecto/job_bot
```

### 2. Instalar Dependencias

**Opción A - Automática (Recomendada):**
```bash
./install.sh
```

**Opción B - Manual:**
```bash
pip install -r requirements.txt
```

### 3. Configurar Telegram Bot

#### 3.1 Crear el Bot
1. Abre Telegram y busca `@BotFather`
2. Envía `/newbot`
3. Sigue las instrucciones y copia el **TOKEN**

#### 3.2 Obtener tu Chat ID
1. Busca `@userinfobot` en Telegram
2. Envía `/start`
3. Copia tu **Chat ID** (número)

#### 3.3 Configurar Variables
Crea un archivo `.env` en la raíz del proyecto:

```bash
cp .env.example .env
nano .env  # o usa tu editor favorito
```

Edita el contenido:
```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=987654321
```

### 4. Verificar Configuración

```bash
python test_config.py
```

Deberías ver:
```
✅ TELEGRAM_BOT_TOKEN configurado
✅ TELEGRAM_CHAT_ID configurado
✅ Bot de Telegram conectado correctamente
✅ Base de datos conectada
```

### 5. Ejecutar el Bot

**Prueba rápida (una sola ejecución):**
```bash
python main.py --once
```

**Modo continuo (cada hora automáticamente):**
```bash
python main.py
```

Para detener: `Ctrl + C`

---

## 🎯 Personalización Rápida

### Cambiar Términos de Búsqueda

Edita `search_config.json`:
```json
{
  "SEARCH_TERMS": [
    "python developer",
    "data analyst",
    "remote trabajo"
  ]
}
```

### Habilitar Solo Algunos Portales

Crea/edita `.env`:
```env
ENABLED_PORTALS=getonboard,indeed,laborum
```

### Cambiar Intervalo de Scraping

En `.env`:
```env
CHECK_INTERVAL_MINUTES=30
```

---

## 📊 Verificación de Funcionamiento

### Test Completo
```bash
pytest -v
```

Resultado esperado:
```
====== 6 passed in 0.8s ======
```

### Ver Logs
```bash
tail -f job_bot.log
```

### Estadísticas de la Base de Datos
```bash
sqlite3 jobs.db "SELECT COUNT(*) as total FROM jobs"
sqlite3 jobs.db "SELECT COUNT(*) as remote FROM jobs WHERE remote=1"
```

---

## 🐛 Solución de Problemas Comunes

### Error: "No module named 'schedule'"
```bash
pip install schedule
```

### Error: "Configuración de Telegram incompleta"
- Verifica que `.env` existe y contiene las variables
- Verifica que el TOKEN es correcto (debe empezar con números)
- Verifica que CHAT_ID es un número sin comillas

### No recibo notificaciones
1. Abre Telegram y busca tu bot (nombre que elegiste)
2. Envía `/start` al bot
3. Vuelve a ejecutar `python main.py --once`

### El bot encuentra 0 ofertas
- **Normal** si es la primera ejecución en un término poco común
- Prueba términos más genéricos: `"remote"`, `"entry level"`
- Revisa los logs: `cat job_bot.log`

---

## 📦 Despliegue en Servidor

### Heroku (Gratis)

```bash
# Instalar Heroku CLI primero
heroku login
heroku create mi-job-bot
heroku config:set TELEGRAM_BOT_TOKEN=tu_token
heroku config:set TELEGRAM_CHAT_ID=tu_chat_id
git push heroku main
heroku addons:create scheduler:standard
# Configurar: python main.py --once cada 60 minutos
```

### Docker

```bash
docker build -t job-bot .
docker run -e TELEGRAM_BOT_TOKEN=tu_token \
           -e TELEGRAM_CHAT_ID=tu_chat_id \
           job-bot
```

### Railway.app

1. Conecta tu repositorio GitHub
2. Añade variables de entorno en dashboard
3. Deploy automático ✅

---

## 🎓 Siguientes Pasos

1. ✅ Bot funcionando localmente
2. 📖 Lee [README.md](README.md) para detalles completos
3. 🔧 Revisa [DEVELOPMENT_GUIDE.md](DEVELOPMENT_GUIDE.md) para personalización avanzada
4. 🚀 Despliega en un servidor gratuito
5. 📊 Monitorea logs y ajusta términos de búsqueda

---

## 💡 Tips Útiles

### Ejecutar en Background (Linux/Mac)
```bash
nohup python main.py > output.log 2>&1 &
```

### Ver Proceso Activo
```bash
ps aux | grep main.py
```

### Detener Proceso en Background
```bash
pkill -f main.py
```

### Auto-inicio con Cron (cada hora manual)
```bash
crontab -e
# Añade:
0 * * * * cd /ruta/job_bot && python main.py --once
```

---

## 🆘 Soporte

- **Logs**: Revisa `job_bot.log`
- **Tests**: Ejecuta `python test_config.py`
- **Documentación**: Lee `DEVELOPMENT_GUIDE.md`
- **Problemas**: Revisa `DEPLOYMENT_SUMMARY.md`

---

**¡Listo!** Tu bot de búsqueda de empleo está funcionando 🎉

**Tiempo estimado de setup**: 5-10 minutos
**Última actualización**: Marzo 2026
