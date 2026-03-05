"""
Scraper para Glassdoor
"""

import logging
import urllib.parse
from typing import Dict, List

from bot import config
from bs4 import BeautifulSoup

from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class GlassdoorScraper(BaseScraper):
    def __init__(self):
        super().__init__("glassdoor")
        self.base_url = "https://www.glassdoor.com"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de Glassdoor"""
        jobs = []

        try:
            # Glassdoor requiere configuración específica y puede bloquear scrapers
            # reutilizar términos de búsqueda configurados
            for term in config.SEARCH_TERMS:
                params = {
                    "keyword": term,
                    "location": "Chile",
                    "remoteWorkType": "1",  # Remote only
                }

                # Glassdoor tiene diferentes URLs según la región
                search_url = f"{self.base_url}/Job/chile-{urllib.parse.quote(term)}-jobs-SRCH_IL.0,5_IN40_KO6,{6+len(term)}.htm"

                html = self.fetch_page(search_url, params)
                if not html:
                    logger.warning(
                        f"No se pudo obtener datos de Glassdoor para '{term}'"
                    )
                    continue

                soup = BeautifulSoup(html, "html.parser")

                # Glassdoor usa articles o li para job cards
                job_cards = soup.find_all("li", class_="react-job-listing")
                if not job_cards:
                    job_cards = soup.find_all(
                        "article", attrs={"data-test": "jobListing"}
                    )

                for card in job_cards[:10]:
                    try:
                        title_elem = card.find("a", class_="jobLink")
                        if not title_elem:
                            title_elem = card.find("a", attrs={"data-test": "job-link"})

                        if not title_elem:
                            continue

                        title = title_elem.get_text(strip=True)
                        url = title_elem.get("href", "")

                        if url and not url.startswith("http"):
                            url = self.base_url + url

                        company_elem = card.find("div", class_="employerName")
                        if not company_elem:
                            company_elem = card.find(
                                "span", attrs={"data-test": "employer-name"}
                            )
                        company = (
                            company_elem.get_text(strip=True)
                            if company_elem
                            else "No especificado"
                        )

                        location_elem = card.find("span", class_="location")
                        if not location_elem:
                            location_elem = card.find(
                                "div", attrs={"data-test": "emp-location"}
                            )
                        location = (
                            location_elem.get_text(strip=True)
                            if location_elem
                            else "Remote"
                        )

                        salary_elem = card.find("span", class_="salaryText")
                        salary = salary_elem.get_text(strip=True) if salary_elem else ""

                        full_text = f"{title} {company} {location}".lower()

                        if not self.matches_search_terms(full_text):
                            continue

                        is_remote = (
                            self.is_remote_job(full_text)
                            or "remote" in location.lower()
                        )

                        job = {
                            "job_id": self.generate_job_id(title, company, url),
                            "title": title,
                            "company": company,
                            "location": location,
                            "url": url,
                            "portal": self.portal_name,
                            "remote": is_remote,
                            "salary": salary,
                            "description": "",
                        }

                        jobs.append(job)
                        logger.info(
                            f"Encontrada oferta en Glassdoor: {title} - {company}"
                        )

                    except Exception as e:
                        logger.error(f"Error procesando oferta en Glassdoor: {str(e)}")
                        continue

        except Exception as e:
            logger.error(f"Error general en Glassdoor scraper: {str(e)}")

        logger.info(
            f"Glassdoor scraper completado. Se encontraron {len(jobs)} ofertas."
        )
        return jobs
