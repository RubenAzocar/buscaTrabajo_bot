"""
Módulo para enviar notificaciones por Telegram usando Telegram Bot API
COMPLETAMENTE GRATUITO - Sin límites de mensajes
"""

import logging
from typing import Dict, List

from . import config
import requests
import time

logger = logging.getLogger(__name__)


class TelegramSender:
    def __init__(self):
        self.bot_token = config.TELEGRAM_BOT_TOKEN
        self.chat_id = config.TELEGRAM_CHAT_ID
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"

    def send_message(self, message: str) -> bool:
        """Envía un mensaje de texto por Telegram"""
        if not self.bot_token or not self.chat_id:
            logger.error("Configuración de Telegram incompleta")
            return False

        url = f"{self.api_url}/sendMessage"

        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown",
            "disable_web_page_preview": False,
        }

        try:
            response = requests.post(url, json=payload, timeout=30)

            if response.status_code == 200:
                logger.info(
                    f"Mensaje enviado exitosamente a Telegram chat {self.chat_id}"
                )
                return True
            else:
                if response.status_code == 404:
                    logger.error(
                        "Error 404 al enviar mensaje: revisa TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID"
                    )
                else:
                    logger.error(
                        f"Error al enviar mensaje a Telegram: {response.status_code} - {response.text}"
                    )
                # en caso de rate limit u otro, esperar un momento e intentar de nuevo una vez
                if response.status_code in (429, 500, 502, 503, 504):
                    logger.info("Reintentando envío en 5 segundos...")
                    time.sleep(5)
                    try:
                        response2 = requests.post(url, json=payload, timeout=30)
                        if response2.status_code == 200:
                            logger.info("Reintento exitoso")
                            return True
                    except Exception:
                        pass
                return False
        except Exception as e:
            logger.error(f"Excepción al enviar mensaje a Telegram: {str(e)}")
            return False

    def format_job_message(self, job: Dict) -> str:
        """Formatea la información de una oferta para Telegram con validación"""
        # validar campos obligatorios
        if not job.get("title") or not job.get("company") or not job.get("url"):
            logger.warning(
                "Oferta con campos obligatorios faltantes, no se puede formatear"
            )
            return ""

        message = f"🔔 *Nueva Oferta de Empleo*\n\n"
        message += f"*Título:* {self._escape_markdown(str(job['title']))}\n"
        message += f"*Empresa:* {self._escape_markdown(str(job['company']))}\n"

        if job.get("location"):
            message += f"*Ubicación:* {self._escape_markdown(str(job['location']))}\n"

        if job.get("salary"):
            message += f"*Salario:* {self._escape_markdown(str(job['salary']))}\n"

        if job.get("remote"):
            message += f"*Modalidad:* 🏠 Remoto\n"

        portal_name = str(job.get("portal", "desconocido")).upper()
        message += f"*Portal:* {portal_name}\n"
        message += f"\n*Link:* {job['url']}\n"

        if job.get("description"):
            # Limitar descripción a 200 caracteres
            desc = job["description"][:200]
            if len(job["description"]) > 200:
                desc += "..."
            message += f"\n_{self._escape_markdown(desc)}_"

        return message

    def _escape_markdown(self, text: str) -> str:
        """Escapa caracteres especiales para Markdown de Telegram"""
        # Caracteres que necesitan escape en Telegram Markdown
        special_chars = [
            "_",
            "*",
            "[",
            "]",
            "(",
            ")",
            "~",
            "`",
            ">",
            "#",
            "+",
            "-",
            "=",
            "|",
            "{",
            "}",
            ".",
            "!",
            "\\",
        ]

        for char in special_chars:
            text = text.replace(char, f"\\{char}")

        return text

    def send_job_notification(self, job: Dict) -> bool:
        """Envía una notificación de oferta de empleo"""
        message = self.format_job_message(job)
        return self.send_message(message)

    def send_batch_notification(self, jobs: List[Dict], max_jobs: int = 5) -> bool:
        """Envía notificación de múltiples ofertas"""
        if not jobs:
            return False

        if len(jobs) > max_jobs:
            # Si hay muchas ofertas, enviar resumen
            message = f"🔔 *{len(jobs)} Nuevas Ofertas de Empleo Encontradas*\n\n"

            for i, job in enumerate(jobs[:max_jobs], 1):
                title = self._escape_markdown(job["title"])
                company = self._escape_markdown(job["company"])
                portal = job["portal"]

                message += f"{i}\\. *{title}* en {company}\n"
                message += f"   Portal: {portal} \\| [Ver oferta]({job['url']})\n\n"

            if len(jobs) > max_jobs:
                message += f"\\.\\.\\. y {len(jobs) - max_jobs} ofertas más\\.\n"

            return self.send_message(message)
        else:
            # Enviar cada oferta individualmente
            success = True
            for job in jobs:
                if not self.send_job_notification(job):
                    success = False
            return success

    def send_summary(self, stats: Dict) -> bool:
        """Envía un resumen de estadísticas"""
        message = f"📊 *Resumen del Bot de Empleos*\n\n"
        message += f"Total de ofertas encontradas: {stats['total_jobs']}\n"
        message += f"Ofertas notificadas: {stats['notified']}\n"
        message += f"Ofertas pendientes: {stats['pending']}\n"
        message += f"Ofertas remotas: {stats['remote_jobs']}\n"

        return self.send_message(message)

    def test_connection(self) -> bool:
        """Prueba la conexión con el bot de Telegram"""
        if not self.bot_token:
            logger.error("TELEGRAM_BOT_TOKEN no configurado")
            return False

        url = f"{self.api_url}/getMe"

        try:
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                if data.get("ok"):
                    bot_info = data.get("result", {})
                    logger.info(f"Bot conectado: @{bot_info.get('username')}")
                    return True

            logger.error(f"Error al conectar con Telegram: {response.text}")
            return False
        except Exception as e:
            logger.error(f"Error al probar conexión con Telegram: {str(e)}")
            return False
