from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import UserService
from .schemes import UserCreate,UserLogin,BookModel,PasswordResetRequestModel,PasswordResetConfirmModel
from .utils import generate_password_hash
from src.db.main import get_session
from .utils import verify_password_hash,create_access_token,create_refresh_token,create_serializer,get_serialized_token
from fastapi.responses import JSONResponse
from datetime import datetime, timezone, timedelta
from src.auth.dependencies import RefreshTokenBearer,AccessTokenBearer,get_current_user,RoleChecker
from src.db.redis import add_jti_to_blocklist
from .schemes import EmailModel
from src.errors import UserAlreadyExists,UserNotFound,InvalidCredentials,InvalidToken,RefreshTokenRequired
from src.mail import mail,create_message
from src.config import Config

auth_router = APIRouter()
user_service = UserService()
role_checker = RoleChecker(["admin","user"])


@auth_router.post("/sendEmail")
async def sendEmail(Email:EmailModel):
    emails = Email.addresses

    html = "<h1>Welcome to my application </h1>"
    message = create_message(
        recipients=emails,
        subject="welcome",
        body=html

    )

    await mail.send_message(message)
    return {"message":"your message was sent successfully"}





@auth_router.post("/signup")
async def Create_User(user_data:UserCreate,session:AsyncSession=Depends(get_session)):
    user_exists = await user_service.get_user_exists(user_data.email,session)
    if user_exists:
        raise UserAlreadyExists()
    new_user = await user_service.create_user(user_data, session)

    token = create_serializer({"email": user_data.email})  # ✅ Fixed typo

    link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"

    html_message = f"""
    <h1>Verify your Email</h1>
    <p>Please click this <a href="{link}">link</a> to verify your email</p>
    """

    message = create_message(
        recipients=[user_data.email], subject="Verify your email", body=html_message
    )

    await mail.send_message(message)

    return {
        "message": "Account Created! Check email to verify your account",
        "user": new_user,
    }



@auth_router.get("/verify/{token}")
async def verify_user_account(token: str, session: AsyncSession = Depends(get_session)):

    token_data = get_serialized_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        if not user:
            raise UserNotFound()

        await user_service.update_user(user, {"is_verified": True}, session)

        return JSONResponse(
            content={"message": "Account verified successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during verification"},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


@auth_router.post("/login")
async def Login_user(user_data:UserLogin,session:AsyncSession= Depends(get_session)):
      user = await user_service.get_user_by_email(user_data.email,session)
      if not user or not verify_password_hash(user_data.password,user.password_hash):
           raise InvalidCredentials()
      access_token = create_access_token( { 
                "uid": str(user.uid),
                "email": user.email,
                "username": user.user_name,
                "user_role": user.role
            })
      refresh_token =  create_refresh_token({ 
                "uid": str(user.uid),
                "email": user.email,
                "username": user.user_name,
                 "user_role": user.role
            })
      return JSONResponse(content={
         "Message":"Login successful",
         "access_token": access_token,
         "refresh_token": refresh_token,
         "user": {"email": user.email, "uid": str(user.uid),"username": user.user_name,"user_role": user.role},
     })


@auth_router.get("/refresh")
async def refresh_access_token(token_data: dict = Depends(RefreshTokenBearer())):
    # Validate refresh token is still active
    exp = datetime.fromtimestamp(token_data["exp"], tz=timezone.utc)
    if exp <= datetime.now(timezone.utc):
        raise RefreshTokenRequired()
    
    # Issue new access token
    new_token = create_access_token(
        user_data=token_data["user"],
        expiry=timedelta(minutes=15)
    )
    
    return JSONResponse(
        content={"access_token": new_token},
        status_code=status.HTTP_200_OK
    )

@auth_router.post("/logout")
async def logout(token_data: dict = Depends(AccessTokenBearer())):
    jti = token_data.get("jti")
    if not jti:
        raise InvalidToken()
    
    await add_jti_to_blocklist(jti)
    return JSONResponse(
        content={"message": "Successfully logged out"},
        status_code=status.HTTP_200_OK
    )

@auth_router.get("/me", response_model= BookModel)
async def get_current_user(user=Depends(get_current_user),_:bool=Depends(role_checker)):
    return user


@auth_router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel):
    email = email_data.email

    token = create_serializer({"email": email})  # ✅ Fixed typo

    link = f"http://{Config.DOMAIN}/api/v1/auth/password-reset-confirm/{token}"

    html_message = f"""
    <h1>Reset Your Password</h1>
    <p>Please click this <a href="{link}">link</a> to reset your password</p>
    """

    message = create_message(
        recipients=[email], subject="Reset your password", body=html_message
    )

    await mail.send_message(message)

    return JSONResponse(
        content={"message": "Password reset link sent! Check your email."},
        status_code=status.HTTP_200_OK,
    )


@auth_router.post("/password-reset-confirm/{token}")
async def reset_account_password(
    token: str,
    passwords: PasswordResetConfirmModel,
    session: AsyncSession = Depends(get_session),
):
    new_password = passwords.new_password
    confirm_password = passwords.confirm_new_password

    if new_password != confirm_password:
        raise HTTPException(
            detail="Passwords do not match", status_code=status.HTTP_400_BAD_REQUEST
        )

    token_data = get_serialized_token(token)  # ✅ Fixed function name

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        if not user:
            raise UserNotFound()

        passwd_hash = generate_password_hash(new_password)
        await user_service.update_user(user, {"password_hash": passwd_hash}, session)

        return JSONResponse(
            content={"message": "Password reset Successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during password reset."},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )  
     
           
           

