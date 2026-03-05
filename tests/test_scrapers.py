import pytest

from bot import config
from bot.scrapers.computrabajo_scraper import CompuTrabajoScraper
from bot.scrapers.getonboard_scraper import GetOnBoardScraper


def simple_html(title, company):
    # minimal structure for a job in computrabajo
    return f"""
    <article data-offer="1">
      <a class="js-o-link" href="/{title}">{title}</a>
      <a class="fc_base">{company}</a>
    </article>
    """


def test_computrabajo_scraper(monkeypatch, tmp_path):
    # make sure search terms match our fake title
    monkeypatch.setattr(config, "SEARCH_TERMS", ["mi trabajo"])
    html = simple_html("mi trabajo", "Empresa X")

    monkeypatch.setattr(
        CompuTrabajoScraper, "fetch_page", lambda self, url, params=None: html
    )
    scraper = CompuTrabajoScraper()
    jobs = scraper.scrape()
    assert isinstance(jobs, list)
    assert len(jobs) == 1
    job = jobs[0]
    assert job["title"].lower().startswith("mi trabajo")
    assert job["company"] == "Empresa X"


def test_getonboard_scraper(monkeypatch):
    monkeypatch.setattr(config, "SEARCH_TERMS", ["posicion remota"])
    html = """
    <div class="gb-results-list__item">
      <a class="gb-results-list__main-info" href="/oferta">Posicion Remota</a>
      <span class="gb-results-list__secondary-info">CompaniaY</span>
      <span class="gb-results-list__location">Remote</span>
    </div>
    """
    monkeypatch.setattr(
        GetOnBoardScraper, "fetch_page", lambda self, url, params=None: html
    )
    scraper = GetOnBoardScraper()
    jobs = scraper.scrape()
    assert jobs and jobs[0]["title"] == "Posicion Remota"
    assert jobs[0]["company"] == "CompaniaY"


# further tests could be added for other scrapers similarly
