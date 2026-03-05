"""
Módulo base para scrapers
"""

import hashlib
import logging
import time
from typing import Dict, List, Optional

from bot import config
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import ipaddress
import socket

logger = logging.getLogger(__name__)


class BaseScraper:
    def __init__(self, portal_name: str):
        self.portal_name = portal_name
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": config.USER_AGENT})

    def generate_job_id(self, title: str, company: str, url: str) -> str:
        """Genera un ID único para una oferta de empleo"""
        if not title or not company or not url:
            raise ValueError("title, company y url son obligatorios")
        unique_string = f"{self.portal_name}:{title}:{company}:{url}"
        return hashlib.md5(unique_string.encode()).hexdigest()

    def is_remote_job(self, text: str) -> bool:
        """Verifica si una oferta es remota basándose en el texto"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in config.KEYWORDS_REMOTE)

    def matches_search_terms(self, text: str) -> bool:
        """Verifica si el texto contiene alguno de los términos de búsqueda"""
        text_lower = text.lower()
        return any(term.lower() in text_lower for term in config.SEARCH_TERMS)

    def fetch_page(self, url: str, params: Optional[Dict] = None) -> str:
        """Obtiene el contenido HTML de una página con validación de URL"""
        # validar que el URL tenga esquema y dominio correcto (anti-SSRF)
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            logger.error(f"Esquema de URL no permitido: {parsed.scheme}")
            return ""

        hostname = parsed.hostname
        if not hostname:
            logger.error(f"URL inválida o sin hostname: {url}")
            return ""

        # Prevenir ataques SSRF bloqueando resolución a IPs locales/privadas
        try:
            ip_addr = socket.gethostbyname(hostname)
            ip = ipaddress.ip_address(ip_addr)
            if ip.is_loopback or ip.is_private or ip.is_reserved or ip.is_multicast:
                logger.error(f"Acceso bloqueado a dirección IP privada/local: {ip_addr}")
                return ""
        except Exception as e:
            # Si no se puede resolver el host, permitimos que requests lo maneje o falle
            pass

        try:
            response = self.session.get(
                url, params=params, timeout=config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            time.sleep(config.DELAY_BETWEEN_REQUESTS)
            return response.text
        except requests.RequestException as e:
            logger.error(f"Error al obtener {url}: {str(e)}")
            return ""

    def scrape(self) -> List[Dict]:
        """Método que debe implementar cada scraper específico"""
        raise NotImplementedError("Cada scraper debe implementar el método scrape()")
