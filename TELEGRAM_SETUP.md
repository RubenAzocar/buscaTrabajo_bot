# 📱 Guía Completa: Configuración de Telegram Bot

Esta guía te mostrará paso a paso cómo configurar un bot de Telegram para recibir notificaciones de ofertas de empleo. **Es COMPLETAMENTE GRATIS y sin límites de mensajes.**

## 🎯 ¿Por qué Telegram?

✅ **Completamente gratuito** - Sin costos, sin límites de mensajes
✅ **Fácil de configurar** - Solo 5 minutos
✅ **API simple** - Sin necesidad de verificación empresarial
✅ **Sin límites** - Envía todos los mensajes que necesites
✅ **Notificaciones instantáneas** - Recibe alertas en tiempo real

## 📋 Lo que Necesitas

- Una cuenta de Telegram (descarga desde [telegram.org](https://telegram.org))
- 5 minutos de tu tiempo
- ¡Eso es todo!

## 🚀 Configuración Paso a Paso

### Paso 1: Crear tu Bot de Telegram

1. **Abre Telegram** en tu teléfono o computadora

2. **Busca a BotFather**
   - En la barra de búsqueda, escribe: `@BotFather`
   - Es el bot oficial de Telegram para crear bots (tiene una palomita azul de verificación)

3. **Inicia una conversación con BotFather**
   - Haz clic en "Start" o envía `/start`

4. **Crea un nuevo bot**
   - Envía el comando: `/newbot`

5. **Elige un nombre para tu bot**
   - BotFather te preguntará: "Alright, a new bot. How are we going to call it?"
   - Escribe un nombre descriptivo, por ejemplo: `Job Search Alerts`

6. **Elige un username para tu bot**
   - BotFather te preguntará por un username
   - Debe terminar en `bot`, por ejemplo: `jobsearch_alerts_bot`
   - **IMPORTANTE:** Este username debe ser único en Telegram

7. **¡Obtén tu Token!**
   - BotFather te responderá con un mensaje que contiene tu **token**
   - Se verá algo así: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`
   - **¡Guarda este token! Lo necesitarás para el archivo `.env`**

### Paso 2: Obtener tu Chat ID

Para que el bot pueda enviarte mensajes, necesita conocer tu Chat ID:

#### Opción A: Usando @userinfobot (Más Fácil)

1. **Busca a @userinfobot** en Telegram
2. Haz clic en "Start" o envía `/start`
3. El bot te responderá con tu información, incluyendo tu **Chat ID**
4. Se verá como un número: `123456789`
5. **Guarda este número**

#### Opción B: Usando tu propio bot

1. **Busca tu bot** en Telegram (el username que creaste)
2. Haz clic en "Start" o envía cualquier mensaje
3. **Abre tu navegador** y ve a:
   ```
   https://api.telegram.org/bot<TU_TOKEN>/getUpdates
   ```
   Reemplaza `<TU_TOKEN>` con el token que obtuviste de BotFather

4. Verás una respuesta JSON, busca el campo `"chat":{"id":123456789}`
5. Ese número `123456789` es tu **Chat ID**

### Paso 3: Configurar las Variables de Entorno

1. **Abre tu carpeta del proyecto** `job_bot`

2. **Copia el archivo de ejemplo**
   ```bash
   copy .env.example .env
   ```

3. **Edita el archivo `.env`** con un editor de texto:
   ```env
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   TELEGRAM_CHAT_ID=123456789
   ```

   Reemplaza:
   - `TELEGRAM_BOT_TOKEN`: El token que te dio BotFather
   - `TELEGRAM_CHAT_ID`: Tu Chat ID (el número que obtuviste)

4. **Guarda el archivo**

### Paso 4: Probar la Configuración

1. **Ejecuta el script de prueba:**
   ```bash
   python test_config.py
   ```

2. El script verificará:
   - ✅ Dependencias instaladas
   - ✅ Configuración de Telegram
   - ✅ Conexión con el bot
   - ✅ Base de datos

3. **Envía un mensaje de prueba:**
   - Cuando el script pregunte si quieres enviar un mensaje de prueba, escribe `s`
   - Deberías recibir un mensaje en Telegram de tu bot

4. **Si todo funciona:**
   ```
   ✅ ¡Todo listo! Puedes ejecutar el bot con: python main.py
   ```

## 📝 Ejemplo Completo

### Conversación con BotFather:

```
Tú: /newbot

BotFather: Alright, a new bot. How are we going to call it?
           Please choose a name for your bot.

Tú: Job Search Alerts

BotFather: Good. Now let's choose a username for your bot.
           It must end in `bot`.

Tú: jobsearch_ruben_bot

BotFather: Done! Congratulations on your new bot. You will find it at
           t.me/jobsearch_ruben_bot. You can now add a description...

           Use this token to access the HTTP API:
           1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

### Tu archivo `.env`:

```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=987654321
```

## 🔧 Comandos Útiles de BotFather

| Comando | Descripción |
|---------|-------------|
| `/newbot` | Crear un nuevo bot |
| `/mybots` | Ver tus bots existentes |
| `/token` | Regenerar el token de un bot |
| `/setdescription` | Cambiar la descripción del bot |
| `/setabouttext` | Cambiar el texto "About" |
| `/deletebot` | Eliminar un bot |

## 🔒 Seguridad

### Buenas Prácticas:

✅ **Mantén tu token seguro**
- Nunca compartas tu token públicamente
- No lo subas a GitHub (usa `.gitignore`)
- Si lo expones accidentalmente, regenera uno nuevo con `/token`

✅ **Chat ID privado**
- Tu Chat ID es personal, no lo compartas
- Solo tu bot puede enviarte mensajes

✅ **Archivo `.env`**
- Asegúrate de que `.env` esté en `.gitignore`
- No lo incluyas en repositorios públicos

### Si expones tu token:

1. Habla con @BotFather
2. Envía `/mybots`
3. Selecciona tu bot
4. Selecciona "API Token"
5. Selecciona "Revoke current token"
6. Actualiza el nuevo token en tu `.env`

## 🎨 Personaliza tu Bot (Opcional)

### Agregar foto de perfil:

1. Habla con @BotFather
2. Envía `/mybots`
3. Selecciona tu bot
4. Selecciona "Edit Bot"
5. Selecciona "Edit Botpic"
6. Envía una imagen

### Agregar descripción:

1. Habla con @BotFather
2. Envía `/setdescription`
3. Selecciona tu bot
4. Escribe: "Bot automático para notificaciones de ofertas de empleo"

### Agregar comandos:

1. Habla con @BotFather
2. Envía `/setcommands`
3. Selecciona tu bot
4. Envía:
   ```
   start - Iniciar el bot
   help - Mostrar ayuda
   ```

## 📱 Formato de Notificaciones

Las notificaciones que recibirás se verán así:

```
🔔 Nueva Oferta de Empleo

Título: Virtual Assistant - Remote
Empresa: Tech Company SA
Ubicación: Remote - Chile
Modalidad: 🏠 Remoto
Portal: INDEED

Link: https://cl.indeed.com/...

Descripción: We are looking for a virtual assistant...
```

## 🐛 Solución de Problemas

### Error: "Unauthorized"

**Causa:** Token inválido o mal copiado

**Solución:**
1. Verifica que copiaste el token completo (sin espacios)
2. Regenera el token con @BotFather usando `/token`
3. Actualiza el `.env` con el nuevo token

### Error: "Chat not found"

**Causa:** Chat ID incorrecto o bot no iniciado

**Solución:**
1. Verifica que el Chat ID sea correcto
2. Asegúrate de haber enviado `/start` a tu bot
3. Obtén nuevamente tu Chat ID con @userinfobot

### No recibo mensajes

**Posibles causas:**
1. No iniciaste el bot (envía `/start` a tu bot)
2. Chat ID incorrecto
3. Token inválido
4. El bot fue bloqueado

**Solución:**
1. Busca tu bot en Telegram
2. Haz clic en "Start" o "Restart"
3. Ejecuta `python test_config.py` para verificar
4. Intenta enviar un mensaje de prueba

### Error: "Bot token not found"

**Causa:** Archivo `.env` no configurado

**Solución:**
1. Asegúrate de que el archivo `.env` existe
2. Verifica que tiene las variables correctas
3. No uses comillas alrededor de los valores

### El test_config.py no encuentra el token

**Causa:** Variables de entorno no cargadas

**Solución:**
1. Verifica que el archivo se llama `.env` (no `.env.txt`)
2. Está en el directorio correcto (`job_bot/`)
3. Reinstala python-dotenv: `pip install python-dotenv`

## 🆚 Telegram vs WhatsApp

| Característica | Telegram | WhatsApp Business API |
|----------------|----------|----------------------|
| **Costo** | 🟢 Gratis | 🟡 1000 msg/mes gratis, luego pago |
| **Configuración** | 🟢 5 minutos | 🔴 Requiere Meta Business |
| **Límites** | 🟢 Sin límites | 🟡 Límites según plan |
| **Verificación** | 🟢 No requiere | 🔴 Requiere verificación |
| **API** | 🟢 Muy simple | 🟡 Más compleja |

## ✅ Checklist de Verificación

Antes de ejecutar el bot, asegúrate de:

- [ ] Crear bot con @BotFather
- [ ] Guardar el token del bot
- [ ] Obtener tu Chat ID
- [ ] Copiar `.env.example` a `.env`
- [ ] Configurar `TELEGRAM_BOT_TOKEN` en `.env`
- [ ] Configurar `TELEGRAM_CHAT_ID` en `.env`
- [ ] Enviar `/start` a tu bot en Telegram
- [ ] Ejecutar `python test_config.py`
- [ ] Recibir mensaje de prueba exitosamente

## 🎯 Próximos Pasos

Una vez configurado:

1. **Modo de prueba:**
   ```bash
   python main.py --once
   ```
   Ejecuta una búsqueda y verás los resultados

2. **Modo continuo:**
   ```bash
   python main.py
   ```
   El bot monitoreará ofertas cada 60 minutos

3. **Detener el bot:**
   - Presiona `Ctrl+C`

## 📚 Recursos Adicionales

- [Documentación oficial de Telegram Bot API](https://core.telegram.org/bots/api)
- [Bot FAQ de Telegram](https://core.telegram.org/bots/faq)
- [Ejemplos de bots](https://core.telegram.org/bots/samples)

## 💡 Tips Adicionales

### Recibir notificaciones en un grupo:

1. Crea un grupo en Telegram
2. Agrega tu bot al grupo
3. Envía un mensaje en el grupo
4. Obtén el Chat ID del grupo (será negativo, ej: `-123456789`)
5. Usa ese Chat ID en `.env`

### Múltiples destinatarios:

Para enviar a varias personas, puedes:
1. Crear un grupo y agregar a todos
2. O modificar el código para tener múltiples Chat IDs

### Personalizar mensajes:

Edita el archivo [telegram_sender.py](telegram_sender.py) para cambiar el formato de los mensajes.

---

**¿Listo para empezar?** 🚀

Ejecuta:
```bash
python test_config.py
```

Y sigue las instrucciones. ¡Deberías recibir tu primera notificación en Telegram en menos de 5 minutos!

**¡Buena suerte con tu búsqueda de empleo!** 🎯
