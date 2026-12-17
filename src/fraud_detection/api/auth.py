"""Bearer authentication helpers using standard-library cryptography."""
import base64, hashlib, hmac, json, os, secrets, time
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database.connection import get_db
from ..database.models import User
_bearer = HTTPBearer(auto_error=False)
def auth_is_required():
    # Production authentication is a mandatory security boundary. An
    # environment override may enable auth in development, but can never
    # disable it in production.
    if os.getenv("FRAUD_ENV", "development").lower() == "production":
        return True
    setting = os.getenv("FRAUD_AUTH_REQUIRED")
    if setting is not None:
        return setting.lower() in {"1", "true", "yes", "on"}
    return False
def _secret():
    value = os.getenv("FRAUD_AUTH_SECRET", "")
    if not value and auth_is_required(): raise RuntimeError("FRAUD_AUTH_SECRET is required.")
    return (value or "development-only-secret-change-before-deployment").encode()
def hash_password(password):
    if len(password) < 12: raise ValueError("Password must contain at least 12 characters.")
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
    return "scrypt${}${}".format(base64.urlsafe_b64encode(salt).decode(), base64.urlsafe_b64encode(digest).decode())
def verify_password(password, encoded):
    try:
        scheme, salt_text, digest_text = encoded.split("$", 2)
        if scheme != "scrypt": return False
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(digest_text.encode())
        actual = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError): return False
def _b64(data): return base64.urlsafe_b64encode(data).rstrip(b"=").decode()
def _unb64(value): return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
def create_access_token(user):
    now = int(time.time())
    header = _b64(json.dumps({"alg":"HS256","typ":"JWT"}, separators=(",",":")).encode())
    payload = _b64(json.dumps({"sub":user.id,"email":user.email,"role":user.role,"iat":now,"exp":now+3600}, separators=(",",":")).encode())
    signing = header + "." + payload
    signature = _b64(hmac.new(_secret(), signing.encode(), hashlib.sha256).digest())
    return signing + "." + signature
def decode_access_token(token):
    try:
        header, payload, signature = token.split(".")
        signing = header + "." + payload
        expected = hmac.new(_secret(), signing.encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(expected, _unb64(signature)): raise ValueError()
        header_data = json.loads(_unb64(header)); claims = json.loads(_unb64(payload))
        if header_data != {"alg":"HS256","typ":"JWT"} or not isinstance(claims.get("exp"), int) or claims["exp"] <= int(time.time()): raise ValueError()
        if not isinstance(claims.get("sub"), str): raise ValueError()
        return claims
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired access token.", headers={"WWW-Authenticate":"Bearer"}) from exc
def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(_bearer), session: Session = Depends(get_db)):
    if not auth_is_required(): return None
    if credentials is None or credentials.scheme.lower() != "bearer": raise HTTPException(status_code=401, detail="Authentication required.", headers={"WWW-Authenticate":"Bearer"})
    claims = decode_access_token(credentials.credentials)
    user = session.scalar(select(User).where(User.id == claims["sub"]))
    if user is None or not user.is_active: raise HTTPException(status_code=401, detail="Account unavailable.", headers={"WWW-Authenticate":"Bearer"})
    return user
def require_admin(user: User | None = Depends(get_current_user)):
    if auth_is_required() and (user is None or user.role != "ADMIN"): raise HTTPException(status_code=403, detail="Administrator access required.")
    return user

def require_analyst(user: User | None = Depends(get_current_user)):
    if auth_is_required() and (user is None or user.role not in {"ADMIN", "ANALYST"}):
        raise HTTPException(status_code=403, detail="Analyst access required.")
    return user
