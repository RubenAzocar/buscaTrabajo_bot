"""
Configuración del Bot de Búsqueda de Empleos
"""

import os

from dotenv import load_dotenv

load_dotenv()

# Configuración de Telegram Bot API (COMPLETAMENTE GRATIS - Sin límites)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Configuración de IA (Google Gemini) para adaptación de CV
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Configuración de Flask
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-key-change-this-in-production-")
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

# Términos de búsqueda (puede sobreescribirse con un archivo JSON o variable de entorno)
SEARCH_TERMS = [
    "virtual assistant",
    "cybersecurity analyst",
    "entry level",
    "remoto",
    "a distancia",
    "remote",
]

# Palabras clave adicionales para filtrado
KEYWORDS_REMOTE = [
    "remoto",
    "remote",
    "a distancia",
    "teletrabajo",
    "work from home",
    "wfh",
]
KEYWORDS_LANGUAGES = [
    "inglés",
    "español",
    "english",
    "spanish",
    "bilingual",
    "bilingüe",
]

# Permitir cargar configuraciones dinámicas desde JSON
import json
from urllib.parse import urlparse

CONFIG_JSON = "search_config.json"
ALLOWED_CONFIG_KEYS = {"SEARCH_TERMS", "KEYWORDS_REMOTE", "KEYWORDS_LANGUAGES"}


def _validate_list(value):
    return isinstance(value, list) and all(isinstance(x, str) for x in value)


if os.path.exists(CONFIG_JSON):
    try:
        with open(CONFIG_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for key, val in data.items():
                if key in ALLOWED_CONFIG_KEYS and _validate_list(val):
                    globals()[key] = val
                else:
                    # ignorar claves desconocidas o formatos no válidos
                    pass
    except Exception:
        # si no se puede leer el JSON, dejamos los valores por defecto
        pass

# también podemos leer desde variables de entorno (comma-separated)
env_terms = os.getenv("SEARCH_TERMS")
if env_terms:
    SEARCH_TERMS = [t.strip() for t in env_terms.split(",") if t.strip()]
env_remote = os.getenv("KEYWORDS_REMOTE")
if env_remote:
    KEYWORDS_REMOTE = [t.strip() for t in env_remote.split(",") if t.strip()]
env_lang = os.getenv("KEYWORDS_LANGUAGES")
if env_lang:
    KEYWORDS_LANGUAGES = [t.strip() for t in env_lang.split(",") if t.strip()]

# Configuración de scraping
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
REQUEST_TIMEOUT = 30
DELAY_BETWEEN_REQUESTS = 2  # segundos

# Configuración de base de datos
DATABASE_PATH = os.getenv("DATABASE_PATH", "jobs.db")

# Configuración de ejecución
CHECK_INTERVAL_MINUTES = 60  # Revisar cada 60 minutos
# permitir anular por variable de entorno y validar
env_interval = os.getenv("CHECK_INTERVAL_MINUTES")
if env_interval:
    try:
        val = int(env_interval)
        if val > 0:
            CHECK_INTERVAL_MINUTES = val
    except ValueError:
        pass

# URLs de portales de empleo
PORTALS = {
    "getonboard": "https://www.getonbrd.com/empleos",
    "laborum": "https://www.laborum.cl/empleos-busqueda",
    "computrabajo": "https://www.computrabajo.cl/empleos",
    "linkedin": "https://www.linkedin.com/jobs/search",
    "indeed": "https://cl.indeed.com/jobs",
    "glassdoor": "https://www.glassdoor.com/Job/chile-jobs-SRCH_IL.0,5_IN40.htm",
    "weworkremotely": "https://weworkremotely.com/categories/remote-programming-jobs",
    "remoteok": "https://remoteok.com/api",
    "arbeitnow": "https://www.arbeitnow.com/api/job-board-api",
}

# verificar que los URLs son válidos y seguros
for name, url in list(PORTALS.items()):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        # URL inválido, eliminar para evitar SSRF
        del PORTALS[name]

# Lista de portales habilitados (puede ser modificada vía variable de entorno)
ENABLED_PORTALS = list(PORTALS.keys())
env_enabled = os.getenv("ENABLED_PORTALS")
if env_enabled:
    ENABLED_PORTALS = [p.strip() for p in env_enabled.split(",") if p.strip()]
