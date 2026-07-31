import time
import hashlib
import hmac
import json
import base64
from typing import Dict, Any, Optional
from fastapi import HTTPException, Header

SECRET_KEY = "childsafe_super_secret_jwt_key_2026"

def hash_password(password: str) -> str:
    return hashlib.sha256((password + SECRET_KEY).encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

def _base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('utf-8')

def _base64url_decode(data: str) -> bytes:
    padding = '=' * (4 - (len(data) % 4))
    return base64.urlsafe_b64decode(data + padding)

def create_access_token(user_id: str, role: str, name: str, expires_in: int = 86400) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": user_id,
        "role": role,
        "name": name,
        "exp": int(time.time()) + expires_in
    }
    
    header_b64 = _base64url_encode(json.dumps(header).encode())
    payload_b64 = _base64url_encode(json.dumps(payload).encode())
    
    signature_input = f"{header_b64}.{payload_b64}".encode()
    signature = hmac.new(SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
    sig_b64 = _base64url_encode(signature)
    
    return f"{header_b64}.{payload_b64}.{sig_b64}"

def verify_jwt_token(token: str) -> Dict[str, Any]:
    try:
        parts = token.split('.')
        if len(parts) != 3:
            raise HTTPException(status_code=401, detail="Invalid token structure")
            
        header_b64, payload_b64, sig_b64 = parts
        
        signature_input = f"{header_b64}.{payload_b64}".encode()
        expected_sig = hmac.new(SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
        
        if _base64url_encode(expected_sig) != sig_b64:
            raise HTTPException(status_code=401, detail="Invalid token signature")
            
        payload = json.loads(_base64url_decode(payload_b64).decode())
        
        if payload.get("exp", 0) < int(time.time()):
            raise HTTPException(status_code=401, detail="Token has expired")
            
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")

def get_current_user(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        # Return mock user for seamless development/testing
        return {"sub": "1023", "role": "parent", "name": "Parent Admin"}
    token = authorization.split(" ")[1]
    return verify_jwt_token(token)

def check_role(user: Dict[str, Any], allowed_roles: list) -> bool:
    role = user.get("role", "child")
    if role not in allowed_roles and "admin" not in allowed_roles:
        raise HTTPException(status_code=403, detail=f"Role '{role}' is not authorized to access this resource.")
    return True
