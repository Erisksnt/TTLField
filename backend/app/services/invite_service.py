from datetime import datetime, timedelta
import hashlib
import secrets

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invite import Invite
from app.models.user import User
from app.utils.security import hash_password


INVITE_TTL_HOURS = 48


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class InviteService:
    @staticmethod
    async def create_invite(
        db: AsyncSession,
        email: str,
        role: str,
        created_by: str,
    ) -> dict:
        token = secrets.token_urlsafe(32)
        invite = Invite(
            email=email,
            token_hash=_hash_token(token),
            role=role,
            expires_at=datetime.utcnow() + timedelta(hours=INVITE_TTL_HOURS),
            created_by=created_by,
        )
        db.add(invite)
        await db.commit()
        await db.refresh(invite)

        return {
            "id": invite.id,
            "email": invite.email,
            "role": invite.role,
            "expires_at": invite.expires_at,
            "token": token,
        }

    @staticmethod
    async def accept_invite(
        db: AsyncSession,
        token: str,
        username: str,
        password: str,
        full_name: str | None,
    ) -> dict:
        token_hash = _hash_token(token)

        async with db.begin():
            result = await db.execute(
                select(Invite)
                .where(Invite.token_hash == token_hash)
                .with_for_update()
            )
            invite = result.scalar_one_or_none()

            if (
                invite is None
                or invite.used_at is not None
                or invite.expires_at <= datetime.utcnow()
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Convite inválido, expirado ou já utilizado",
                )

            result = await db.execute(
                select(User).where(
                    (User.email == invite.email) | (User.username == username)
                )
            )
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="E-mail ou username já cadastrado",
                )

            user = User(
                email=invite.email,
                username=username,
                hashed_password=hash_password(password),
                full_name=full_name,
                role=invite.role,
                is_active=True,
            )
            invite.used_at = datetime.utcnow()
            db.add(user)
            await db.flush()

        return {"id": user.id, "email": user.email, "role": user.role}
