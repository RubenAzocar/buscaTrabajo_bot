"""
Scraper para Arbeitnow (usa API pública)
"""

import logging
from typing import Dict, List
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)

class ArbeitnowScraper(BaseScraper):
    def __init__(self):
        super().__init__("arbeitnow")
        self.api_url = "https://www.arbeitnow.com/api/job-board-api"

    def scrape(self) -> List[Dict]:
        """Obtiene ofertas de Arbeitnow vía API"""
        jobs = []
        try:
            response = self.session.get(self.api_url, timeout=30)
            if response.status_code != 200:
                logger.error(f"Error accediendo a API de Arbeitnow: {response.status_code}")
                return []

            data = response.json()
            job_list = data.get("data", [])

            for item in job_list:
                title = item.get("title", "")
                company = item.get("company_name", "No especificado")
                url = item.get("url", "")
                location = item.get("location", "")
                remote = item.get("remote", False)

                if not title or not url:
                    continue

                # Filtrar
                full_text = f"{title} {company}".lower()
                if not self.matches_search_terms(full_text):
                    continue

                job = {
                    "job_id": self.generate_job_id(title, company, url),
                    "title": title,
                    "company": company,
                    "location": location,
                    "url": url,
                    "portal": self.portal_name,
                    "remote": remote,
                    "salary": "",
                    "description": "",
                }
                jobs.append(job)

            logger.info(f"Encontradas {len(jobs)} ofertas en Arbeitnow")

        except Exception as e:
            logger.error(f"Error en Arbeitnow scraper: {str(e)}")

        return jobs
