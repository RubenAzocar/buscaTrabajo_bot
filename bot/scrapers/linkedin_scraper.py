"""
Scraper para LinkedIn
Nota: LinkedIn requiere autenticación para scraping efectivo.
Esta implementación básica puede tener limitaciones.
"""

import logging
import urllib.parse
from typing import Dict, List

from bot import config
from bs4 import BeautifulSoup

from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class LinkedInScraper(BaseScraper):
    def __init__(self):
        super().__init__("linkedin")
        self.base_url = "https://www.linkedin.com"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de LinkedIn (limitado sin autenticación)"""
        jobs = []

        try:
            # LinkedIn es más restrictivo, se recomienda usar su API oficial
            # Esta implementación usa los términos configurados, unidos con OR
            keywords = " OR ".join(config.SEARCH_TERMS)
            search_params = {
                "keywords": keywords,
                "location": "Chile",
                "f_WT": "2",  # Remote
                "f_AL": "true",  # Easy Apply
            }

            search_url = f"{self.base_url}/jobs/search"
            query_string = urllib.parse.urlencode(search_params)
            full_url = f"{search_url}?{query_string}"

            html = self.fetch_page(full_url)
            if not html:
                logger.warning(
                    "No se pudo obtener datos de LinkedIn (puede requerir autenticación)"
                )
                return jobs

            soup = BeautifulSoup(html, "html.parser")

            # LinkedIn usa diferentes estructuras según si estás autenticado
            job_cards = soup.find_all("div", class_="base-card")
            if not job_cards:
                job_cards = soup.find_all("li", class_="jobs-search__results-list")

            for card in job_cards[:10]:
                try:
                    title_elem = card.find("h3", class_="base-search-card__title")
                    if not title_elem:
                        title_elem = card.find("a", class_="job-card-list__title")

                    if not title_elem:
                        continue

                    title = title_elem.get_text(strip=True)

                    link_elem = card.find("a", class_="base-card__full-link")
                    if not link_elem:
                        link_elem = title_elem
                    url = link_elem.get("href", "") if link_elem else ""

                    company_elem = card.find("h4", class_="base-search-card__subtitle")
                    if not company_elem:
                        company_elem = card.find(
                            "a", class_="job-card-container__company-name"
                        )
                    company = (
                        company_elem.get_text(strip=True)
                        if company_elem
                        else "No especificado"
                    )

                    location_elem = card.find(
                        "span", class_="job-search-card__location"
                    )
                    location = (
                        location_elem.get_text(strip=True)
                        if location_elem
                        else "Remote"
                    )

                    full_text = f"{title} {company} {location}".lower()

                    if not self.matches_search_terms(full_text):
                        continue

                    # LinkedIn filtrado ya es por remote
                    is_remote = True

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
                    logger.info(f"Encontrada oferta en LinkedIn: {title} - {company}")

                except Exception as e:
                    logger.error(f"Error procesando oferta en LinkedIn: {str(e)}")
                    continue

        except Exception as e:
            logger.error(f"Error general en LinkedIn scraper: {str(e)}")

        logger.info(f"LinkedIn scraper completado. Se encontraron {len(jobs)} ofertas.")
        return jobs
