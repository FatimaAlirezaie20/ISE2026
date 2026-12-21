import pathlib
import re

import pytest

from app import create_app

TEMPLATES = pathlib.Path(__file__).parent.parent / "src" / "templates"


@pytest.fixture
def secure(app):
    app.config["CSRF_ENABLED"] = True
    return app.test_client()


def token(client):
    page = client.get("/login").get_data(as_text=True)
    return re.search(r'name="csrf_token" value="(\w+)"', page)[1]


def test_post_without_token_is_rejected(secure):
    assert secure.post("/login", data={}).status_code == 400


def test_post_with_wrong_token_is_rejected(secure):
    token(secure)
    assert secure.post("/login", data={"csrf_token": "bad"}).status_code == 400


def test_post_with_valid_token_works(secure):
    data = {"csrf_token": token(secure), "username": "x", "password": "y"}
    assert secure.post("/login", data=data).status_code == 200


def test_logged_in_changes_need_the_token(secure):
    assert secure.post("/profile", data={"full_name": "x"}).status_code == 400


def test_every_post_form_contains_the_token():
    for path in TEMPLATES.glob("*.html"):
        text = path.read_text(encoding="utf-8")
        assert text.count('method="post"') == text.count('name="csrf_token"'), path.name


def test_session_cookie_flags_and_timeout(app):
    assert app.config["SESSION_COOKIE_HTTPONLY"]
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["PERMANENT_SESSION_LIFETIME"].total_seconds() == 1800


def test_secure_cookie_flag_from_environment(monkeypatch):
    monkeypatch.setenv("COOKIE_SECURE", "1")
    assert create_app({"TESTING": True}).config["SESSION_COOKIE_SECURE"]


def test_database_path_can_be_set_from_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE", str(tmp_path / "x.sqlite"))
    assert create_app().config["DATABASE"] == str(tmp_path / "x.sqlite")


def test_production_requires_a_secret_key(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        create_app()


def test_unknown_page_shows_friendly_404(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert b"Page not found" in response.data