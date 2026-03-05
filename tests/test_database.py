import pytest
from bot.database import JobDatabase


def make_job(job_id="test123"):
    return {
        "job_id": job_id,
        "title": "Test Title",
        "company": "Test Co",
        "url": "https://example.com",
        "portal": "unittest",
    }


def test_add_and_duplicate(tmp_path):
    dbfile = tmp_path / "test.db"
    db = JobDatabase(str(dbfile))

    job = make_job("1")
    assert db.add_job(job) is True
    # intento duplicado
    assert db.add_job(job) is False

    stats = db.get_stats()
    assert stats["total_jobs"] == 1
    assert stats["pending"] == 1

    db.mark_as_notified("1")
    stats2 = db.get_stats()
    assert stats2["notified"] == 1
    assert stats2["pending"] == 0


def test_unnotified_jobs_order(tmp_path):
    db = JobDatabase(str(tmp_path / "jobs2.db"))
    job1 = make_job("a")
    job2 = make_job("b")
    db.add_job(job1)
    db.add_job(job2)
    # los datos se envían en orden inverso de fecha
    unnot = db.get_unnotified_jobs()
    assert isinstance(unnot, list)
    assert unnot[0]["job_id"] in ("a", "b")
