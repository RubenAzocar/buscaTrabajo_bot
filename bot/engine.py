"""
Bot de Búsqueda de Empleos
Script principal que coordina el scraping, almacenamiento y notificaciones
"""

import logging
import time
from datetime import datetime
from typing import Dict, List

# Importar módulos del proyecto
from . import config

# schedule es opcional: si no está instalado el bot funcionará en modo "run_once"
try:
    import schedule
except ImportError:
    schedule = None

import threading
import concurrent.futures
from .database import JobDatabase
from .scrapers import (
    CompuTrabajoScraper,
    GetOnBoardScraper,
    GlassdoorScraper,
    IndeedScraper,
    LaborumScraper,
    LinkedInScraper,
    WeWorkRemotelyScraper,
    RemoteOKScraper,
    ArbeitnowScraper,
)
from .telegram import TelegramSender

# Configurar logging con rotación de archivo para evitar logs gigantes
from logging.handlers import RotatingFileHandler

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

file_handler = RotatingFileHandler(
    "job_bot.log", maxBytes=5 * 1024 * 1024, backupCount=3
)
file_handler.setFormatter(formatter)

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(stream_handler)

# otros módulos usarán logging.getLogger(__name__)


class JobBot:
    def __init__(self):
        self.db = JobDatabase()
        self.telegram = TelegramSender()
        self.scrapers = self.initialize_scrapers()
        self._lock = threading.Lock()
        logger.info("JobBot inicializado con notificaciones por Telegram")

    def initialize_scrapers(self) -> List:
        """Inicializa todos los scrapers de portales"""
        available = {
            "getonboard": GetOnBoardScraper,
            "laborum": LaborumScraper,
            "computrabajo": CompuTrabajoScraper,
            "linkedin": LinkedInScraper,
            "indeed": IndeedScraper,
            "glassdoor": GlassdoorScraper,
            "weworkremotely": WeWorkRemotelyScraper,
            "remoteok": RemoteOKScraper,
            "arbeitnow": ArbeitnowScraper,
        }
        scrapers = []
        for key in config.ENABLED_PORTALS:
            cls = available.get(key)
            if cls:
                scrapers.append(cls())
            else:
                logger.warning(f"Portal '{key}' no reconocido, se omite")
        logger.info(f"Inicializados {len(scrapers)} scrapers")
        return scrapers

    def scrape_all_portals(self) -> List[Dict]:
        """Ejecuta todos los scrapers y recopila ofertas.

        Utiliza un ThreadPool para lanzar cada scraper en paralelo y
        reduce el tiempo total de ejecución.
        """
        all_jobs = []
        logger.info("Iniciando scraping de todos los portales...")

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=len(self.scrapers)
        ) as executor:
            future_to_scraper = {
                executor.submit(scraper.scrape): scraper for scraper in self.scrapers
            }

            for future in concurrent.futures.as_completed(future_to_scraper):
                scraper = future_to_scraper[future]
                try:
                    jobs = future.result()
                    all_jobs.extend(jobs)
                    logger.info(
                        f"Encontradas {len(jobs)} ofertas en {scraper.portal_name}"
                    )
                except Exception as e:
                    logger.error(f"Error en scraper {scraper.portal_name}: {e}")

        logger.info(
            f"Scraping completado. Total de ofertas encontradas: {len(all_jobs)}"
        )
        return all_jobs

    def process_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Procesa ofertas y las almacena en la base de datos"""
        new_jobs = []

        for job in jobs:
            try:
                if self.db.add_job(job):
                    new_jobs.append(job)
                    logger.info(
                        f"Nueva oferta agregada: {job['title']} - {job['company']}"
                    )
            except Exception as e:
                logger.error(f"Error procesando oferta: {str(e)}")
                continue

        logger.info(f"Procesadas {len(new_jobs)} ofertas nuevas")
        return new_jobs

    def send_notifications(self, jobs: List[Dict]):
        """Envía notificaciones de nuevas ofertas por Telegram"""
        if not jobs:
            logger.info("No hay ofertas nuevas para notificar")
            return

        logger.info(f"Enviando notificaciones de {len(jobs)} ofertas por Telegram...")

        try:
            # Enviar notificaciones (máximo 5 por lote)
            success = self.telegram.send_batch_notification(jobs, max_jobs=5)

            if success:
                # Marcar ofertas como notificadas
                for job in jobs:
                    self.db.mark_as_notified(job["job_id"])
                logger.info(
                    f"Notificaciones enviadas exitosamente para {len(jobs)} ofertas"
                )
            else:
                logger.error("Error al enviar notificaciones por Telegram")

        except Exception as e:
            logger.error(f"Error enviando notificaciones: {str(e)}")

    def run_cycle(self):
        """Ejecuta un ciclo completo de búsqueda"""
        # previene ejecución simultánea
        if not self._lock.acquire(blocking=False):
            logger.warning("Otro ciclo aún está en ejecución; omitiendo esta ejecución")
            return

        logger.info("=" * 60)
        logger.info("INICIANDO CICLO DE BÚSQUEDA")
        logger.info(f"Fecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)

        try:
            # 1. Scrapear todos los portales
            jobs = self.scrape_all_portals()

            # 1b. determinar qué ofertas se encontraron en este ciclo
            current_ids = {job["job_id"] for job in jobs}
            last_ids = self.db.get_last_scraped_job_ids()

            # 2. Procesar y almacenar ofertas nuevas (según la BD)
            new_jobs = self.process_jobs(jobs)

            # 3. Filtrar para evitar notificar ofertas que ya estaban
            #    en el ciclo anterior (aunque se agreguen ahora por limpieza)
            jobs_to_notify = [job for job in new_jobs if job["job_id"] not in last_ids]

            # 4. Enviar notificaciones sólo si hay elementos distintos al
            #    último scraping
            if jobs_to_notify:
                self.send_notifications(jobs_to_notify)

            # 5. Actualizar conjunto de IDs para el siguiente ciclo
            self.db.update_last_scraped_jobs(list(current_ids))

            # 6. Mostrar estadísticas
            stats = self.db.get_stats()
            logger.info(f"Estadísticas: {stats}")

            logger.info("Ciclo de búsqueda completado exitosamente")

        except Exception as e:
            logger.error(f"Error en ciclo de búsqueda: {str(e)}")

        finally:
            self._lock.release()

        logger.info("=" * 60)

    def start_monitoring(self):
        """Inicia el monitoreo continuo de ofertas"""
        logger.info("Iniciando monitoreo continuo de ofertas de empleo...")
        logger.info(f"Intervalo de revisión: {config.CHECK_INTERVAL_MINUTES} minutos")

        # Ejecutar inmediatamente al iniciar
        self.run_cycle()

        if schedule is None:
            logger.warning(
                "schedule no instalado, el bot no podrá programar ciclos automáticos"
            )
            logger.info(
                "Ejecución única completada. Usa --once en cada ejecución o instala schedule en un entorno virtual."
            )
            return

        # Programar ejecuciones periódicas
        schedule.every(config.CHECK_INTERVAL_MINUTES).minutes.do(self.run_cycle)

        logger.info("Bot en ejecución. Presiona Ctrl+C para detener.")

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Revisar cada minuto si hay tareas pendientes
        except KeyboardInterrupt:
            logger.info("Bot detenido por el usuario")

    def run_once(self):
        """Ejecuta el bot una sola vez (útil para pruebas)"""
        logger.info("Ejecutando bot en modo de una sola vez...")
        self.run_cycle()

        # Enviar resumen
        stats = self.db.get_stats()
        self.telegram.send_summary(stats)


def main():
    """Función principal"""
    import sys

    bot = JobBot()

    # Verificar argumentos de línea de comandos
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        bot.run_once()
    else:
        bot.start_monitoring()


if __name__ == "__main__":
    main()
