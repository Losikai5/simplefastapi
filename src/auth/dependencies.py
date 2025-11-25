from fastapi import Request, HTTPException, status,Depends
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from .utils import decode_token
from src.db.redis import token_in_blocklist
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import UserService
from src.db.main import get_session
from typing import List,Any
from src.db.models import User
from src.errors import (InvalidToken,RefreshTokenRequired,AccessTokenRequired,InsufficientPermission,AccountNotVerified)

user_service = UserService()

class TokenBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request):
        # Step 1: Extract token from Authorization header
        creds: HTTPAuthorizationCredentials = await super().__call__(request)
        token = creds.credentials

        # Step 2: Decode and validate token
        token_data = decode_token(token)
        if token_data is None:
            raise InvalidToken()
        # Step 3: Verify token type (enforced in subclasses)
        jti = token_data.get("jti")
        if jti and await token_in_blocklist(jti):
             raise InvalidToken()
        self.verify_token_type(token_data)

        # Step 4: Return decoded payload
        return token_data

    def verify_token_type(self, token_data: dict):
        """Override in subclasses to enforce token type (access vs refresh)"""
        raise NotImplementedError("Subclasses must implement verify_token_type")


class AccessTokenBearer(TokenBearer):
    def verify_token_type(self, token_data: dict):
        if token_data.get("refresh", False):
            raise AccessTokenRequired()


class RefreshTokenBearer(TokenBearer):
    def verify_token_type(self, token_data: dict):
        if not token_data.get("refresh", False):
            raise RefreshTokenRequired()
async def get_current_user(
    token_details: dict = Depends(AccessTokenBearer()),
    session: AsyncSession = Depends(get_session)):

    user_email = token_details["user"]["email"]

    user = await user_service.get_user_by_email(user_email, session)

    return user   

class RoleChecker:
    def __init__(self, allowed_roles: List[str]) -> None:
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> Any:
        if not current_user.is_verified:
            raise AccountNotVerified()
        
        if current_user.role in self.allowed_roles:
            return True

        raise InsufficientPermission()
          