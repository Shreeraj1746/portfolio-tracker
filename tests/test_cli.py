from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import app.cli as cli
from app import create_app


class _SessionContext:
    def __init__(self, session_obj: object) -> None:
        self._session_obj = session_obj

    def __enter__(self) -> object:
        return self._session_obj

    def __exit__(self, exc_type, exc, tb) -> bool:
        _ = (exc_type, exc, tb)
        return False


def test_cli_help_exits_zero() -> None:
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["--help"])
    assert excinfo.value.code == 0


def test_run_subcommand_calls_uvicorn_with_defaults(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_run(app_path: str, host: str, port: int, reload: bool) -> None:
        captured["app_path"] = app_path
        captured["host"] = host
        captured["port"] = port
        captured["reload"] = reload

    import uvicorn

    monkeypatch.setattr(uvicorn, "run", fake_run)
    cli.main(["run"])

    assert captured == {
        "app_path": "app.main:app",
        "host": "127.0.0.1",
        "port": 8000,
        "reload": False,
    }


def test_create_user_subcommand_routes_to_management_logic(monkeypatch, capsys) -> None:
    sentinel_db = object()
    calls: dict[str, object] = {}

    def fake_init_db() -> None:
        calls["init_db"] = True

    def fake_create_user(db, username: str) -> int:
        calls["db"] = db
        calls["username"] = username
        return 42

    monkeypatch.setattr(cli, "init_db", fake_init_db)
    monkeypatch.setattr(cli, "SessionLocal", lambda: _SessionContext(sentinel_db))
    monkeypatch.setattr(cli, "create_user", fake_create_user)

    cli.main(["create-user", "--username", "admin"])

    output = capsys.readouterr().out
    assert "Created user id=42 username=admin" in output
    assert calls == {"init_db": True, "db": sentinel_db, "username": "admin"}


def test_purge_subcommand_routes_to_management_logic(monkeypatch, capsys) -> None:
    sentinel_db = object()
    calls: dict[str, object] = {}

    def fake_init_db() -> None:
        calls["init_db"] = True

    def fake_purge(db, older_than_days: int | None) -> int:
        calls["db"] = db
        calls["older_than_days"] = older_than_days
        return 3

    monkeypatch.setattr(cli, "init_db", fake_init_db)
    monkeypatch.setattr(cli, "SessionLocal", lambda: _SessionContext(sentinel_db))
    monkeypatch.setattr(cli, "purge_archived_assets", fake_purge)

    cli.main(["purge-archived-assets", "--older-than-days", "30"])

    output = capsys.readouterr().out
    assert "Deleted 3 archived asset(s)" in output
    assert calls == {"init_db": True, "db": sentinel_db, "older_than_days": 30}


def test_create_app_resolves_template_and_static_paths_from_package(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = create_app(enable_startup_init=False)

    template_search_path = app.state.templates.env.loader.searchpath[0]
    assert Path(template_search_path).is_absolute()
    assert Path(template_search_path).name == "templates"

    static_route = next(route for route in app.routes if getattr(route, "name", "") == "static")
    assert Path(static_route.app.directory).is_absolute()
    assert Path(static_route.app.directory).name == "static"

    with TestClient(app) as client:
        login = client.get("/login")
        static_file = client.get("/static/main.css")

    assert login.status_code == 200
    assert static_file.status_code == 200
