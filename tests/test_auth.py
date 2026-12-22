from flask import g
import pytest
from app import create_app
from extensions import db
from models import User
DATA = dict(full_name="Test User", email="t@example.com", phone="0771234567", address="Kotte", password="password123", confirm="password123")
@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "SQLALCHEMY_DATABASE_URI": "sqlite://", "WTF_CSRF_ENABLED": False})
    # The fixture keeps one app context open, so drop the cached login after each request.
    app.teardown_request(lambda error: g.pop("_login_user", None))
    with app.app_context():
        db.create_all(); yield app; db.session.remove()
def test_register_hashes_and_blocks_duplicates(app):
    c = app.test_client()
    assert c.post("/register", data=DATA).status_code == 302
    assert User.query.one().password_hash != DATA["password"]
    assert b"already registered" in c.post("/register", data=DATA).data
def test_dashboard_protected_and_login_works(app):
    c = app.test_client()
    assert c.get("/").status_code == 302
    c.post("/register", data=DATA)
    c.post("/login", data=DATA)
    assert b"Welcome, Test User" in c.get("/").data

def signed_in(app):
    c = app.test_client()
    c.post("/register", data=DATA)
    c.post("/login", data=DATA)
    return c
def test_logout_and_protection(app):
    c = signed_in(app)
    assert c.get("/profile").status_code == 200
    assert c.get("/logout").status_code == 405
    c.post("/logout")
    for url in ("/", "/profile"):
        assert "/login" in c.get(url).headers["Location"]
def test_bad_login_validation_and_open_redirect(app):
    c = app.test_client()
    assert b"Passwords must match" in c.post("/register", data={**DATA, "confirm": "x"}).data
    c.post("/register", data=DATA)
    assert b"incorrect" in c.post("/login", data={**DATA, "password": "wrong-password"}).data
    assert c.post("/login?next=//evil.example", data=DATA).headers["Location"] == "/"
def test_profile_update_rules(app):
    c = signed_in(app)
    new = {**DATA, "email": "new@example.com", "new_password": "", "confirm": ""}
    assert b"Enter your current password" in c.post("/profile", data=new).data
    assert c.post("/profile", data={**new, "current_password": DATA["password"]}).status_code == 302
    assert User.query.one().email == "new@example.com"
def test_admin_blocked_and_csrf_enforced(app):
    c = signed_in(app)
    User.query.one().role = "admin"; db.session.commit()
    assert c.get("/profile").status_code == 403
    app.config["WTF_CSRF_ENABLED"] = True
    assert c.post("/logout").status_code == 400
