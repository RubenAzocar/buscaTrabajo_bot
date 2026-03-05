"""
Scraper para We Work Remotely
"""

import logging
from typing import Dict, List
from bs4 import BeautifulSoup
from .base_scraper import BaseScraper
from bot import config

logger = logging.getLogger(__name__)

class WeWorkRemotelyScraper(BaseScraper):
    def __init__(self):
        super().__init__("weworkremotely")
        self.base_url = "https://weworkremotely.com"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de We Work Remotely"""
        jobs = []
        try:
            # Categorías comunes para entry/junior remoto
            categories = [
                "/categories/remote-programming-jobs",
                "/categories/remote-customer-support-jobs",
                "/categories/remote-devops-sysadmin-jobs"
            ]

            for cat in categories:
                url = self.base_url + cat
                html = self.fetch_page(url)
                if not html:
                    continue

                soup = BeautifulSoup(html, "html.parser")
                job_sections = soup.find_all("section", class_="jobs")

                for section in job_sections:
                    job_items = section.find_all("li")
                    for item in job_items:
                        if "view-all" in item.get("class", []):
                            continue

                        links = item.find_all("a")
                        if not links:
                            continue

                        # El segundo enlace suele ser el del trabajo en sí
                        job_link = links[1] if len(links) > 1 else links[0]
                        url = self.base_url + job_link.get("href", "")

                        title_elem = item.find("span", class_="title")
                        company_elem = item.find("span", class_="company")
                        region_elem = item.find("span", class_="region")

                        if not title_elem:
                            continue

                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True) if company_elem else "No especificado"
                        location = region_elem.get_text(strip=True) if region_elem else "Remoto"

                        # Filtrar por términos de búsqueda
                        full_text = f"{title} {company} {location}".lower()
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
                            "salary": "",
                            "description": "",
                        }
                        jobs.append(job)
                        logger.info(f"Encontrada oferta en WWR: {title} - {company}")

        except Exception as e:
            logger.error(f"Error en WeWorkRemotely scraper: {str(e)}")

        return jobs
