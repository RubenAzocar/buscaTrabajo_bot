"""
Scraper para GetOnBoard
"""

import logging
from typing import Dict, List

from bs4 import BeautifulSoup

from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class GetOnBoardScraper(BaseScraper):
    def __init__(self):
        super().__init__("getonboard")
        self.base_url = "https://www.getonbrd.com"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de GetOnBoard"""
        jobs = []

        try:
            # GetOnBoard tiene URLs específicas para trabajos remotos
            search_urls = [
                f"{self.base_url}/empleos/programacion",
                f"{self.base_url}/empleos/tecnologia",
                f"{self.base_url}/trabajos-remotos",
            ]

            for search_url in search_urls:
                html = self.fetch_page(search_url)
                if not html:
                    continue

                soup = BeautifulSoup(html, "html.parser")

                # GetOnBoard usa cards para las ofertas
                job_cards = soup.find_all("div", class_="gb-results-list__item")

                for card in job_cards[:20]:  # Limitar a 20 ofertas por página
                    try:
                        title_elem = card.find("a", class_="gb-results-list__main-info")
                        if not title_elem:
                            continue

                        title = title_elem.get_text(strip=True)
                        url = self.base_url + title_elem.get("href", "")

                        company_elem = card.find(
                            "span", class_="gb-results-list__secondary-info"
                        )
                        company = (
                            company_elem.get_text(strip=True)
                            if company_elem
                            else "No especificado"
                        )

                        location_elem = card.find(
                            "span", class_="gb-results-list__location"
                        )
                        location = (
                            location_elem.get_text(strip=True) if location_elem else ""
                        )

                        # Verificar si cumple criterios
                        full_text = f"{title} {company} {location}".lower()
                        if not self.matches_search_terms(full_text):
                            continue

                        is_remote = (
                            self.is_remote_job(full_text)
                            or "remoto" in location.lower()
                        )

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
                            f"Encontrada oferta en GetOnBoard: {title} - {company}"
                        )

                    except Exception as e:
                        logger.error(f"Error procesando oferta en GetOnBoard: {str(e)}")
                        continue

        except Exception as e:
            logger.error(f"Error general en GetOnBoard scraper: {str(e)}")

        return jobs
