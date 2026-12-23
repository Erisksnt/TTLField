import asyncio
import hashlib
import importlib
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import get_settings
from app.main import app
from app.models.invite import Invite
from app.models.user import User
from app.schemas.invite import InviteCreate
from app.services.invite_service import InviteService
from app.utils.dependencies import get_current_user


class FakeResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class FakeTransaction:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class FakeSession:
    def __init__(self, results=None):
        self.results = list(results or [])
        self.objects = []

    def begin(self):
        return FakeTransaction()

    async def execute(self, statement):
        return FakeResult(self.results.pop(0))

    async def commit(self):
        return None

    async def refresh(self, obj):
        if getattr(obj, "id", None) is None:
            obj.id = "generated-id"

    async def flush(self):
        for obj in self.objects:
            if isinstance(obj, User) and obj.id is None:
                obj.id = "generated-user-id"

    def add(self, obj):
        self.objects.append(obj)


def test_docs_are_disabled_outside_dev(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:password@localhost/db")
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    monkeypatch.setenv("TRACCAR_ADMIN_USER", "traccar-user")
    monkeypatch.setenv("TRACCAR_ADMIN_PASSWORD", "traccar-password")
    get_settings.cache_clear()

    import app.main as main_module

    main_module = importlib.reload(main_module)
    assert main_module.app.docs_url is None
    assert main_module.app.redoc_url is None
    assert main_module.app.openapi_url is None

    client = TestClient(main_module.app)
    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_public_registration_and_direct_user_creation_are_disabled():
    client = TestClient(app)
    assert client.post("/auth/register").status_code == 404
    assert client.post("/auth/users").status_code == 404


def test_mutating_position_requires_authentication():
    client = TestClient(app)
    response = client.post(
        "/positions",
        params={"technician_id": "tech", "device_id": "device"},
        json={"latitude": -23.0, "longitude": -46.0, "provider": "gps"},
    )
    assert response.status_code == 401


def test_mutating_position_forbids_viewer():
    client = TestClient(app)
    app.dependency_overrides[get_current_user] = lambda: User(
        id="viewer-id",
        email="viewer@example.com",
        username="viewer",
        hashed_password="hash",
        role="viewer",
        is_active=True,
    )
    try:
        response = client.post(
            "/positions",
            params={"technician_id": "tech", "device_id": "device"},
            json={"latitude": -23.0, "longitude": -46.0, "provider": "gps"},
        )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_invite_domain_and_hashing():
    with pytest.raises(ValidationError):
        InviteCreate(email="user@example.com")

    session = FakeSession()
    result = asyncio.run(
        InviteService.create_invite(
            session,
            email="user@totallinks.com.br",
            role="viewer",
            created_by="admin-id",
        )
    )
    invite = session.objects[0]
    assert invite.token_hash == hashlib.sha256(result["token"].encode()).hexdigest()
    assert result["token"] not in invite.token_hash
    assert invite.expires_at > datetime.utcnow()


def test_invite_acceptance_marks_used_and_creates_user_in_one_transaction():
    invite = Invite(
        id="invite-id",
        email="user@totallinks.com.br",
        token_hash=hashlib.sha256(b"invite-token").hexdigest(),
        role="viewer",
        expires_at=datetime.utcnow() + timedelta(hours=1),
        used_at=None,
        created_by="admin-id",
    )
    session = FakeSession(results=[invite, None])

    result = asyncio.run(
        InviteService.accept_invite(
            session,
            token="invite-token",
            username="new-user",
            password="Senha123",
            full_name="Novo Usuário",
        )
    )

    assert invite.used_at is not None
    assert result["role"] == "viewer"
    assert len(session.objects) == 1
    assert isinstance(session.objects[0], User)
