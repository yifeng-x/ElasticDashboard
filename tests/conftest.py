"""Run storage tests against disposable MySQL databases only."""

import os
import uuid
from contextlib import contextmanager

import pytest
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.schema import CreateSchema, DropSchema

from elastic_board.common.config import Settings, get_settings
from elastic_board.models import Base
from elastic_board.storage.mysql_store import MySQLEventStore


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch, tmp_path):
    # Never use a developer's .env for an integration test.
    monkeypatch.setitem(Settings.model_config, "env_file", tmp_path / ".env")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@contextmanager
def _test_engine(url):
    ca = os.getenv("DLROVER_MYSQL_SSL_CA")
    args = {"ssl_ca": ca, "ssl_verify_cert": True, "ssl_verify_identity": True} if ca else {}
    engine = create_engine(url, connect_args=args, hide_parameters=True)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def mysql_engine():
    if os.getenv("DLROVER_TEST_MYSQL") != "1":
        pytest.skip("Set DLROVER_TEST_MYSQL=1 and DLROVER_MYSQL_* for MySQL tests")

    url = URL.create(
        "mysql+pymysql",
        username=os.environ["DLROVER_MYSQL_USER"],
        password=os.environ["DLROVER_MYSQL_PASSWORD"],
        host=os.environ["DLROVER_MYSQL_HOST"],
        port=int(os.getenv("DLROVER_MYSQL_PORT", "3306")),
        database=os.environ["DLROVER_MYSQL_DATABASE"],
        query={"charset": "utf8mb4"},
    )
    name = "elastic_board_test_" + uuid.uuid4().hex
    with _test_engine(url) as admin:
        with admin.begin() as conn:
            conn.execute(CreateSchema(name))
        try:
            with _test_engine(url.set(database=name)) as engine:
                Base.metadata.create_all(engine)
                yield engine
        finally:
            with admin.begin() as conn:
                conn.execute(DropSchema(name))


@pytest.fixture
def store(mysql_engine):
    return MySQLEventStore(sessionmaker(mysql_engine, autoflush=False))


@pytest.fixture
def second_store(mysql_engine):
    """Use a separate connection pool against the same disposable database."""
    with _test_engine(mysql_engine.url) as engine:
        yield MySQLEventStore(sessionmaker(engine, autoflush=False))


@pytest.fixture
def serve():
    """Run the ASGI app on a real socket for collectors and loopback platform calls."""
    import socket
    import threading
    import time

    import uvicorn

    from elastic_board.api.server import create_app

    @contextmanager
    def start(service, task_sync=None):
        config = uvicorn.Config(
            create_app(service, task_sync=task_sync),
            log_config=None,
            access_log=False,
            ws="none",
            lifespan="on",
        )
        server = uvicorn.Server(config)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
            thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            thread.start()
            try:
                deadline = time.monotonic() + 5
                while not server.started:
                    if not thread.is_alive() or time.monotonic() >= deadline:
                        pytest.fail("Uvicorn failed to start")
                    time.sleep(0.01)
                yield f"http://127.0.0.1:{port}"
            finally:
                server.should_exit = True
                thread.join(timeout=10)
                assert not thread.is_alive()

    return start
