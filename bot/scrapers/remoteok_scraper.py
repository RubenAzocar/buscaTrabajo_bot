"""
Scraper para Remote OK (usando su API pública)
"""

import logging
from typing import Dict, List
from .base_scraper import BaseScraper
import requests

logger = logging.getLogger(__name__)

class RemoteOKScraper(BaseScraper):
    def __init__(self):
        super().__init__("remoteok")
        self.api_url = "https://remoteok.com/api"

    def scrape(self) -> List[Dict]:
        """Obtiene ofertas de Remote OK vía API"""
        jobs = []
        try:
            # Remote OK requiere un User-Agent real o bloquea la API
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Accept": "application/json"
            }

            response = self.session.get(self.api_url, headers=headers, timeout=30)
            if response.status_code != 200:
                logger.error(f"Error accediendo a API de RemoteOK: {response.status_code}")
                return []

            data = response.json()

            # El primer elemento de RemoteOK API suele ser información legal/térmica, lo saltamos
            for item in data[1:]:
                title = item.get("position", "")
                company = item.get("company", "No especificado")
                url = item.get("url", "")
                location = item.get("location", "Remoto")
                description = item.get("description", "")

                if not title or not url:
                    continue

                # Filtrar
                full_text = f"{title} {company} {description}".lower()
                if not self.matches_search_terms(full_text):
                    continue

                job = {
                    "job_id": self.generate_job_id(title, company, url),
                    "title": title,
                    "company": company,
                    "location": location,
                    "url": url,
                    "portal": self.portal_name,
                    "remote": True,
                    "salary": item.get("salary", ""),
                    "description": description[:500] if description else "",
                }
                jobs.append(job)

            logger.info(f"Encontradas {len(jobs)} ofertas en RemoteOK")

        except Exception as e:
            logger.error(f"Error en RemoteOK scraper: {str(e)}")

        return jobs
