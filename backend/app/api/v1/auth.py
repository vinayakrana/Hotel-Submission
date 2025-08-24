"""
Authentication endpoints - Updated for Supabase integration
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import jwt
import uuid
import os
from dotenv import load_dotenv
from supabase import create_client, Client
import logging

from app.core.config import settings

# Load environment variables and setup
load_dotenv()
logger = logging.getLogger(__name__)

# Initialize Supabase
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')
supabase = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None


router = APIRouter()
security = HTTPBearer()

# Updated Pydantic Models for Supabase schema
class GuestRegisterRequest(BaseModel):
    full_name: str  # matches guests.full_name column
    email: EmailStr
    phone: Optional[str] = None

class GuestLoginRequest(BaseModel):
    email: EmailStr  # simplified login - just email for demo

class AdminLoginRequest(BaseModel):
    email: EmailStr
    username: str  # for admin login

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
    user_data: Dict[str, Any]

class TokenData(BaseModel):
    user_id: str
    email: str
    user_type: str  # 'guest' or 'admin'

# JWT Helper Functions
def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=1)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def verify_jwt_token(token: str) -> TokenData:
    """Verify JWT token and return user data"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id: str = payload.get("user_id")
        email: str = payload.get("email")
        user_type: str = payload.get("user_type")
        
        if user_id is None or email is None or user_type is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token data"
            )
        return TokenData(user_id=user_id, email=email, user_type=user_type)
        
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


@router.post("/register", response_model=TokenResponse)
async def register_guest(request: GuestRegisterRequest):
    """Register a new guest user using Supabase"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Check if guest already exists
        existing_guest = supabase.table('guests').select('*').eq('email', request.email).execute()
        
        if existing_guest.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new guest
        new_guest = {
            'id': str(uuid.uuid4()),
            'full_name': request.full_name,
            'email': request.email,
            'phone': request.phone,
        }
        
        response = supabase.table('guests').insert(new_guest).execute()
        
        if not response.data:
            raise HTTPException(status_code=500, detail="Failed to create guest")
        
        created_guest = response.data[0]
        
        # Create JWT token
        token_data = {
            "user_id": created_guest['id'],
            "email": created_guest['email'],
            "user_type": "guest"
        }
        access_token = create_access_token(data=token_data)
        
        logger.info(f"✅ New guest registered: {request.email}")
        
        return TokenResponse(
            access_token=access_token,
            user_data=created_guest
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in guest registration: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")


@router.post("/login/guest", response_model=TokenResponse)
async def guest_login(request: GuestLoginRequest):
    """Login for guest users (simplified - email only)"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Find guest by email
        response = supabase.table('guests').select('*').eq('email', request.email).execute()
        
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Guest not found. Please register first."
            )
        
        guest = response.data[0]
        
        # Create JWT token
        token_data = {
            "user_id": guest['id'],
            "email": guest['email'],
            "user_type": "guest"
        }
        access_token = create_access_token(data=token_data)
        
        logger.info(f"✅ Guest logged in: {request.email}")
        
        return TokenResponse(
            access_token=access_token,
            user_data=guest
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in guest login: {e}")
        raise HTTPException(status_code=500, detail="Login failed")

@router.post("/login/admin", response_model=TokenResponse)
async def admin_login(request: AdminLoginRequest):
    """Login for admin users"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Find admin by email and username
        response = supabase.table('admin_users').select('*').eq('email', request.email).eq('username', request.username).execute()
        
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid admin credentials"
            )
        
        admin = response.data[0]
        
        if not admin.get('is_active', False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin account is inactive"
            )
        
        # Create JWT token
        token_data = {
            "user_id": admin['id'],
            "email": admin['email'],
            "user_type": "admin"
        }
        access_token = create_access_token(data=token_data)
        
        logger.info(f"✅ Admin logged in: {request.email}")
        
        return TokenResponse(
            access_token=access_token,
            user_data={
                "id": admin['id'],
                "username": admin['username'],
                "email": admin['email'],
                "full_name": admin['full_name'],
                "role": admin['role'],
                "department": admin['department']
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error in admin login: {e}")
        raise HTTPException(status_code=500, detail="Admin login failed")


# Dependency functions for authentication
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    """Get current authenticated guest user"""
    token_data = verify_jwt_token(credentials.credentials)
    
    if token_data.user_type != "guest":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Guest access required"
        )
    
    if not supabase:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    # Get guest data from Supabase
    response = supabase.table('guests').select('*').eq('id', token_data.user_id).execute()
    
    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Guest not found"
        )
    
    return response.data[0]

async def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    """Get current authenticated admin user"""
    token_data = verify_jwt_token(credentials.credentials)
    
    if token_data.user_type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    if not supabase:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    # Get admin data from Supabase
    response = supabase.table('admin_users').select('*').eq('id', token_data.user_id).execute()
    
    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found"
        )
    
    return response.data[0]

@router.get("/me")
async def get_current_user_info(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get current guest user information"""
    return {
        "id": current_user['id'],
        "full_name": current_user['full_name'],
        "email": current_user['email'],
        "phone": current_user.get('phone'),
    }

@router.get("/admin/me")
async def get_current_admin_info(current_admin: Dict[str, Any] = Depends(get_current_admin)):
    """Get current admin user information"""
    return {
        "id": current_admin['id'],
        "username": current_admin['username'],
        "email": current_admin['email'],
        "full_name": current_admin['full_name'],
        "role": current_admin['role'],
        "department": current_admin['department'],
        "is_active": current_admin['is_active']
    }