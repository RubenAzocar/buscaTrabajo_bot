# 🚀 Guía de Despliegue en Render - JobBot IA

Esta guía contiene los pasos exactos para llevar tu bot de tu computadora a la nube usando Render.com.

## 1. Preparación en GitHub
1. Crea un repositorio **Privado** en tu cuenta de GitHub.
2. Sube todos los archivos de la carpeta `job_bot` a ese repositorio.
   * *Nota: El archivo `.env` NO se debe subir (está en el `.gitignore`), eso lo configuraremos directamente en el panel de Render.*

## 2. Crear el Servicio en Render
1. Inicia sesión en [Render.com](https://dashboard.render.com/).
2. Haz clic en el botón azul **"New +"** y selecciona **"Web Service"**.
3. Conecta tu cuenta de GitHub y selecciona el repositorio de `job_bot`.

## 3. Configuración del Web Service
En la pantalla de configuración, rellena los siguientes campos:
*   **Name:** `job-bot-tu-nombre` (o el que prefieras).
*   **Region:** Selecciona la más cercana a ti (ej: `Oregon - US West`).
*   **Branch:** `main` (o el nombre de tu rama principal).
*   **Language:** `Python 3`.
*   **Build Command:** `pip install -r requirements.txt`.
*   **Start Command:** `gunicorn app:app`.

## 4. Configuración de Variables de Entorno (CRÍTICO) 🔑
Para que el bot funcione, debes darle las llaves que antes estaban en tu `.env`.
1. En el menú de la izquierda del servicio en Render, ve a **"Environment"**.
2. Haz clic en **"Add Environment Variable"** y agrega las siguientes una por una:

| Key | Value (Ejemplo / Instrucción) |
| :--- | :--- |
| `TELEGRAM_BOT_TOKEN` | *Tu token de @BotFather* |
| `TELEGRAM_CHAT_ID` | *Tu ID de chat obtenido con @userinfobot* |
| `GEMINI_API_KEY` | *Tu clave de Google Studio* |
| `FLASK_SECRET_KEY` | *Escribe una frase larga y aleatoria* |
| `FLASK_DEBUG` | `False` |

3. Haz clic en **"Save Changes"**.

## 5. Persistencia de Datos (Evitar que se borren los empleos) 💾
Render borra los archivos nuevos cada vez que reinicia el servidor. Para evitar que `jobs.db` se pierda:
1. En el menú del servicio, ve a **"Disks"**.
2. Haz clic en **"Add Disk"**.
*   **Name:** `jobbot-db`
*   **Mount Path:** `/data`
*   **Size:** `1 GB` (es suficiente).
3. Ve a la sección **"Environment"** de nuevo y agrega una nueva variable:
*   **Key:** `DATABASE_PATH`
*   **Value:** `/data/jobs.db`

---

## 🔍 Cómo verificar que funciona
Una vez que el despliegue termine (Estado: "Live"):
1.  Haz clic en el link que te da Render (ej: `https://job-bot-xyz.onrender.com`).
2.  Deberías ver tu panel **Premium Dark Mode**.
3.  Ve a **Ajustes** y haz clic en **"Enviar Mensaje de Prueba"** para confirmar que Telegram está bien configurado.
4.  El bot ahora se inicia **automáticamente** en segundo plano al arrancar la app. No necesitas darle al botón de buscar manualmente a menos que quieras una búsqueda extra inmediata.

---

## ⚡ Limitaciones de Render Free Tier (IMPORTANTE)
Si usas el plan **Gratuito** de Render, ten en cuenta lo siguiente:
1.  **Suspensión por Inactividad:** Render "duerme" tu app si no recibe visitas en 15 minutos. Esto hace que el bot deje de buscar ofertas en segundo plano.
2.  **Arranque Lento:** Cuando la app está dormida, la primera visita puede tardar +1 minuto en cargar mientras la instancia "despierta".
3.  **Cómo mantenerla viva (Opcional):** Para que el bot busque 24/7, puedes usar un servicio gratuito como [Cron-job.org](https://cron-job.org/) o [UptimeRobot](https://uptimerobot.com/) para que "pingue" la URL de tu app cada 10-14 minutos.

## 🛠️ Notas de Mantenimiento
*   **Base de Datos:** Si configuraste el **Disk** correctamente, tus empleos no se borrarán nunca.
*   **Logs:** Puedes ver qué está haciendo el bot en tiempo real en la pestaña **"Logs"** del panel de Render.
