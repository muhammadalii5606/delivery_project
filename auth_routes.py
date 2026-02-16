import datetime
from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import or_
from sqlalchemy.orm import Session
from schemas import SignUpModel, LoginModel
from database import get_db  
from models import User
from werkzeug.security import generate_password_hash, check_password_hash
from fastapi_jwt_auth2 import AuthJWT

auth_router = APIRouter(
    prefix="/auth",
)

@auth_router.get("/")
async def get_auth_info(Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid Token')
    
    return {"message": "Siz tizimga kirgansiz!"}

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup_user(user: SignUpModel, db: Session = Depends(get_db)):
    db_email = db.query(User).filter(User.email == user.email).first()
    if db_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
    
    db_username = db.query(User).filter(User.username == user.username).first()
    if db_username:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    
    new_user = User(
        username=user.username,
        email=user.email,
        password=generate_password_hash(user.password),
        is_staff=user.is_staff,
        is_active=user.is_active
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        'success': True,
        'code': 201,
        'message': "User created successfully",
        'data': {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email,
            "is_staff": new_user.is_staff,
            "is_active": new_user.is_active
        }
    }

@auth_router.post("/login", status_code=200)
async def login_user(user: LoginModel, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()): 
    db_user = db.query(User).filter(
        or_(
            User.username == user.username_or_email,
            User.email == user.username_or_email
        )
    ).first()
    
    if db_user and check_password_hash(db_user.password, user.password):
        access_lifetime = datetime.timedelta(minutes=30) 
        refresh_lifetime = datetime.timedelta(days=7)
        
        access_token = Authorize.create_access_token(subject=db_user.username, expires_time=access_lifetime)
        refresh_token = Authorize.create_refresh_token(subject=db_user.username, expires_time=refresh_lifetime)

        return {
            'success': True,
            'code': 200,
            'message': "Login successful",
            'data': {
                'access': access_token,
                'refresh': refresh_token
            }
        }
    
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid username or password")

@auth_router.get('/login/refresh')
async def refresh_token(db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_refresh_token_required()
        current_user = Authorize.get_jwt_subject()
        
        db_user = db.query(User).filter(User.username == current_user).first()
        if db_user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
        new_access_token = Authorize.create_access_token(subject=db_user.username, expires_time=datetime.timedelta(minutes=30))
        
        return {
            'success': True,
            'code': 200,
            'message': "New Access token refreshed successfully",
            'data': {'access': new_access_token}
        }
    
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid Refresh Token')