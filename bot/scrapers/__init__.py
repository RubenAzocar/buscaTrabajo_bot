"""
Inicialización del módulo de scrapers
"""
from .computrabajo_scraper import CompuTrabajoScraper
from .getonboard_scraper import GetOnBoardScraper
from .glassdoor_scraper import GlassdoorScraper
from .indeed_scraper import IndeedScraper
from .laborum_scraper import LaborumScraper
from .linkedin_scraper import LinkedInScraper
from .weworkremotely_scraper import WeWorkRemotelyScraper
from .remoteok_scraper import RemoteOKScraper
from .arbeitnow_scraper import ArbeitnowScraper

__all__ = [
    'GetOnBoardScraper',
    'LaborumScraper',
    'CompuTrabajoScraper',
    'LinkedInScraper',
    'IndeedScraper',
    'GlassdoorScraper',
    'WeWorkRemotelyScraper',
    'RemoteOKScraper',
    'ArbeitnowScraper'
]
