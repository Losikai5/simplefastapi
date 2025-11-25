from sqlmodel import Field, select
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.models import User
from .schemes import UserCreate
from .utils import generate_password_hash

class UserService:
    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)
        result = await session.exec(statement)
        return result.first()
    
    async def create_user(self, user_data: UserCreate, session: AsyncSession):
        new_user = User(
            **user_data.model_dump(exclude={"password"}),
            password_hash=generate_password_hash(user_data.password)
        )
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        return new_user
    
    async def get_user_exists(self, email: str, session: AsyncSession) -> bool:
        user = await self.get_user_by_email(email, session)
        return True if user is not None else False
    
    async def update_user(self, user: User, user_data: dict, session: AsyncSession):
        for k, v in user_data.items():
            setattr(user, k, v)  # ✅ Fixed: modify instance, not class
        await session.commit()
        await session.refresh(user)  # ✅ Fixed: refresh instance, not class
        return user  # ✅ Fixed: return instance, not class