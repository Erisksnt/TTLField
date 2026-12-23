## backend/tests/conftest.py
import sys
import os
from pathlib import Path
import asyncio

sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Cliente de teste para FastAPI"""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_token(client):
    """Fixture para obter token de autenticação"""
    import uuid
    from sqlalchemy.future import select
    from app.database import AsyncSessionLocal
    from app.models.user import User
    from app.utils.security import hash_password
    from app.utils.jwt import create_access_token

    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "12345678"

    async def create_admin():
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(User).where(User.email == unique_email)
            )
            assert result.scalar_one_or_none() is None
            user = User(
                email=unique_email,
                username=username,
                hashed_password=hash_password(password),
                role="admin",
                is_active=True,
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            return create_access_token(
                data={
                    "sub": str(user.id),
                    "email": user.email,
                    "role": user.role,
                }
            )

    return asyncio.run(create_admin())