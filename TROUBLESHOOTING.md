# 🔧 Guía de Solución de Problemas

## Problemas Comunes y Soluciones

### 1. Error: "No module named 'dotenv'" o similar

**Problema:** Las dependencias de Python no están instaladas.

**Solución:**

1. Asegúrate de tener activado el entorno virtual:
   ```bash
   source venv/bin/activate  # Linux/Mac
   # .\venv\Scripts\activate  # Windows
   ```

2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. O usa el script automático (Linux/Mac):
   ```bash
   ./run.sh --config
   ```

### 2. Error al compilar lxml (Linux)

**Problema:** `Error: Please make sure the libxml2 and libxslt development packages are installed.`

**Solución en Kali/Debian/Ubuntu:**

```bash
sudo apt-get update
sudo apt-get install -y libxml2-dev libxslt-dev python3-dev
```

**Solución en Fedora/RHEL/CentOS:**

```bash
sudo dnf install libxml2-devel libxslt-devel python3-devel
```

Luego reinstala las dependencias:
```bash
pip install -r requirements.txt
```

### 3. Error: "externally-managed-environment"

**Problema:** Kali Linux y algunas distribuciones modernas no permiten instalar paquetes Python globalmente.

**Solución:** Usa un entorno virtual (recomendado):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Alternativa no recomendada:**
```bash
pip install --break-system-packages -r requirements.txt
```
> ⚠️ Esto puede causar conflictos en tu sistema.

### 4. Error 404 Telegram: "Not Found"

**Problema:** Las credenciales de Telegram no están configuradas correctamente en el archivo `.env`.

**Diagnóstico:**

```bash
./run.sh --config  # Linux/Mac
# o
python test_config.py
```

**Solución:**

1. Verifica que el archivo `.env` existe y tiene el formato correcto:
   ```env
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   TELEGRAM_CHAT_ID=123456789
   ```

2. Comprueba que el token es correcto:
   - Abre Telegram
   - Busca @BotFather
   - Envía `/token` para obtener tu token de bot

3. Verifica tu Chat ID:
   - Busca @userinfobot
   - Envía `/start`
   - Copia el ID que te devuelve

4. Lee la guía completa: [TELEGRAM_SETUP.md](TELEGRAM_SETUP.md)

### 5. Errores 403 Forbidden de Indeed/Glassdoor

**Problema:** Algunos portales bloquean el scraping.

**Explicación:** Esto es **comportamiento esperado**. Algunos sitios web tienen medidas anti-scraping que detectan y bloquean bots. El bot seguirá funcionando con los otros portales (LinkedIn, Laborum, etc.).

**No es necesario hacer nada.** Los logs simplemente informan que ese portal en particular no pudo ser consultado en ese ciclo.

### 6. Error 404 de GetOnBoard

**Problema:** GetOnBoard puede haber cambiado sus URLs o estructura del sitio.

**Explicación:** Los sitios web cambian frecuentemente. Si ves este error, significa que las URLs usadas por el scraper de GetOnBoard necesitan actualizarse.

**Solución temporal:** Deshabilita GetOnBoard mientras:

```env
# En .env
ENABLED_PORTALS=linkedin,laborum,computrabajo
```

### 7. "Python-dotenv could not parse statement"

**Problema:** El archivo `.env` tiene formato incorrecto.

**Solución:**

1. Verifica que cada línea sigue el formato `VARIABLE=valor`:
   ```env
   TELEGRAM_BOT_TOKEN=1234567890:ABC
   TELEGRAM_CHAT_ID=123456789
   ```

2. **NO incluyas**:
   - Comillas alrededor de los valores
   - Espacios alrededor del `=`
   - Comandos o código Python
   - Líneas con múltiples variables

3. Usa `.env.example` como referencia:
   ```bash
   cp .env.example .env
   # Luego edita .env con tus credenciales
   ```

### 8. El bot no encuentra ofertas

**Posibles causas:**

1. **Los términos de búsqueda son muy específicos**
   - Edita `search_config.json` con términos más generales

2. **Los portales están bloqueando**
   - Verifica los logs en `job_bot.log`
   - Espera unas horas y vuelve a intentar

3. **No hay ofertas nuevas**
   - El bot solo notifica ofertas **nuevas** desde el último ciclo
   - Borra `jobs.db` para resetear: `rm jobs.db`

### 9. Tests fallan

**Problema:** `pytest` reporta errores.

**Solución:**

1. Verifica que el entorno virtual está activo:
   ```bash
   source venv/bin/activate
   ```

2. Ejecuta tests con más detalle:
   ```bash
   python -m pytest -v
   ```

3. Revisa errores específicos y verifica la configuración:
   ```bash
   python test_config.py
   ```

### 10. No puedo activar el entorno virtual

**Error en Windows:** `cannot be loaded because running scripts is disabled`

**Solución:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\activate
```

**Error en Linux/Mac:** `-bash: venv/bin/activate: No such file or directory`

**Solución:**
```bash
# Verifica que el venv existe
ls -la venv/

# Si no existe, créalo
python3 -m venv venv

# Actívalo
source venv/bin/activate
```

## 🆘 Obtener Ayuda

Si ninguna de estas soluciones funciona:

1. **Revisa los logs:**
   ```bash
   tail -n 50 job_bot.log
   ```

2. **Ejecuta el diagnóstico:**
   ```bash
   ./run.sh --config
   # o
   python test_config.py
   ```

3. **Verifica versiones:**
   ```bash
   python --version  # Debe ser 3.8+
   pip list
   ```

4. **Limpia y reinstala:**
   ```bash
   # Borra el entorno virtual
   rm -rf venv/

   # Recrea todo
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Consulta la documentación:**
   - [README.md](README.md) - Guía principal
   - [TELEGRAM_SETUP.md](TELEGRAM_SETUP.md) - Configuración de Telegram
   - [DEVELOPMENT_GUIDE.md](DEVELOPMENT_GUIDE.md) - Guía de desarrollo
   - [QUICKSTART.md](QUICKSTART.md) - Guía rápida

## 📝 Reportar Problemas

Si encuentras un problema no documentado:

1. Guarda el output del error completo
2. Incluye la salida de `python --version` y `pip list`
3. Describe qué estabas intentando hacer
4. Menciona tu sistema operativo y versión
