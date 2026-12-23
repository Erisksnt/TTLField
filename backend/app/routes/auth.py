## backend/app/routes/auth.py
from fastapi import APIRouter, Depends, HTTPException, status, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.user import UserLogin, TokenResponse, TokenRefresh
from app.schemas.invite import InviteAccept, InviteCreate, InviteResponse
from app.services.auth_service import AuthService
from app.services.invite_service import InviteService
from app.utils.jwt import verify_token
from app.services.logout_service import LogoutService
from app.utils.rate_limit import limiter
from app.models.user import User
from app.utils.dependencies import get_current_user, require_roles
import logging

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(
    request: Request,
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """Fazer login e obter tokens"""
    try:
        tokens = await AuthService.login(db, credentials)
        return tokens
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Erro ao fazer login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao fazer login",
        )


@router.post("/refresh", response_model=TokenResponse)
@limiter.limit("5/minute")
async def refresh_token(
    request: Request,
    refresh_token: TokenRefresh,
    db: AsyncSession = Depends(get_db),
):
    """Renovar access token usando refresh token"""
    try:
        payload = verify_token(refresh_token.refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido",
            )
        
        user_id = payload.get("sub")
        tokens = await AuthService.refresh_access_token(db, user_id)
        return tokens
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Erro ao renovar token: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Erro ao renovar token",
        )


@router.post("/invites", response_model=InviteResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/hour")
async def create_invite(
    request: Request,
    invite_create: InviteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    """Criar convite de uso único para um e-mail da empresa."""
    try:
        return await InviteService.create_invite(
            db,
            email=invite_create.email,
            role=invite_create.role,
            created_by=current_user.id,
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Erro ao criar convite: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao criar convite",
        )


@router.post("/invites/accept", response_model=dict)
@limiter.limit("3/hour")
async def accept_invite(
    request: Request,
    invite_accept: InviteAccept,
    db: AsyncSession = Depends(get_db),
):
    """Aceitar convite e criar a conta em uma única transação."""
    try:
        return await InviteService.accept_invite(
            db,
            token=invite_accept.token,
            username=invite_accept.username,
            password=invite_accept.password,
            full_name=invite_accept.full_name,
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Erro ao aceitar convite: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao aceitar convite",
        )


@router.get("/me", response_model=dict)
async def read_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """
    Obter informações do usuário autenticado.

    Antes, esta rota só decodificava o JWT e devolvia {"id", "email"}
    (o token nunca carregava full_name/username) - por isso o header do
    frontend sempre caia no fallback do e-mail, mesmo quando o usuário
    tinha um nome cadastrado. Agora busca o usuário completo no banco.
    """
    return {
        "id": current_user.id,
        "email": current_user.email,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at,
        "last_login": current_user.last_login,
    }


@router.post("/logout", status_code=status.HTTP_200_OK)
@limiter.limit("10/minute")
async def logout(
    request: Request,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Fazer logout (revogar token atual)
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token não fornecido",
        )
    
    token = authorization.split(" ")[1]
    
    # Revogar token
    success = await LogoutService.revoke_token(db, token)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )
    
    return {"message": "Logout realizado com sucesso"}