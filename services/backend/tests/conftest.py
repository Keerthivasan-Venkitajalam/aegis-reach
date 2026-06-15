"""
Pytest fixtures for Aegis-Reach backend tests.
Each test gets its own isolated SQLite database via the isolated_db fixture.
"""
import os
import sys
import pytest

# Ensure services/backend is on sys.path regardless of where pytest is invoked from
_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    """
    Per-test DB isolation:
    1. monkeypatch sets DATABASE_URL to a fresh tmp file
    2. reset_engine() disposes any existing engine so the next get_engine()
       picks up the new URL
    3. After the test, reset_engine() again to clean up
    """
    db_url = f"sqlite:///{tmp_path / 'test_aegis.db'}"
    monkeypatch.setenv("DATABASE_URL", db_url)

    # Import after setting env var so the lazy engine uses the right path
    from app.db import reset_engine
    reset_engine()  # dispose stale engine from previous test
    yield
    reset_engine()  # clean up after test
