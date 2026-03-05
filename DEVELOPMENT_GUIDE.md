# 🔧 Guía de Desarrollo y Mantenimiento - Job Search Bot

## 📋 Tabla de Contenidos
1. [Arquitectura General](#arquitectura-general)
2. [Componentes del Sistema](#componentes-del-sistema)
3. [Flujo de Ejecución](#flujo-de-ejecución)
4. [Desarrollo Paso a Paso](#desarrollo-paso-a-paso)
5. [Agregar Nuevos Scrapers](#agregar-nuevos-scrapers)
6. [Modificar Funcionalidades](#modificar-funcionalidades)
7. [Depuración y Troubleshooting](#depuración-y-troubleshooting)
8. [Mejores Prácticas](#mejores-prácticas)

---

## 🏗️ Arquitectura General

### Stack Tecnológico
```
Python 3.8+ (desarrollado en 3.13.4)
├── requests          → HTTP client para web scraping
├── beautifulsoup4    → Parsing de HTML
├── lxml              → Parser XML/HTML rápido
├── sqlite3           → Base de datos (built-in)
├── schedule          → Planificación de tareas
└── python-dotenv     → Gestión de variables de entorno
```

### Diagrama de Arquitectura
```
┌─────────────────────────────────────────────────┐
│                   main.py                       │
│            (Orquestador Principal)              │
└─────────────┬───────────────────────────────────┘
              │
              ├─── config.py (Configuración central)
              │
              ├─── database.py (Persistencia SQLite)
              │
              ├─── telegram_sender.py (Notificaciones)
              │
              └─── scrapers/
                   ├─── base_scraper.py (Clase base)
                   ├─── getonboard_scraper.py
                   ├─── laborum_scraper.py
                   ├─── computrabajo_scraper.py
                   ├─── linkedin_scraper.py
                   ├─── indeed_scraper.py
                   └─── glassdoor_scraper.py
```

---

## 🧩 Componentes del Sistema

### 1. `config.py` - Configuración Central
**Propósito**: Centralizar todas las variables de configuración del bot.

**Elementos clave**:
```python
# Credenciales de Telegram
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# Términos de búsqueda
SEARCH_TERMS = [
    "virtual assistant",
    "cybersecurity analyst",
    "entry level",
    # ... más términos
]

# URLs de portales
PORTALS = {
    'getonboard': 'https://www.getonbrd.com/empleos',
    # ... más portales
}

# Configuración de scraping
REQUEST_TIMEOUT = 30
DELAY_BETWEEN_REQUESTS = 2
USER_AGENT = 'Mozilla/5.0...'
```

**Cuándo modificar**:
- Agregar nuevos términos de búsqueda
- Cambiar URLs de portales
- Ajustar timeouts y delays
- Añadir nuevas palabras clave remotas

---

### 2. `database.py` - Gestión de Datos
**Propósito**: Almacenar ofertas y evitar duplicados mediante hashing MD5.

**Estructura de la tabla `jobs`**:
```sql
CREATE TABLE jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT UNIQUE NOT NULL,      -- Hash MD5 único
    title TEXT NOT NULL,
    company TEXT,
    location TEXT,
    url TEXT,
    description TEXT,
    portal TEXT NOT NULL,
    found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notified BOOLEAN DEFAULT 0,
    notified_at TIMESTAMP
)
```

**Métodos principales**:
```python
add_job(job_data)              # Inserta nueva oferta (ignora duplicados)
get_unnotified_jobs()          # Obtiene ofertas sin notificar
mark_as_notified(job_ids)      # Marca ofertas como notificadas
get_stats()                    # Estadísticas generales
```

**Sistema de deduplicación**:
```python
def _generate_job_id(self, title, company, url, portal):
    unique_string = f"{portal}:{title}:{company}:{url}"
    return hashlib.md5(unique_string.encode()).hexdigest()
```

---

### 3. `telegram_sender.py` - Sistema de Notificaciones
**Propósito**: Enviar notificaciones formateadas vía Telegram Bot API.

**Arquitectura**:
```python
class TelegramSender:
    def __init__(self, bot_token, chat_id)
    def send_message(message, parse_mode='HTML')
    def send_batch_notification(jobs_list)
```

**Formato de mensaje**:
```html
🔔 <b>Nueva Oferta de Empleo</b>

📌 <b>Título:</b> Virtual Assistant
🏢 <b>Empresa:</b> TechCorp
📍 <b>Ubicación:</b> Remoto - Chile
🌐 <b>Portal:</b> GetOnBoard

🔗 <a href="https://...">Ver Oferta Completa</a>
```

**Límites de Telegram**:
- Máximo 4096 caracteres por mensaje
- Rate limit: ~30 mensajes/segundo
- HTML soportado: `<b>`, `<i>`, `<a>`, `<code>`

---

### 4. `scrapers/base_scraper.py` - Clase Base
**Propósito**: Proveer funcionalidad común a todos los scrapers.

**Métodos heredables**:

```python
class BaseScraper:
    def __init__(self, portal_name):
        """Inicializa sesión HTTP con User-Agent"""

    def generate_job_id(self, title, company, url):
        """Genera hash MD5 único"""

    def is_remote_job(self, text):
        """Verifica si contiene keywords de trabajo remoto"""

    def matches_search_terms(self, text):
        """Verifica si contiene términos de búsqueda"""

    def fetch_page(self, url, params=None):
        """Descarga HTML con retry logic"""

    def scrape(self):
        """MÉTODO ABSTRACTO - Debe implementarse en cada scraper"""
        raise NotImplementedError()
```

**Patrón de uso**:
```python
class NuevoScraper(BaseScraper):
    def __init__(self):
        super().__init__('nombre_portal')
        self.base_url = 'https://...'

    def scrape(self) -> List[Dict]:
        # Implementación específica
        return jobs_list
```

---

### 5. Scrapers Específicos - Implementación
**Propósito**: Parsear HTML de cada portal y extraer datos estructurados.

**Estructura estándar**:
```python
class GetonboardScraper(BaseScraper):
    def __init__(self):
        super().__init__('getonboard')
        self.base_url = 'https://www.getonbrd.com'

    def scrape(self) -> List[Dict]:
        jobs = []

        # 1. Construir URL de búsqueda
        search_url = f"{self.base_url}/empleos"

        # 2. Obtener HTML
        html = self.fetch_page(search_url)
        if not html:
            return jobs

        # 3. Parsear con BeautifulSoup
        soup = BeautifulSoup(html, 'lxml')

        # 4. Encontrar contenedores de ofertas
        job_cards = soup.find_all('article', class_='job-card')

        # 5. Iterar y extraer datos
        for card in job_cards:
            try:
                title = card.find('h2').get_text(strip=True)
                company = card.find('span', class_='company').get_text(strip=True)
                url = card.find('a')['href']
                location = card.find('span', class_='location').get_text(strip=True)

                # 6. Filtrar por términos de búsqueda
                full_text = f"{title} {company} {location}"
                if not self.matches_search_terms(full_text):
                    continue

                # 7. Verificar si es remoto
                if not self.is_remote_job(full_text):
                    continue

                # 8. Construir diccionario
                jobs.append({
                    'job_id': self.generate_job_id(title, company, url),
                    'title': title,
                    'company': company,
                    'location': location,
                    'url': url,
                    'description': '',
                    'portal': self.portal_name
                })

            except Exception as e:
                logger.error(f"Error parsing job: {e}")
                continue

        return jobs
```

---

### 6. `main.py` - Orquestador Principal
**Propósito**: Coordinar todos los componentes y ejecutar ciclos de scraping.

**Clase principal**:
```python
class JobBot:
    def __init__(self):
        self.db = JobDatabase('jobs.db')
        self.telegram = TelegramSender(TOKEN, CHAT_ID)
        self.scrapers = [
            GetonboardScraper(),
            LaborumScraper(),
            # ... más scrapers
        ]

    def run_cycle(self):
        """Ejecuta un ciclo completo de scraping"""
        # 1. Scraping de todos los portales
        # 2. Guardar en base de datos
        # 3. Obtener ofertas no notificadas
        # 4. Enviar notificaciones
        # 5. Marcar como notificadas

    def start_monitoring(self):
        """Inicia monitoreo continuo cada 60 min"""

    def run_once(self):
        """Ejecuta un solo ciclo (para pruebas)"""
```

**Modos de ejecución**:
```bash
# Ejecución única (prueba)
python main.py --once

# Monitoreo continuo
python main.py --monitor

# Por defecto (sin argumentos)
python main.py  # → Ejecuta --once
```

---

## 🔄 Flujo de Ejecución

### Ciclo Completo de Scraping
```
┌─────────────────────────────────────────────────┐
│ 1. INICIO DE CICLO                              │
│    - Logging de inicio                          │
│    - Timestamp del ciclo                        │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ 2. SCRAPING MULTI-PORTAL                        │
│    - Iterar sobre cada scraper                  │
│    - Ejecutar scraper.scrape()                  │
│    - Agregar jobs a lista temporal              │
│    - Manejo de errores por portal               │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ 3. PERSISTENCIA EN BASE DE DATOS               │
│    - Para cada job encontrado:                  │
│      → db.add_job(job_data)                     │
│      → Duplicate check via MD5 hash             │
│      → INSERT OR IGNORE                         │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ 4. OBTENER OFERTAS NO NOTIFICADAS              │
│    - jobs = db.get_unnotified_jobs()            │
│    - Filtrar por notified=0                     │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ 5. ENVIAR NOTIFICACIONES TELEGRAM              │
│    - Para cada job:                             │
│      → telegram.send_batch_notification([job])  │
│      → Formato HTML                             │
│      → Delay entre mensajes                     │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ 6. MARCAR COMO NOTIFICADAS                     │
│    - job_ids = [job['id'] for job in jobs]      │
│    - db.mark_as_notified(job_ids)               │
│    - UPDATE notified=1, notified_at=NOW()       │
└────────────────┬────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────┐
│ 7. ESTADÍSTICAS Y LOGGING                      │
│    - stats = db.get_stats()                     │
│    - Log: ofertas encontradas/notificadas       │
│    - Próximo ciclo en 60 minutos               │
└─────────────────────────────────────────────────┘
```

---

## 📝 Desarrollo Paso a Paso

### Fase 1: Configuración Inicial
```bash
# 1. Crear estructura de carpetas
mkdir job_bot
cd job_bot
mkdir scrapers

# 2. Crear entorno virtual (opcional pero recomendado)
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 3. Instalar dependencias
pip install requests beautifulsoup4 lxml python-dotenv schedule

# 4. Crear requirements.txt
pip freeze > requirements.txt
```

### Fase 2: Configuración Base
```python
# config.py
import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

SEARCH_TERMS = ["remote", "virtual assistant", "entry level"]
KEYWORDS_REMOTE = ["remoto", "remote", "work from home", "a distancia"]

PORTALS = {
    'getonboard': 'https://www.getonbrd.com/empleos'
}

REQUEST_TIMEOUT = 30
DELAY_BETWEEN_REQUESTS = 2
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
```

### Fase 3: Base de Datos
```python
# database.py
import sqlite3
import hashlib
from datetime import datetime

class JobDatabase:
    def __init__(self, db_name='jobs.db'):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                company TEXT,
                location TEXT,
                url TEXT,
                description TEXT,
                portal TEXT NOT NULL,
                found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notified BOOLEAN DEFAULT 0,
                notified_at TIMESTAMP
            )
        ''')
        self.conn.commit()
```

### Fase 4: Sistema de Notificaciones
```python
# telegram_sender.py
import requests
import logging

class TelegramSender:
    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"

    def send_message(self, message, parse_mode='HTML'):
        url = f"{self.api_url}/sendMessage"
        payload = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': parse_mode,
            'disable_web_page_preview': True
        }
        response = requests.post(url, json=payload)
        return response.json()
```

### Fase 5: Scraper Base
```python
# scrapers/base_scraper.py
import hashlib
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import config

class BaseScraper:
    def __init__(self, portal_name: str):
        self.portal_name = portal_name
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})

    def fetch_page(self, url: str, params: Optional[Dict] = None) -> str:
        try:
            response = self.session.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logging.error(f"Error fetching {url}: {e}")
            return ""

    def scrape(self) -> List[Dict]:
        raise NotImplementedError("Cada scraper debe implementar scrape()")
```

### Fase 6: Scrapers Específicos
Ver sección [Agregar Nuevos Scrapers](#agregar-nuevos-scrapers)

### Fase 7: Orquestador Principal
```python
# main.py
import logging
from database import JobDatabase
from telegram_sender import TelegramSender
from scrapers.getonboard_scraper import GetonboardScraper
import config

class JobBot:
    def __init__(self):
        self.db = JobDatabase()
        self.telegram = TelegramSender(config.TELEGRAM_BOT_TOKEN, config.TELEGRAM_CHAT_ID)
        self.scrapers = [GetonboardScraper()]

    def run_cycle(self):
        # este ciclo se ejecuta cada hora (ver CHECK_INTERVAL_MINUTES)
        all_jobs = []
        for scraper in self.scrapers:
            jobs = scraper.scrape()
            all_jobs.extend(jobs)

        # Guardar en DB (evita duplicados gracias al hash)
        for job in all_jobs:
            self.db.add_job(job)

        # Notificar únicamente ofertas que no se obtuvieron en la ejecución
        # anterior, para no repetir mensajes inútiles.
        unnotified = self.db.get_unnotified_jobs()
        if unnotified:
            # aquí podríamos filtrar contra last_scrape_jobs si se implementa
            self.telegram.send_batch_notification(unnotified)
            job_ids = [job['id'] for job in unnotified]
            self.db.mark_as_notified(job_ids)

if __name__ == '__main__':
    bot = JobBot()
    bot.run_once()
```

---

## ➕ Agregar Nuevos Scrapers

### Paso 1: Investigar la Estructura del Portal
```python
# Herramientas de inspección:
# 1. DevTools del navegador (F12)
# 2. Inspeccionar elementos de ofertas
# 3. Identificar clases CSS y estructura HTML
# 4. Revisar si hay paginación
# 5. Verificar si requiere JavaScript (Selenium)
```

### Paso 2: Crear el Archivo del Scraper
```python
# scrapers/nuevo_portal_scraper.py

from typing import Dict, List
import logging
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper
import config

logger = logging.getLogger(__name__)

class NuevoPortalScraper(BaseScraper):
    def __init__(self):
        super().__init__('nuevo_portal')
        self.base_url = 'https://ejemplo.com'
        self.search_url = f"{self.base_url}/empleos"

    def scrape(self) -> List[Dict]:
        """Scraping específico para NuevoPortal"""
        jobs = []

        try:
            # 1. Obtener HTML
            html = self.fetch_page(self.search_url)
            if not html:
                logger.warning(f"No se pudo obtener HTML de {self.portal_name}")
                return jobs

            # 2. Parsear con BeautifulSoup
            soup = BeautifulSoup(html, 'lxml')

            # 3. Encontrar contenedores de ofertas
            # IMPORTANTE: Ajustar selectores según el portal
            job_listings = soup.find_all('div', class_='job-item')

            logger.info(f"{self.portal_name}: Encontrados {len(job_listings)} listados")

            # 4. Extraer datos de cada oferta
            for listing in job_listings:
                try:
                    # Extraer título
                    title_elem = listing.find('h2', class_='job-title')
                    if not title_elem:
                        continue
                    title = title_elem.get_text(strip=True)

                    # Extraer URL
                    link_elem = listing.find('a', class_='job-link')
                    url = link_elem['href'] if link_elem else ''
                    if not url.startswith('http'):
                        url = self.base_url + url

                    # Extraer empresa
                    company_elem = listing.find('span', class_='company-name')
                    company = company_elem.get_text(strip=True) if company_elem else 'No especificado'

                    # Extraer ubicación
                    location_elem = listing.find('span', class_='location')
                    location = location_elem.get_text(strip=True) if location_elem else 'No especificado'

                    # Extraer descripción (opcional)
                    desc_elem = listing.find('p', class_='description')
                    description = desc_elem.get_text(strip=True) if desc_elem else ''

                    # 5. Aplicar filtros
                    full_text = f"{title} {company} {location} {description}".lower()

                    # Verificar términos de búsqueda
                    if not self.matches_search_terms(full_text):
                        continue

                    # Verificar si es remoto
                    if not self.is_remote_job(full_text):
                        continue

                    # 6. Construir objeto de trabajo
                    job_data = {
                        'job_id': self.generate_job_id(title, company, url),
                        'title': title,
                        'company': company,
                        'location': location,
                        'url': url,
                        'description': description[:500],  # Limitar longitud
                        'portal': self.portal_name
                    }

                    jobs.append(job_data)

                except Exception as e:
                    logger.error(f"Error parseando oferta en {self.portal_name}: {e}")
                    continue

            logger.info(f"{self.portal_name}: {len(jobs)} ofertas filtradas")

        except Exception as e:
            logger.error(f"Error general en {self.portal_name}: {e}")

        return jobs
```

### Paso 3: Registrar el Nuevo Scraper
```python
# main.py

from scrapers.nuevo_portal_scraper import NuevoPortalScraper

class JobBot:
    def __init__(self):
        # ...código existente...
        self.scrapers = [
            GetonboardScraper(),
            LaborumScraper(),
            ComputrabajoScraper(),
            NuevoPortalScraper(),  # ← AGREGAR AQUÍ
        ]
```

### Paso 4: Agregar URL al Config
```python
# config.py

PORTALS = {
    'getonboard': 'https://www.getonbrd.com/empleos',
    'laborum': 'https://www.laborum.cl/empleos-busqueda.html',
    'nuevo_portal': 'https://ejemplo.com/empleos',  # ← AGREGAR AQUÍ
}
```

### Paso 5: Probar el Nuevo Scraper
```python
# test_nuevo_scraper.py

from scrapers.nuevo_portal_scraper import NuevoPortalScraper

def test_scraper():
    scraper = NuevoPortalScraper()
    jobs = scraper.scrape()

    print(f"Ofertas encontradas: {len(jobs)}")
    for job in jobs[:3]:  # Mostrar primeras 3
        print(f"\nTítulo: {job['title']}")
        print(f"Empresa: {job['company']}")
        print(f"Ubicación: {job['location']}")
        print(f"URL: {job['url']}")

if __name__ == '__main__':
    test_scraper()
```

---

## 🔧 Modificar Funcionalidades

### Cambiar Términos de Búsqueda
```python
# config.py

SEARCH_TERMS = [
    # Agregar nuevos términos aquí
    "python developer",
    "data analyst",
    "frontend developer",
    "backend engineer",
]
```

### Modificar Frecuencia de Scraping
```python
# main.py

def start_monitoring(self):
    # Cambiar de 60 minutos a otra frecuencia
    schedule.every(30).minutes.do(self.run_cycle)  # 30 minutos
    # schedule.every(2).hours.do(self.run_cycle)   # 2 horas
    # schedule.every().day.at("09:00").do(self.run_cycle)  # Diario a las 9 AM
```

### Personalizar Formato de Notificación
```python
# telegram_sender.py

def format_job_message(self, job):
    # Personalizar el mensaje
    message = f"""
🚀 <b>¡Nueva Oportunidad!</b>

<b>{job['title']}</b>
🏢 {job['company']}
📍 {job['location']}
💼 Portal: {job['portal']}

{job['description'][:200]}...

🔗 <a href="{job['url']}">Postular Ahora</a>

⏰ Publicado: {job['found_at']}
"""
    return message
```

### Agregar Filtros Adicionales
```python
# base_scraper.py

def is_entry_level(self, text: str) -> bool:
    """Filtrar solo ofertas entry-level"""
    entry_keywords = ['junior', 'entry level', 'trainee', 'no experiencia']
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in entry_keywords)

# Usar en scrapers:
if not self.is_entry_level(full_text):
    continue
```

### Exportar a CSV
```python
# database.py

def export_to_csv(self, filename='jobs_export.csv'):
    import csv
    cursor = self.conn.cursor()
    cursor.execute('SELECT * FROM jobs')

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([desc[0] for desc in cursor.description])  # Headers
        writer.writerows(cursor.fetchall())

    logger.info(f"Datos exportados a {filename}")
```

---

## 🐛 Depuración y Troubleshooting

### Problemas Comunes

#### 1. **No se encuentran ofertas**
```python
# Agregar logging detallado
logger.setLevel(logging.DEBUG)

# En el scraper:
logger.debug(f"HTML recibido: {html[:500]}")
logger.debug(f"Job listings encontrados: {len(job_listings)}")
logger.debug(f"Selectores CSS usados: {selector}")
```

#### 2. **Error al conectar con Telegram**
```python
# test_config.py - Agregar test de conectividad
def test_telegram_connection():
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/getMe"
    response = requests.get(url)
    print(response.json())
    # Si ok=True, el token es válido
```

#### 3. **Base de datos bloqueada**
```python
# database.py - Usar timeout personalizado
self.conn = sqlite3.connect(db_name, timeout=30)
```

#### 4. **Rate limiting / IP bloqueada**
```python
# base_scraper.py - Agregar proxies rotatorios
def __init__(self, portal_name):
    self.proxies = {
        'http': 'http://proxy.ejemplo.com:8080',
        'https': 'http://proxy.ejemplo.com:8080'
    }

def fetch_page(self, url):
    response = self.session.get(url, proxies=self.proxies)
```

#### 5. **Sitio requiere JavaScript**
```python
# Opción 1: Usar Selenium
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

chrome_options = Options()
chrome_options.add_argument('--headless')
driver = webdriver.Chrome(options=chrome_options)
driver.get(url)
html = driver.page_source

# Opción 2: Usar requests-html
from requests_html import HTMLSession
session = HTMLSession()
r = session.get(url)
r.html.render()  # Ejecuta JavaScript
html = r.html.html
```

### Comandos de Depuración

```bash
# Ver logs en tiempo real
tail -f job_bot.log

# Ejecutar en modo debug
python -u main.py --once 2>&1 | tee debug.log

# Verificar base de datos
sqlite3 jobs.db "SELECT COUNT(*) FROM jobs;"
sqlite3 jobs.db "SELECT * FROM jobs ORDER BY found_at DESC LIMIT 5;"

# Verificar conexión a portales
curl -I https://www.getonbrd.com/empleos

# Test de scraper individual
python -c "from scrapers.getonboard_scraper import GetonboardScraper; s=GetonboardScraper(); print(len(s.scrape()))"
```

### Estrategias de Debugging

```python
# 1. Usar pdb (Python Debugger)
import pdb

def scrape(self):
    html = self.fetch_page(self.search_url)
    pdb.set_trace()  # Pausa aquí
    soup = BeautifulSoup(html, 'lxml')

# 2. Guardar HTML para inspección
with open('debug_html.html', 'w', encoding='utf-8') as f:
    f.write(html)

# 3. Pretty-print objetos complejos
import pprint
pp = pprint.PrettyPrinter(indent=2)
pp.pprint(job_data)

# 4. Time profiling
import time
start = time.time()
jobs = scraper.scrape()
print(f"Tiempo: {time.time() - start:.2f}s")
```

---

## ✅ Mejores Prácticas

### 1. Manejo de Errores Robusto
```python
def scrape(self):
    try:
        html = self.fetch_page(self.search_url)
    except requests.RequestException as e:
        logger.error(f"Error de conexión en {self.portal_name}: {e}")
        return []
    except Exception as e:
        logger.error(f"Error inesperado en {self.portal_name}: {e}", exc_info=True)
        return []
    finally:
        # Limpieza si es necesario
        pass
```

### 2. Respetar Robots.txt
```python
# Verificar antes de scrapear
import urllib.robotparser

rp = urllib.robotparser.RobotFileParser()
rp.set_url("https://ejemplo.com/robots.txt")
rp.read()

if rp.can_fetch("*", "https://ejemplo.com/empleos"):
    # OK para scrapear
    pass
```

### 3. Rate Limiting
```python
import time
from functools import wraps

def rate_limit(calls_per_minute=30):
    min_interval = 60.0 / calls_per_minute
    last_called = [0.0]

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            wait_time = min_interval - elapsed
            if wait_time > 0:
                time.sleep(wait_time)
            last_called[0] = time.time()
            return func(*args, **kwargs)
        return wrapper
    return decorator

@rate_limit(calls_per_minute=20)
def fetch_page(self, url):
    # ...
```

### 4. Logging Estructurado
```python
import logging
import sys

# Configuración avanzada
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('job_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)
```

### 5. Variables de Entorno Seguras
```python
# .env
TELEGRAM_BOT_TOKEN=secret_token_here
TELEGRAM_CHAT_ID=123456789

# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# Validar que existen
required_vars = ['TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID']
for var in required_vars:
    if not os.getenv(var):
        raise ValueError(f"Variable de entorno {var} no configurada")
```

### 6. Tests Unitarios
```python
# tests/test_scrapers.py
import unittest
from scrapers.getonboard_scraper import GetonboardScraper

class TestGetonboardScraper(unittest.TestCase):
    def setUp(self):
        self.scraper = GetonboardScraper()

    def test_generate_job_id(self):
        job_id = self.scraper.generate_job_id("Developer", "TechCorp", "http://...")
        self.assertEqual(len(job_id), 32)  # MD5 hash

    def test_is_remote_job(self):
        self.assertTrue(self.scraper.is_remote_job("Trabajo remoto desde casa"))
        self.assertFalse(self.scraper.is_remote_job("Presencial en oficina"))

    def test_scrape_returns_list(self):
        jobs = self.scraper.scrape()
        self.assertIsInstance(jobs, list)

if __name__ == '__main__':
    unittest.main()
```

### 7. Documentación de Código
```python
def scrape(self) -> List[Dict]:
    """
    Realiza scraping del portal para obtener ofertas de empleo.

    Returns:
        List[Dict]: Lista de diccionarios con las siguientes keys:
            - job_id (str): Hash MD5 único
            - title (str): Título de la oferta
            - company (str): Nombre de la empresa
            - location (str): Ubicación del trabajo
            - url (str): URL de la oferta completa
            - description (str): Descripción breve
            - portal (str): Nombre del portal de origen

    Raises:
        RequestException: Si hay error de conexión

    Example:
        >>> scraper = GetonboardScraper()
        >>> jobs = scraper.scrape()
        >>> print(len(jobs))
        15
    """
```

### 8. Versionado Semántico
```python
# __version__.py
__version__ = "1.0.0"
# MAJOR.MINOR.PATCH
# MAJOR: Cambios incompatibles en la API
# MINOR: Nuevas funcionalidades compatibles
# PATCH: Correcciones de bugs
```

---

## 📦 Despliegue en Producción

### Opción 1: Servidor Linux con Cron
```bash
# Editar crontab
crontab -e

# Ejecutar cada hora
0 * * * * cd /path/to/job_bot && /usr/bin/python3 main.py --once >> bot.log 2>&1

# O usar systemd service
sudo nano /etc/systemd/system/jobbot.service
```

### Opción 2: Cloud (Heroku, AWS Lambda, Google Cloud Run)
```yaml
# heroku.yml
build:
  docker:
    worker: Dockerfile

# Dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py", "--monitor"]
```

### Opción 3: Docker Compose
```yaml
# docker-compose.yml
version: '3.8'
services:
  jobbot:
    build: .
    volumes:
      - ./jobs.db:/app/jobs.db
    env_file:
      - .env
    restart: unless-stopped
    command: python main.py --monitor
```

---

## 📚 Recursos Adicionales

### Documentación Oficial
- **BeautifulSoup**: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **Requests**: https://docs.python-requests.org/
- **Telegram Bot API**: https://core.telegram.org/bots/api
- **Schedule**: https://schedule.readthedocs.io/

### Herramientas Útiles
- **SelectorGadget**: Extensión Chrome para seleccionar CSS
- **Postman**: Testar APIs (Telegram)
- **DB Browser for SQLite**: Ver y editar jobs.db
- **requests-cache**: Cachear peticiones HTTP

### Alternativas a Considerar
- **Scrapy**: Framework completo de scraping (más robusto)
- **Playwright**: Alternativa moderna a Selenium
- **FastAPI**: Crear API REST para el bot
- **PostgreSQL**: Alternativa a SQLite para producción

---

## 🔐 Seguridad

### Checklist de Seguridad
- [ ] Variables sensibles en `.env` (no en código)
- [ ] `.env` en `.gitignore`
- [ ] Validar entrada de datos externos
- [ ] Rate limiting implementado
- [ ] Logs sin información sensible
- [ ] HTTPS para todas las peticiones
- [ ] Timeouts configurados
- [ ] Manejo de errores sin exponer detalles internos

---

## 📝 Changelog

### v1.0.0 (Versión Inicial)
- ✅ Scraping de 6 portales chilenos
- ✅ Notificaciones vía Telegram
- ✅ Base de datos SQLite con deduplicación
- ✅ Filtrado por términos de búsqueda
- ✅ Detección de trabajos remotos
- ✅ Monitoreo continuo cada 60 minutos
- ✅ Logging completo
- ✅ Documentación técnica

---

## 🤝 Contribuir

Si deseas mejorar el bot o agregar funcionalidades:

1. Crear rama nueva: `git checkout -b feature/nuevo-scraper`
2. Implementar cambios con tests
3. Documentar en este archivo
4. Commit con mensaje descriptivo
5. Crear Pull Request

---

## 🧪 Pruebas Automatizadas

Se proporciona un conjunto básico de pruebas con `pytest` bajo la carpeta `tests/` y un archivo `pytest.ini`.
Estas pruebas cubren:

- Operaciones de `JobDatabase` (insertar, duplicados, estadísticas)
- Funciones de utilidad en `BaseScraper`
- Casos de scraping con HTML simulado para algunos portales

El flujo de CI (`.github/workflows/ci.yml`) ejecuta `pytest` y un lint con `flake8` en cada push/PR.

## 🚢 Despliegue y Contenedores

Se añadieron artefactos para facilitar despliegue:

* `Dockerfile` que construye una imagen ligera de Python.
* `Procfile` para Heroku/Railway indicando procesos `web` y `clock`.
* Ejemplos de comandos y recomendaciones de uso de la capa gratuita.

Además, el bot puede ejecutarse desde un workflow programado de GitHub Actions si se prefiere no mantener un servidor.

## 🛠 Mejora de Robustez

* Las conexiones a la base de datos usan `with` para evitar fugas.
* El log rota automáticamente (`RotatingFileHandler`, 5 MB, 3 backups).
* Scrapers se ejecutan en paralelo con `concurrent.futures.ThreadPoolExecutor`.
* El ciclo principal evita solapamientos gracias a un `threading.Lock`.
* La configuración (términos de búsqueda, portales habilitados) puede leerse desde JSON o variables de entorno.

## 🔐 Medidas de Ciberseguridad

1. **Validación de entradas**: los valores de `search_config.json` y las variables de entorno se comprueban antes de ser utilizados; sólo se aceptan listas de cadenas y claves permitidas.
2. **Protección contra SSRF**: los URLs definidos en `PORTALS` son verificados para tener esquema `http/https` y un dominio válido; cualquier entrada inválida se descarta.
3. **Uso de consultas parametrizadas**: todas las operaciones con SQLite usan parámetros (`?`), eliminando la posibilidad de inyección SQL.
4. **Escapado de datos en Telegram**: los mensajes escapan caracteres Markdown para evitar que ofertas maliciosas rompan el formato o generen enlaces involuntarios.
5. **Límites y reintentos en red**: se aplican timeouts en solicitudes HTTP y el envío de Telegram reintenta en errores transitorios.
6. **Separación de secretos**: tokens y credenciales se cargan desde el entorno (`.env` o variables) y el `.gitignore` evita su inclusión en el repositorio.
7. **Ejecución con privilegios mínimos**: en entornos como Docker el contenedor puede correr bajo un usuario no root (ver `Dockerfile`).

5. Crear Pull Request

---

**Última actualización**: Marzo 2026
**Autor**: Desarrollado para monitoreo de empleos en Chile
**Licencia**: Uso personal/educativo
