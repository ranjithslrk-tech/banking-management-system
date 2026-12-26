import os
import secrets
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash

passwords = PasswordHash.recommended()
SECRET = os.getenv("SECRET_KEY") or secrets.token_urlsafe(48)

def create_token(user_id):
    return jwt.encode({"sub": str(user_id), "exp": datetime.now(timezone.utc) + timedelta(hours=1)}, SECRET, algorithm="HS256")

def read_token(token):
    try:
        return int(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"])
    except (jwt.InvalidTokenError, ValueError, KeyError):
        return None
