import os

import pytest
from sqlalchemy import inspect

from frame2prompt.database import create_database_engine, upgrade_database


def test_alembic_upgrade_creates_core_schema(tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migrated.db'}"
    upgrade_database(database_url)
    engine = create_database_engine(database_url)
    inspector = inspect(engine)
    assert {"projects", "media_assets", "processing_jobs", "scenes", "prompt_versions"} <= set(
        inspector.get_table_names()
    )
    with engine.connect() as connection:
        version = connection.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one()
        assert version == "20260712_01"
    engine.dispose()


def test_alembic_upgrade_creates_core_schema_in_postgresql() -> None:
    database_url = os.getenv("FRAME2PROMPT_TEST_POSTGRES_URL")
    if not database_url:
        pytest.skip("FRAME2PROMPT_TEST_POSTGRES_URL is not configured")
    upgrade_database(database_url)
    engine = create_database_engine(database_url)
    inspector = inspect(engine)
    assert {"projects", "media_assets", "processing_jobs", "scenes", "prompt_versions"} <= set(
        inspector.get_table_names()
    )
    with engine.connect() as connection:
        version = connection.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one()
        assert version == "20260712_01"
    engine.dispose()
