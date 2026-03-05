"""
Script de prueba para verificar la configuración
"""

import logging
import os
import sys

from dotenv import load_dotenv

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def test_imports():
    """Prueba que todos los módulos se pueden importar"""
    logger.info("Verificando importaciones de módulos...")
    try:
        import bs4
        import requests

        # schedule se usa solo para monitorización continua
        try:
            import schedule
        except ImportError:
            logger.warning(
                "⚠️  schedule no está instalado; el bot funcionará en modo --once"
            )

        logger.info("✅ Todas las dependencias principales están instaladas")
        return True
    except ImportError as e:
        logger.error(f"❌ Error de importación: {e}")
        logger.error("Ejecuta: pip install -r requirements.txt")
        return False


def test_config():
    """Prueba la configuración del bot"""
    logger.info("\nVerificando archivo de configuración...")
    try:
        import config

        # Verificar Telegram config
        if not config.TELEGRAM_BOT_TOKEN:
            logger.warning("⚠️  TELEGRAM_BOT_TOKEN no configurado en .env")
        else:
            logger.info("✅ TELEGRAM_BOT_TOKEN configurado")

        if not config.TELEGRAM_CHAT_ID:
            logger.warning("⚠️  TELEGRAM_CHAT_ID no configurado en .env")
        else:
            logger.info(f"✅ TELEGRAM_CHAT_ID configurado: {config.TELEGRAM_CHAT_ID}")

        # Verificar términos de búsqueda
        logger.info(f"✅ Términos de búsqueda: {', '.join(config.SEARCH_TERMS[:3])}...")
        # Si existe el archivo search_config.json debería poder leerse sin error
        try:
            import json

            if os.path.exists("search_config.json"):
                with open("search_config.json", "r", encoding="utf-8") as f:
                    json.load(f)
                logger.info("✅ search_config.json válido")
        except Exception as e:
            logger.warning(f"⚠️  Error leyendo search_config.json: {e}")

        # Verificar portales habilitados y URLs válidos
        logger.info(f"✅ Portales habilitados: {', '.join(config.ENABLED_PORTALS)}")
        for portal, url in config.PORTALS.items():
            from urllib.parse import urlparse

            parsed = urlparse(url)
            if parsed.scheme in ("http", "https") and parsed.netloc:
                logger.info(f"  ✅ {portal}: URL válido")
            else:
                logger.warning(f"  ⚠️ {portal}: URL inválido o inseguro")

        return True
    except Exception as e:
        logger.error(f"❌ Error al cargar configuración: {e}")
        return False


def test_database():
    """Prueba la conexión a la base de datos"""
    logger.info("\nVerificando base de datos...")
    try:
        from database import JobDatabase

        db = JobDatabase()
        stats = db.get_stats()
        logger.info(f"✅ Base de datos conectada")
        logger.info(f"   Ofertas totales: {stats['total_jobs']}")
        logger.info(f"   Ofertas notificadas: {stats['notified']}")
        logger.info(f"   Ofertas pendientes: {stats['pending']}")
        return True
    except Exception as e:
        logger.error(f"❌ Error con base de datos: {e}")
        return False


def test_telegram():
    """Prueba la conexión con Telegram Bot (sin enviar mensaje)"""
    logger.info("\nVerificando configuración de Telegram...")
    try:
        import config
        from telegram_sender import TelegramSender

        telegram = TelegramSender()

        if not config.TELEGRAM_BOT_TOKEN:
            logger.warning("⚠️  Configuración de Telegram incompleta")
            logger.info("   Para configurar Telegram:")
            logger.info("   1. Habla con @BotFather en Telegram")
            logger.info("   2. Crea un bot con /newbot")
            logger.info("   3. Copia el token a tu archivo .env")
            logger.info("   4. Obtén tu chat_id hablando con @userinfobot")
            return False

        # Probar conexión con el bot
        if telegram.test_connection():
            logger.info("✅ Bot de Telegram conectado correctamente")
            if config.TELEGRAM_CHAT_ID:
                logger.info(f"✅ Chat ID configurado: {config.TELEGRAM_CHAT_ID}")
            else:
                logger.warning("⚠️  TELEGRAM_CHAT_ID no configurado")
            return True
        else:
            logger.error("❌ No se pudo conectar con el bot de Telegram")
            return False

    except Exception as e:
        logger.error(f"❌ Error con Telegram: {e}")
        return False


def test_send_test_message():
    """Envía un mensaje de prueba real"""
    logger.info("\n¿Deseas enviar un mensaje de prueba a Telegram? (s/n): ")
    response = input().lower().strip()

    if response == "s":
        try:
            from telegram_sender import TelegramSender

            telegram = TelegramSender()
            message = "🤖 Mensaje de prueba del Bot de Búsqueda de Empleos\n\nSi recibes este mensaje, la configuración es correcta! ✅"

            logger.info("Enviando mensaje de prueba...")
            success = telegram.send_message(message)

            if success:
                logger.info("✅ Mensaje enviado exitosamente!")
                return True
            else:
                logger.error("❌ Error al enviar mensaje")
                return False
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            return False
    else:
        logger.info("Prueba de mensaje omitida")
        return True


def main():
    """Ejecuta todas las pruebas"""
    logger.info("=" * 60)
    logger.info("🔍 VERIFICACIÓN DE CONFIGURACIÓN DEL BOT")
    logger.info("=" * 60)

    results = []

    # Cargar variables de entorno
    load_dotenv()

    # Ejecutar pruebas
    results.append(("Dependencias", test_imports()))
    results.append(("Configuración", test_config()))
    results.append(("Base de datos", test_database()))
    results.append(("Telegram", test_telegram()))

    # Si todo está bien, ofrecer enviar mensaje de prueba
    if all(r[1] for r in results):
        results.append(("Mensaje de prueba", test_send_test_message()))

    # Resumen
    logger.info("\n" + "=" * 60)
    logger.info("📊 RESUMEN DE PRUEBAS")
    logger.info("=" * 60)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name}: {status}")

    logger.info("=" * 60)

    if all(r[1] for r in results):
        logger.info("\n✅ ¡Todo listo! Puedes ejecutar el bot con: python main.py")
    else:
        logger.warning(
            "\n⚠️  Hay problemas con la configuración. Revisa los errores arriba."
        )

    return all(r[1] for r in results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
    sys.exit(0 if success else 1)
