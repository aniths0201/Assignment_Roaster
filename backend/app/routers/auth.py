import logging
import secrets
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.auth.jwt import verify_password, hash_password, create_access_token, create_refresh_token, decode_token
from app.auth.oauth import get_google_auth_url, exchange_google_code, get_google_user_info
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.schemas.auth import RegisterRequest, Token, RefreshRequest
from app.schemas.user import UserResponse, UserUpdate

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(req: RegisterRequest, db: Session = Depends(get_db)) -> User:
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(
        email=req.email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("New user registered: %s", user.email)
    return user


@router.post("/login", response_model=Token)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not user.hashed_password or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token_str = create_refresh_token({"sub": str(user.id)})
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db_token = RefreshToken(user_id=user.id, token=refresh_token_str, expires_at=expires_at)
    db.add(db_token)
    db.commit()
    return Token(access_token=access_token, refresh_token=refresh_token_str)


@router.post("/refresh", response_model=Token)
async def refresh_token(req: RefreshRequest, db: Session = Depends(get_db)) -> Token:
    payload = decode_token(req.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token == req.refresh_token,
        RefreshToken.revoked == False,  # noqa: E712
    ).first()
    if not db_token or db_token.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Refresh token expired or revoked")
    db_token.revoked = True
    db.commit()
    user_id = payload.get("sub")
    new_access = create_access_token({"sub": user_id})
    new_refresh = create_refresh_token({"sub": user_id})
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    new_token = RefreshToken(user_id=int(user_id), token=new_refresh, expires_at=expires_at)
    db.add(new_token)
    db.commit()
    return Token(access_token=new_access, refresh_token=new_refresh)


@router.post("/logout")
async def logout(req: RefreshRequest, db: Session = Depends(get_db)) -> dict:
    db_token = db.query(RefreshToken).filter(RefreshToken.token == req.refresh_token).first()
    if db_token:
        db_token.revoked = True
        db.commit()
    return {"message": "Logged out successfully"}


@router.get("/google")
async def google_login() -> RedirectResponse:
    state = secrets.token_urlsafe(32)
    url = get_google_auth_url(state)
    return RedirectResponse(url)


@router.get("/google/callback")
async def google_callback(code: str, state: str, db: Session = Depends(get_db)) -> RedirectResponse:
    try:
        tokens = await exchange_google_code(code)
        user_info = await get_google_user_info(tokens["access_token"])
    except Exception as e:
        logger.error("Google OAuth error: %s", e)
        return RedirectResponse(f"{settings.FRONTEND_URL}/login?error=oauth_failed")
    email = user_info.get("email")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            full_name=user_info.get("name", ""),
            oauth_provider="google",
            oauth_id=user_info.get("id"),
            is_verified=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token_str = create_refresh_token({"sub": str(user.id)})
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db.add(RefreshToken(user_id=user.id, token=refresh_token_str, expires_at=expires_at))
    db.commit()
    return RedirectResponse(
        f"{settings.FRONTEND_URL}/auth/callback?access_token={access_token}&refresh_token={refresh_token_str}"
    )


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_me(
    update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    if update.full_name is not None:
        current_user.full_name = update.full_name
    if update.github_username is not None:
        current_user.github_username = update.github_username
    db.commit()
    db.refresh(current_user)
    return current_user
