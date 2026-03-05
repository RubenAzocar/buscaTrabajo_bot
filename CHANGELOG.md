# Registro de Cambios (CHANGELOG)

## [Versión 2.0] - Marzo 2026

### 🎯 Nuevas Funcionalidades

#### Scraping Inteligente por Hora
- **Ejecución automática cada 60 minutos** (configurable vía `CHECK_INTERVAL_MINUTES`)
- **Filtrado inteligente de notificaciones**: solo se envían ofertas que NO estaban presentes en el scraping anterior
- Nueva tabla `last_scrape_jobs` en la base de datos para rastrear el ciclo anterior
- Métodos `get_last_scraped_job_ids()` y `update_last_scraped_jobs()` en `JobDatabase`

#### Configuración Dinámica
- Los términos de búsqueda ahora se pueden cargar desde `search_config.json`
- Variables de entorno soportadas: `SEARCH_TERMS`, `KEYWORDS_REMOTE`, `KEYWORDS_LANGUAGES`, `ENABLED_PORTALS`
- Portales habilitados configurables sin modificar código fuente

#### Infraestructura de Despliegue
- **Dockerfile** con usuario no-root para ejecución segura
- **Procfile** para Heroku/Railway/PythonAnywhere
- **GitHub Actions CI/CD** workflow (`.github/workflows/ci.yml`)
- Tests automatizados con `pytest`

### 🔒 Mejoras de Seguridad

#### Protección contra Vulnerabilidades
1. **Anti-SSRF**: Validación estricta de URLs en `config.py` y `base_scraper.py`
   - Solo se permiten esquemas `http/https`
   - Bloqueo de localhost, 127.0.0.1, 0.0.0.0
   - Verificación de dominio válido

2. **Input Validation**:
   - Validación de listas en `search_config.json`
   - Solo se aceptan claves permitidas en configuración
   - Validación de campos obligatorios en `generate_job_id()`

3. **SQL Injection Prevention**:
   - Todas las consultas usan parámetros (`?`)
   - Context managers (`with`) para conexiones SQLite

4. **Telegram Message Security**:
   - Escape de caracteres Markdown mejorado (incluye `\\`)
   - Validación de campos obligatorios antes de formatear
   - Protección contra valores None/vacíos

5. **Secrets Management**:
   - Tokens y credenciales en `.env`
   - `.gitignore` actualizado
   - `.env.example` como plantilla

### ⚡ Optimizaciones de Rendimiento

#### Scraping Paralelo
- Los scrapers se ejecutan concurrentemente usando `ThreadPoolExecutor`
- Reducción significativa del tiempo total de ejecución
- Manejo independiente de errores por portal

#### Prevención de Solapamientos
- `threading.Lock` para evitar ejecuciones simultáneas del ciclo
- Logging cuando un ciclo está en progreso

#### Gestión de Recursos
- **Rotating file handler** para logs (5 MB, 3 backups)
- Context managers en todas las operaciones de BD
- Sin fugas de conexiones SQLite

### 🧪 Testing y Calidad

#### Suite de Tests
- `tests/test_database.py`: Operaciones de BD y deduplicación
- `tests/test_scraper_helpers.py`: Utilidades base de scrapers
- `tests/test_scrapers.py`: Casos de scraping con HTML simulado
- `pytest.ini` para configuración de tests

#### Validación Continua
- GitHub Actions ejecuta tests en cada push
- Linting con `flake8` en CI
- `test_config.py` mejorado con validación de URLs

### 🔧 Refactorizaciones

#### Base de Código
- Import de `config` añadido a todos los scrapers que lo necesitan
- Eliminación de `return` statements duplicados
- Validación de inputs en métodos críticos
- Mejora de logging con contexto adicional

#### Documentación
- `CHANGELOG.md` (este archivo)
- Sección de seguridad en `DEVELOPMENT_GUIDE.md`
- Actualización de `README.md` con nueva funcionalidad
- Ejemplos de despliegue en múltiples plataformas

### 🐛 Correcciones de Bugs

- **Fix**: Import faltante de `os` en `test_config.py`
- **Fix**: Import faltante de `config` en scrapers específicos
- **Fix**: Signature de `simple_html()` en tests
- **Fix**: Keyword "remota" vs "remoto" en tests
- **Fix**: Doble return en múltiples scrapers

### 📦 Dependencias Añadidas

```txt
pytest==7.4.2
flake8==7.1.0
```

### 🚀 Instrucciones de Migración

#### Desde versión anterior:

1. **Actualizar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

2. **La base de datos se actualiza automáticamente** al arrancar (nueva tabla `last_scrape_jobs`)

3. **(Opcional) Crear `search_config.json`** para configuración dinámica:
   ```json
   {
     "SEARCH_TERMS": ["virtual assistant", "remote"],
     "KEYWORDS_REMOTE": ["remoto", "remote", "wfh"]
   }
   ```

4. **Variables de entorno opcionales**:
   ```env
   CHECK_INTERVAL_MINUTES=60
   ENABLED_PORTALS=getonboard,laborum,indeed
   ```

5. **Ejecutar tests**:
   ```bash
   pytest
   ```

### 📊 Estadísticas

- **Archivos modificados**: 15+
- **Nuevos archivos**: 8 (tests, CI, Docker, etc.)
- **Tests añadidos**: 6 casos de prueba
- **Vulnerabilidades corregidas**: 7 categorías
- **Líneas de código refactorizadas**: ~200

### 🎓 Recursos Adicionales

- Ver `DEVELOPMENT_GUIDE.md` para detalles de arquitectura
- Ver `TELEGRAM_SETUP.md` para configuración del bot
- Ver `.github/workflows/ci.yml` para CI/CD

---

**Autor**: Job Bot Development Team
**Fecha**: Marzo 2026
**Licencia**: Uso personal/educativo
