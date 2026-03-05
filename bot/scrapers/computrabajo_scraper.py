"""
Scraper para CompuTrabajo Chile
"""

import logging
import urllib.parse
from typing import Dict, List

from bot import config
from bs4 import BeautifulSoup

from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class CompuTrabajoScraper(BaseScraper):
    def __init__(self):
        super().__init__("computrabajo")
        self.base_url = "https://www.computrabajo.cl"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de CompuTrabajo"""
        jobs = []

        try:
            # utilizar los términos definidos en configuración global
            for term in config.SEARCH_TERMS:
                params = {"q": term, "of": "remoto"}

                search_url = f"{self.base_url}/trabajo-de-{urllib.parse.quote(term)}"

                html = self.fetch_page(search_url, params)
                if not html:
                    continue

                soup = BeautifulSoup(html, "html.parser")

                # CompuTrabajo usa articles para ofertas
                job_listings = soup.find_all("article", attrs={"data-offer": True})
                if not job_listings:
                    job_listings = soup.find_all("div", class_="BoxCenter")

                for listing in job_listings[:15]:
                    try:
                        title_elem = listing.find("a", class_="js-o-link")
                        if not title_elem:
                            title_elem = listing.find("h2")

                        if not title_elem:
                            continue

                        title = title_elem.get_text(strip=True)
                        url = title_elem.get("href", "")

                        if url and not url.startswith("http"):
                            url = self.base_url + url

                        company_elem = listing.find("a", class_="fc_base")
                        if not company_elem:
                            company_elem = listing.find("span", class_="company")
                        company = (
                            company_elem.get_text(strip=True)
                            if company_elem
                            else "No especificado"
                        )

                        location_elem = listing.find("p", class_="fs13")
                        location = (
                            location_elem.get_text(strip=True) if location_elem else ""
                        )

                        salary_elem = listing.find("span", class_="tag")
                        salary = salary_elem.get_text(strip=True) if salary_elem else ""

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
                            "salary": salary,
                            "description": "",
                        }

                        jobs.append(job)
                        logger.info(
                            f"Encontrada oferta en CompuTrabajo: {title} - {company}"
                        )

                    except Exception as e:
                        logger.error(
                            f"Error procesando oferta en CompuTrabajo: {str(e)}"
                        )
                        continue

        except Exception as e:
            logger.error(f"Error general en CompuTrabajo scraper: {str(e)}")

        return jobs
