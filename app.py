"""
Aplicación Web Flask para Job Bot
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_wtf.csrf import CSRFProtect
from flask_talisman import Talisman
import os
import json
import threading
from bot.engine import JobBot
from bot.database import JobDatabase
from bot import config
from bot.ai import AIAdapter

app = Flask(__name__)
app.secret_key = config.FLASK_SECRET_KEY

# Aplicar protecciones de seguridad
csrf = CSRFProtect(app)
# Talisman añade cabeceras de seguridad (HSTS, CSP, X-Frame-Options, etc.)
# Permitimos scripts de CDNs confiables para font-awesome e inter font
csp = {
    'default-src': '\'self\'',
    'style-src': [
        '\'self\'',
        '\'unsafe-inline\'',
        'https://fonts.googleapis.com',
        'https://cdnjs.cloudflare.com'
    ],
    'font-src': [
        '\'self\'',
        'https://fonts.gstatic.com',
        'https://cdnjs.cloudflare.com'
    ],
    'script-src': [
        '\'self\'',
        '\'unsafe-inline\'', # Necesario para los scripts inline en nuestras plantillas
        'https://cdnjs.cloudflare.com'
    ],
    'img-src': ['\'self\'', 'data:']
}
talisman = Talisman(app, content_security_policy=csp, force_https=False)

# Inicializar bot y base de datos
db = JobDatabase()
bot = JobBot()
ai = AIAdapter()

# Variable global para rastrear si el bot esta corriendo
bot_running = False

def run_bot_task():
    global bot_running
    bot_running = True
    try:
        bot.run_once()
    finally:
        bot_running = False

@app.route("/")
def index():
    stats = db.get_stats()
    return render_template("index.html", stats=stats, bot_running=bot_running)

@app.route("/jobs")
def jobs():
    # Obtener todas las ofertas, ordenadas por fecha
    jobs_list = db.get_all_jobs(limit=100)
    return render_template("jobs.html", jobs=jobs_list)

@app.route("/run-search", methods=["POST"])
def run_search():
    global bot_running
    if not bot_running:
        thread = threading.Thread(target=run_bot_task)
        thread.start()
        flash("Búsqueda iniciada en segundo plano.", "info")
    else:
        flash("El bot ya está realizando una búsqueda.", "warning")
    return redirect(url_for("index"))

@app.route("/settings", methods=["GET", "POST"])
def settings():
    if request.method == "POST":
        # Actualizar términos de búsqueda
        terms_raw = request.form.get("search_terms", "")
        terms = [t.strip() for t in terms_raw.split(",") if t.strip()]

        # Guardar en archivo JSON
        config_data = {
            "SEARCH_TERMS": terms,
            "KEYWORDS_REMOTE": config.KEYWORDS_REMOTE,
            "KEYWORDS_LANGUAGES": config.KEYWORDS_LANGUAGES
        }
        with open(config.CONFIG_JSON, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=4)

        # Actualizar CV base
        cv_text = request.form.get("cv_base", "")
        with open("cv_base.txt", "w", encoding="utf-8") as f:
            f.write(cv_text)

        flash("Configuración actualizada correctamente.", "success")
        return redirect(url_for("settings"))

    # Cargar CV base si existe
    cv_base = ""
    if os.path.exists("cv_base.txt"):
        with open("cv_base.txt", "r", encoding="utf-8") as f:
            cv_base = f.read()

    return render_template("settings.html",
                           search_terms=", ".join(config.SEARCH_TERMS),
                           cv_base=cv_base,
                           api_key_set=bool(config.GEMINI_API_KEY))

@app.route("/adapt/<int:job_db_id>")
def adapt_cv_page(job_db_id):
    # Obtener detalles del trabajo
    job = db.get_job_by_id(job_db_id)
    if not job:
        flash("Oferta no encontrada.", "danger")
        return redirect(url_for("jobs"))

    # Cargar CV base
    cv_base = ""
    if os.path.exists("cv_base.txt"):
        with open("cv_base.txt", "r", encoding="utf-8") as f:
            cv_base = f.read()

    if not cv_base:
        flash("Primero debes configurar tu CV base en Ajustes.", "warning")
        return redirect(url_for("settings"))

    return render_template("adapt_cv.html", job=job, cv_base=cv_base)

@app.route("/api/adapt-cv", methods=["POST"])
def api_adapt_cv():
    data = request.json
    cv_text = data.get("cv_text")
    job_desc = data.get("job_description")

    if not cv_text or not job_desc:
        return jsonify({"error": "Faltan datos"}), 400

    result = ai.adapt_cv(cv_text, job_desc)
    return jsonify({"result": result})

@app.route("/api/test-telegram", methods=["POST"])
def api_test_telegram():
    success = bot.telegram.send_message("✅ ¡Prueba de conexión exitosa! El Bot de Empleos está listo para enviarte notificaciones.")
    if success:
        return jsonify({"success": True})
    else:
        return jsonify({"error": "No se pudo enviar el mensaje. Revisa tu Token y Chat ID."}), 400

def start_automatic_monitoring():
    """Inicia el bot en modo monitoreo en un hilo separado"""
    # Usamos un pequeño retraso para asegurar que el servidor web ya esté listo
    def delayed_start():
        import time
        time.sleep(10)
        bot.start_monitoring()

    thread = threading.Thread(target=delayed_start, daemon=True)
    thread.start()
    print("🚀 Bot de monitoreo automático programado para iniciar en 10s.")

# Iniciar monitoreo automático
if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not app.debug:
    # Solo iniciar si no estamos en el reloader de debug o si no es modo debug
    start_automatic_monitoring()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.FLASK_PORT, debug=config.FLASK_DEBUG)
