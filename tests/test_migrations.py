import os

import pytest
from sqlalchemy import inspect

import frame2prompt.database as database
from frame2prompt.database import create_database_engine, migration_root, upgrade_database


def test_alembic_upgrade_creates_core_schema(tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migrated.db'}"
    upgrade_database(database_url)
    engine = create_database_engine(database_url)
    inspector = inspect(engine)
    assert {"projects", "media_assets", "processing_jobs", "scenes", "prompt_versions"} <= set(
        inspector.get_table_names()
    )
    assert "reference_image_path" in {column["name"] for column in inspector.get_columns("scenes")}
    with engine.connect() as connection:
        version = connection.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one()
        assert version == "20260713_01"
    engine.dispose()


def test_migration_root_supports_container_working_directory(monkeypatch, tmp_path) -> None:
    (tmp_path / "migrations").mkdir()
    (tmp_path / "alembic.ini").touch()
    fake_package = tmp_path / "site-packages" / "frame2prompt" / "database.py"
    fake_package.parent.mkdir(parents=True)
    fake_package.touch()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(database, "__file__", str(fake_package))
    assert migration_root() == tmp_path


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
        assert version == "20260713_01"
    engine.dispose()
