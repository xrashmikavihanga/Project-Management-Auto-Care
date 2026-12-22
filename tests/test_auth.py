import pytest
from app import create_app
from extensions import db
from models import User
DATA = dict(full_name="Test User", email="t@example.com", phone="0771234567", address="Kotte", password="password123", confirm="password123")
@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "SQLALCHEMY_DATABASE_URI": "sqlite://", "WTF_CSRF_ENABLED": False})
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
