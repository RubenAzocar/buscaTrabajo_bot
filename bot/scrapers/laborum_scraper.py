"""
Scraper para Laborum Chile
"""

import logging
import urllib.parse
from typing import Dict, List

from bot import config
from bs4 import BeautifulSoup

from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class LaborumScraper(BaseScraper):
    def __init__(self):
        super().__init__("laborum")
        self.base_url = "https://www.laborum.cl"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de Laborum"""
        jobs = []

        try:
            for term in config.SEARCH_TERMS:
                params = {"search": term, "tipo": "remoto"}

                search_url = f"{self.base_url}/empleos-busqueda"
                query_string = urllib.parse.urlencode(params)
                full_url = f"{search_url}?{query_string}"

                html = self.fetch_page(full_url)
                if not html:
                    continue

                soup = BeautifulSoup(html, "html.parser")

                # Laborum usa diferentes estructuras, buscar ofertas
                job_listings = soup.find_all("article", class_="aviso")
                if not job_listings:
                    job_listings = soup.find_all("div", class_="aviso-item")

                for listing in job_listings[:15]:
                    try:
                        title_elem = listing.find("a", class_="aviso__titulo")
                        if not title_elem:
                            title_elem = listing.find("h2")

                        if not title_elem:
                            continue

                        title = title_elem.get_text(strip=True)
                        url = title_elem.get("href", "")

                        if not url.startswith("http"):
                            url = self.base_url + url

                        company_elem = listing.find("p", class_="aviso__empresa")
                        if not company_elem:
                            company_elem = listing.find("span", class_="empresa")
                        company = (
                            company_elem.get_text(strip=True)
                            if company_elem
                            else "No especificado"
                        )

                        location_elem = listing.find("span", class_="aviso__ubicacion")
                        location = (
                            location_elem.get_text(strip=True) if location_elem else ""
                        )

                        full_text = f"{title} {company} {location}".lower()

                        if not self.matches_search_terms(full_text):
                            continue

                        is_remote = self.is_remote_job(full_text)

                        job = {
                            "job_id": self.generate_job_id(title, company, url),
                            "title": title,
                            "company": company,
                            "location": location,
                            "url": url,
                            "portal": self.portal_name,
                            "remote": is_remote,
                            "salary": "",
                            "description": "",
                        }

                        jobs.append(job)
                        logger.info(
                            f"Encontrada oferta en Laborum: {title} - {company}"
                        )

                    except Exception as e:
                        logger.error(f"Error procesando oferta en Laborum: {str(e)}")
                        continue

        except Exception as e:
            logger.error(f"Error general en Laborum scraper: {str(e)}")

        return jobs
