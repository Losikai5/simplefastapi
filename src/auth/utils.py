from passlib.context import CryptContext
from datetime import timedelta, datetime, timezone
import uuid
import jwt
import logging
from src.config import Config
from itsdangerous import URLSafeTimedSerializer

pwd_context = CryptContext(
    schemes=['bcrypt']
)

def generate_password_hash(password: str):
    return pwd_context.hash(password)

def verify_password_hash(password: str, generate_password_hash: str):
    return pwd_context.verify(password, generate_password_hash)

def create_access_token(user_data: dict, expiry: timedelta = None, refresh: bool = False):
    payload = {
        'user': user_data,
        'exp': datetime.now(timezone.utc) + (expiry if expiry is not None else timedelta(minutes=60)),  # ✅ Fixed timezone
        'jti': str(uuid.uuid4()),
        'refresh': refresh
    }
    token = jwt.encode(
        payload=payload,
        algorithm=Config.JWT_ALGORITHM,
        key=Config.JWT_SECRET
    )
    return token

def create_refresh_token(user_data: dict, expiry: timedelta = None):
    expire = datetime.now(timezone.utc) + (expiry or timedelta(days=7))  # ✅ Fixed timezone
    payload = {
        'user': user_data,
        'exp': expire,
        'jti': str(uuid.uuid4()),
        'refresh': True
    }
    token_refresh = jwt.encode(
        payload=payload,
        key=Config.JWT_SECRET,
        algorithm=Config.JWT_ALGORITHM
    )
    return token_refresh

def decode_token(token: str):
    try:
        token_data = jwt.decode(jwt=token, key=Config.JWT_SECRET, algorithms=[Config.JWT_ALGORITHM])
        return token_data
    except jwt.PyJWKError as jtwe:
        logging.exception(jtwe)
        return None
    except Exception as e:
        logging.exception(e)
        return None

serializer = URLSafeTimedSerializer(secret_key=Config.JWT_SECRET, salt="verification")

def create_serializer(data: dict):
    encode_token = serializer.dumps(data)
    return encode_token

def get_serialized_token(token: str):
    try:
        decoding_token = serializer.loads(token)
        return decoding_token
    except Exception as e:
        logging.error(str(e))
        return None  # ✅ Added explicit return
