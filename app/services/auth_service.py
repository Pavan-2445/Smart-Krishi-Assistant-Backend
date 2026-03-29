import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from jose import jwt
from passlib.context import CryptContext

load_dotenv()

JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'smart-krishi-dev-secret')
JWT_ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24
# Use pbkdf2_sha256 for new passwords to avoid bcrypt's 72-byte limit and backend issues.
# Keep bcrypt variants for backward verification if older user records already exist.
pwd_context = CryptContext(schemes=['pbkdf2_sha256', 'bcrypt_sha256', 'bcrypt'], deprecated='auto')



def hash_password(password: str) -> str:
    return pwd_context.hash(password)



def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)



def create_access_token(payload: dict) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    token_data = {**payload, 'exp': expire}
    return jwt.encode(token_data, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
