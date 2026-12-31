import os
import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_nexora.db"
os.environ["REDIS_URL"] = ""

from app.db.session import Base, engine
from app.main import app
from seed import seed


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed()
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_nexora.db"):
        try:
            os.remove("test_nexora.db")
        except OSError:
            pass


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def get_token(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]
