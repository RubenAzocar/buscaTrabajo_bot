import hashlib

import pytest

from bot.scrapers.base_scraper import BaseScraper
from bot import config


class DummyScraper(BaseScraper):
    def __init__(self):
        super().__init__("dummy")

    def scrape(self):
        return []


def test_generate_job_id_consistent():
    s = DummyScraper()
    id1 = s.generate_job_id("a", "b", "c")
    id2 = s.generate_job_id("a", "b", "c")
    assert id1 == id2
    # should be md5 of concatenated string
    expected = hashlib.md5("dummy:a:b:c".encode()).hexdigest()
    assert id1 == expected


def test_matches_search_terms_and_remote():
    s = DummyScraper()
    sample = "esta es una oferta de virtual assistant remoto"
    assert s.matches_search_terms(sample)
    assert s.is_remote_job(sample)
    # keywords independientes
    assert not s.matches_search_terms("no coincidence here")
    assert not s.is_remote_job("en la oficina")
