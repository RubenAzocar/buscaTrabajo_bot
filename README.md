# 🤖 JobBot IA - Búsqueda de Empleo Inteligente

JobBot es una aplicación profesional diseñada para automatizar la búsqueda de ofertas laborales remotas de nivel _entry_ o _junior_, con una capa de inteligencia artificial para adaptar tu currículum a los filtros **ATS** de las empresas.

## 📁 Estructura del Proyecto

La aplicación sigue una estructura modular y profesional:

```text
job_bot/
├── app.py              # Punto de entrada de la aplicación Web (Flask)
├── bot/                # Núcleo de la aplicación
│   ├── engine.py       # Motor principal de búsqueda y lógica de scraping
│   ├── database.py     # Gestión de base de datos SQLite
│   ├── config.py       # Configuraciones y variables de entorno
│   ├── ai.py           # Utilidades de IA (Google Gemini)
│   ├── telegram.py     # Gestor de notificaciones de Telegram
│   └── scrapers/       # Módulos específicos para cada portal de empleo
├── templates/          # Plantillas HTML para la interfaz web
├── static/             # Archivos estáticos (CSS, JS)
├── requirements.txt    # Dependencias de Python
└── Procfile            # Configuración para despliegue en Render/Heroku
```

## 🚀 Despliegue en Render

Para desplegar esta aplicación en [Render.com](https://render.com), sigue estos pasos:

1. **Subir a GitHub:** Sube tu código a un repositorio privado en GitHub.
2. **Crear Web Service:** En Render, selecciona "New" -> "Web Service".
3. **Conectar Repositorio:** Conecta el repositorio que acabas de crear.
4. **Configuración:**
   - **Environment:** `Python`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. **Variables de Entorno (Environment Variables):**
   Asegúrate de configurar las siguientes variables en Render:
   - `TELEGRAM_BOT_TOKEN`: Tu token de bot.
   - `TELEGRAM_CHAT_ID`: Tu ID de chat.
   - `GEMINI_API_KEY`: Tu clave de IA.
   - `FLASK_SECRET_KEY`: Una clave larga y aleatoria.
   - `FLASK_DEBUG`: `False` para producción.

### Importante: Persistencia de Base de Datos

Render usa un sistema de archivos efímero por defecto. Para que no pierdas tus ofertas al reiniciar el servidor, debes agregar un **"Disk"** en Render y configurar la ruta de la base de datos para que apunte a la carpeta montada del disco.

## 🛠️ Instalación Local

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Configurar el archivo `.env` con tus credenciales.
3. Iniciar la aplicación Web + Bot:
   ```bash
   python app.py
   ```
4. Iniciar solo el Bot (sin web):
   ```bash
   python -m bot.engine
   ```

## 🛡️ Ciberseguridad

La aplicación incluye protecciones contra:

- **CSRF:** Tokens de seguridad en todos los formularios.
- **SSRF:** Validación de IPs para evitar escaneos internos.
- **XSS & Security Headers:** Implementado a través de Flask-Talisman.
# buscaTrabajo_bot
