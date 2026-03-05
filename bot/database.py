"""
Módulo de gestión de base de datos para almacenar ofertas de empleo
"""

import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

from . import config


class JobDatabase:
    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Inicializa la base de datos con las tablas necesarias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT,
                description TEXT,
                url TEXT NOT NULL,
                portal TEXT NOT NULL,
                salary TEXT,
                remote BOOLEAN,
                date_posted TEXT,
                date_found TEXT NOT NULL,
                notified BOOLEAN DEFAULT 0
            )
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_job_id ON jobs(job_id)
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_notified ON jobs(notified)
        """
        )

        # tabla para recordar qué IDs se encontraron en el último ciclo de scraping
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS last_scrape_jobs (
                job_id TEXT PRIMARY KEY
            )
        """
        )

        conn.commit()
        conn.close()

    def job_exists(self, job_id: str) -> bool:
        """Verifica si una oferta ya existe en la base de datos"""
        # Use context manager to ensure connection closes automatically
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM jobs WHERE job_id = ?", (job_id,))
            exists = cursor.fetchone() is not None
        return exists

    def add_job(self, job: Dict) -> bool:
        """Agrega una nueva oferta a la base de datos"""
        if self.job_exists(job["job_id"]):
            return False

        # context manager guarantees commit/rollback and close
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO jobs (
                        job_id, title, company, location, description,
                        url, portal, salary, remote, date_posted, date_found
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        job["job_id"],
                        job["title"],
                        job["company"],
                        job.get("location", ""),
                        job.get("description", ""),
                        job["url"],
                        job["portal"],
                        job.get("salary", ""),
                        job.get("remote", False),
                        job.get("date_posted", ""),
                        datetime.now().isoformat(),
                    ),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def mark_as_notified(self, job_id: str):
        """Marca una oferta como notificada"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE jobs SET notified = 1 WHERE job_id = ?", (job_id,))

    def get_unnotified_jobs(self) -> List[Dict]:
        """Obtiene todas las ofertas que no han sido notificadas"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM jobs
                WHERE notified = 0
                ORDER BY date_found DESC
            """
            )
            jobs = [dict(row) for row in cursor.fetchall()]
        return jobs

    def get_stats(self) -> Dict:
        """Obtiene estadísticas de la base de datos"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM jobs")
            total = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM jobs WHERE notified = 1")
            notified = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM jobs WHERE remote = 1")
            remote = cursor.fetchone()[0]
        return {
            "total_jobs": total,
            "notified": notified,
            "pending": total - notified,
            "remote_jobs": remote,
        }

    def get_all_jobs(self, limit: int = 100) -> List[Dict]:
        """Obtiene una lista de todos los trabajos almacenados"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM jobs ORDER BY date_found DESC LIMIT ?", (limit,)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_job_by_id(self, id: int) -> Optional[Dict]:
        """Obtiene un trabajo por su ID de base de datos"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE id = ?", (id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    # --- nueva funcionalidad para registrar último ciclo de scraping ---
    def get_last_scraped_job_ids(self) -> set:
        """Recupera el conjunto de job_id almacenados en la última ejecución"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT job_id FROM last_scrape_jobs")
            return {row[0] for row in cursor.fetchall()}

    def update_last_scraped_jobs(self, job_ids: List[str]):
        """Reemplaza los contenidos de last_scrape_jobs por la lista dada"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM last_scrape_jobs")
            cursor.executemany(
                "INSERT OR IGNORE INTO last_scrape_jobs(job_id) VALUES(?)",
                [(jid,) for jid in job_ids],
            )
