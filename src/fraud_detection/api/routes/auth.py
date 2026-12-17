"""Authentication and administrator-managed account endpoints."""
import re
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session
from ...database.connection import get_db
from ...database.models import User
from ..auth import auth_is_required, create_access_token, get_current_user, hash_password, verify_password
from ..dependencies import require_admin
router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=1, max_length=256)
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value): raise ValueError("Enter a valid email address.")
        return value
class CreateUserRequest(LoginRequest):
    password: str = Field(min_length=12, max_length=256)
    role: str = Field(default="ANALYST", pattern="^(ADMIN|ANALYST|VIEWER)$")
@router.post("/login")
def login(body: LoginRequest, session: Session = Depends(get_db)):
    if not auth_is_required(): raise HTTPException(status_code=404, detail="Authentication is disabled in this environment.")
    user = session.scalar(select(User).where(User.email == body.email))
    if user is None or not user.is_active or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.", headers={"WWW-Authenticate":"Bearer"})
    return {"access_token": create_access_token(user), "token_type":"bearer", "expires_in":3600, "user":{"id":user.id,"email":user.email,"role":user.role}}
@router.get("/me")
def who_am_i(user: User | None = Depends(get_current_user)):
    if user is None: return {"authenticated":False,"auth_required":False}
    return {"authenticated":True,"auth_required":True,"user":{"id":user.id,"email":user.email,"role":user.role}}
@router.post("/users", status_code=201)
def create_user(body: CreateUserRequest, session: Session = Depends(get_db), _admin: User | None = Depends(require_admin)):
    if session.scalar(select(User).where(User.email == body.email)): raise HTTPException(status_code=409, detail="Account already exists.")
    user = User(email=body.email, password_hash=hash_password(body.password), role=body.role, is_active=True)
    session.add(user); session.commit(); session.refresh(user)
    return {"id":user.id,"email":user.email,"role":user.role,"is_active":user.is_active}
