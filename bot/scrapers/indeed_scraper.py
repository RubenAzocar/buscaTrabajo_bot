"""
Scraper para Indeed Chile
"""

import logging
import urllib.parse
from typing import Dict, List

from bot import config
from bs4 import BeautifulSoup

from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class IndeedScraper(BaseScraper):
    def __init__(self):
        super().__init__("indeed")
        self.base_url = "https://cl.indeed.com"

    def scrape(self) -> List[Dict]:
        """Scrape ofertas de Indeed"""
        jobs = []

        try:
            for term in config.SEARCH_TERMS:
                params = {
                    "q": term,
                    "l": "Chile",
                    "sc": "0kf:attr(DSQF7);",  # Remote jobs filter
                    "remotejob": "032b3046-06a3-4876-8dfd-474eb5e7ed11",
                }

                search_url = f"{self.base_url}/jobs"

                html = self.fetch_page(search_url, params)
                if not html:
                    continue

                soup = BeautifulSoup(html, "html.parser")

                # Indeed usa divs con class que contiene 'job_'
                job_cards = soup.find_all("div", class_="job_seen_beacon")
                if not job_cards:
                    job_cards = soup.find_all("a", class_="jcs-JobTitle")

                for card in job_cards[:15]:
                    try:
                        # Buscar el título
                        title_elem = card.find("h2", class_="jobTitle")
                        if not title_elem:
                            title_elem = card.find("a", class_="jcs-JobTitle")

                        if not title_elem:
                            continue

                        # El título puede estar en un span dentro del h2
                        title_span = title_elem.find("span", title=True)
                        title = (
                            title_span.get("title")
                            if title_span
                            else title_elem.get_text(strip=True)
                        )

                        # Obtener URL
                        link_elem = (
                            title_elem.find("a")
                            if title_elem.name != "a"
                            else title_elem
                        )
                        job_key = link_elem.get("data-jk", "") if link_elem else ""
                        url = f"{self.base_url}/viewjob?jk={job_key}" if job_key else ""

                        # Empresa
                        company_elem = card.find("span", class_="companyName")
                        company = (
                            company_elem.get_text(strip=True)
                            if company_elem
                            else "No especificado"
                        )

                        # Ubicación
                        location_elem = card.find("div", class_="companyLocation")
                        location = (
                            location_elem.get_text(strip=True)
                            if location_elem
                            else "Remote"
                        )

                        # Salario
                        salary_elem = card.find("div", class_="salary-snippet")
                        salary = salary_elem.get_text(strip=True) if salary_elem else ""

                        # Descripción breve
                        desc_elem = card.find("div", class_="job-snippet")
                        description = (
                            desc_elem.get_text(strip=True) if desc_elem else ""
                        )

                        full_text = (
                            f"{title} {company} {location} {description}".lower()
                        )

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
                            "description": description,
                        }

                        jobs.append(job)
                        logger.info(f"Encontrada oferta en Indeed: {title} - {company}")

                    except Exception as e:
                        logger.error(f"Error procesando oferta en Indeed: {str(e)}")
                        continue

        except Exception as e:
            logger.error(f"Error general en Indeed scraper: {str(e)}")

        return jobs
