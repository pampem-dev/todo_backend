import jwt
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import User
import os

# JWT Configuration
SECRET_KEY = os.getenv('JWT_SECRET', 'your-secret-key-change-this-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

def create_access_token(user_id: str, expires_delta: timedelta = None):
    """Create JWT access token"""
    to_encode = {"sub": str(user_id)}
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    """Verify JWT token and return user_id"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationFailed("Could not validate credentials")
        return user_id
    except jwt.PyJWTError:
        raise AuthenticationFailed("Could not validate credentials")

class JWTAuthentication(BaseAuthentication):
    """Custom JWT authentication class"""
    
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
        
        token = auth_header.split(' ')[1]
        try:
            user_id = verify_token(token)
            # Use the user_id as-is since it's stored with hyphens in the database
            user = User.objects.get(user_id=user_id)
            return (user, token)
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")
        except Exception:
            raise AuthenticationFailed("Invalid token")
    
    def authenticate_header(self, request):
        return 'Bearer'
