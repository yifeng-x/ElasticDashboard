"""Deployment settings may be read without opening a MySQL connection."""

from elastic_board.common.config import Settings, get_settings


def test_settings_are_scoped_and_redacted():
    env = {
        "DLROVER_CLUSTER": "  c1 ",
        "DLROVER_LOW_CODE_MOCK": " TrUe ",
        "DLROVER_PROMETHEUS_TOKEN": "token-secret",
        "DLROVER_MYSQL_HOST": "db",
        "DLROVER_MYSQL_USER": "board",
        "DLROVER_MYSQL_PASSWORD": "db-secret",
        "DLROVER_MYSQL_DATABASE": "metrics",
    }
    settings = Settings.from_env(env)
    assert "db-secret" not in repr(settings)
    assert settings.cluster == "c1" and settings.low_code_mock
    assert "token-secret" not in settings.model_dump_json()
    assert not Settings.from_env({"DLROVER_LOW_CODE_MOCK": "1"}).low_code_mock


def test_dotenv_priority_and_redaction(tmp_path, monkeypatch):
    for name in ("CLUSTER", "MYSQL_PASSWORD", "MYSQL_PORT", "MYSQL_HOST", "PROMETHEUS_TOKEN"):
        monkeypatch.delenv("DLROVER_" + name, raising=False)
    (tmp_path / ".env").write_text(
        "DLROVER_CLUSTER=测试集群\n"
        "DLROVER_MYSQL_HOST=db-file\nDLROVER_MYSQL_PORT=3307\n"
        "DLROVER_MYSQL_DATABASE=board\nDLROVER_MYSQL_USER=user\n"
        "DLROVER_MYSQL_PASSWORD='test@# secret'\n"
        "DLROVER_PROMETHEUS_TOKEN=file-token\nAPI_BIND=127.0.0.1:8080\n",
        encoding="utf-8",
    )
    assert Settings().cluster == "测试集群"
    assert "file-token" not in repr(Settings())
    monkeypatch.setenv("DLROVER_CLUSTER", "container")
    assert Settings().cluster == "container"
    assert Settings(cluster="explicit").cluster == "explicit"
    assert Settings.from_env({}).cluster == ""


def test_platform_settings_cache_and_example_ignored(tmp_path, monkeypatch):
    monkeypatch.delenv("DLROVER_CLUSTER", raising=False)
    (tmp_path / ".env.example").write_text("DLROVER_CLUSTER=example\n")
    first = get_settings()
    assert first.cluster == ""
    (tmp_path / ".env").write_text("DLROVER_CLUSTER=local\n")
    assert get_settings() is first
    get_settings.cache_clear()
    assert get_settings().cluster == "local"
