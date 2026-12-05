import os

os.environ["DATABASE_URL"] = "sqlite:///./test_careerpilot.db"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["GEMINI_API_KEY"] = ""
os.environ["UPLOAD_DIR"] = "test_uploads"

import pytest
from fastapi.testclient import TestClient

import app.models  # noqa: E402,F401
from app.database.session import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_client(client):
    res = client.post("/api/auth/register", json={"full_name": "Test User", "email": "t@example.com", "password": "password123"})
    client.headers.update({"Authorization": f"Bearer {res.json()['access_token']}"})
    return client
