from pathlib import Path

import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, URL, text
from sqlalchemy.orm import Session

from backend.app.main import app
from backend.app.database import get_db


@pytest.fixture(scope="session")
def test_engine():

    env_path = (
        Path(__file__).resolve().parents[1]
        / ".env.test"
    )

    config = dotenv_values(env_path)

    if (
        config.get("DB_NAME") != "finops_ai_test"
        or config.get("DB_USER") != "finops_test"
    ):
        raise RuntimeError(
            "Unsafe testing database configuration"
        )

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=config["DB_USER"],
        password=config["DB_PASSWORD"],
        host=config["DB_HOST"],
        port=int(config["DB_PORT"]),
        database=config["DB_NAME"]
    )

    engine = create_engine(
        database_url,
        pool_pre_ping=True
    )

    try:
        with engine.connect() as connection:
            database, user = connection.execute(
                text(
                    "SELECT current_database(), current_user"
                )
            ).one()

            if (
                database != "finops_ai_test"
                or user != "finops_test"
            ):
                raise RuntimeError(
                    "Unsafe database connection"
                )

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def client(test_engine):

    with test_engine.connect() as connection:

        transaction = connection.begin()

        def override_get_db():
            with Session(
                bind=connection,
                join_transaction_mode="create_savepoint"
            ) as session:
                yield session

        app.dependency_overrides[get_db] = override_get_db

        try:
            with TestClient(app) as test_client:
                yield test_client

        finally:
            app.dependency_overrides.pop(get_db, None)

            if transaction.is_active:
                transaction.rollback()