"""
Smart Insurance Claim Automation System - Backend
FastAPI Main Application
"""

from fastapi import FastAPI, HTTPException, Depends, status, File, UploadFile
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime, timedelta
import jwt
import bcrypt
from motor.motor_asyncio import AsyncIOMotorClient
import os
from enum import Enum
import uuid

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "insurance_claims_db"

app = FastAPI(title="Insurance Claim Automation API", version="1.0.0")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB Connection
client = AsyncIOMotorClient(MONGODB_URL)
db = client[DATABASE_NAME]

# Security
security = HTTPBearer()

# Enums
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    INSURER = "insurer"

class ClaimType(str, Enum):
    HEALTH = "health"
    VEHICLE = "vehicle"

class ClaimStatus(str, Enum):
    SUBMITTED = "submitted"
    DOCUMENT_VERIFIED = "document_verified"
    AI_PROCESSING = "ai_processing"
    FRAUD_CHECK = "fraud_check"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"

# Pydantic Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: str
    role: UserRole = UserRole.USER

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ClaimCreate(BaseModel):
    claim_type: ClaimType
    policy_number: str
    incident_date: str
    description: str
    claim_amount: float

class ClaimUpdate(BaseModel):
    status: ClaimStatus
    reviewer_notes: Optional[str] = None

# Utility Functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(payload: dict = Depends(verify_token)):
    user_id = payload.get("user_id")
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Routes

@app.get("/")
async def root():
    return {
        "message": "Insurance Claim Automation API",
        "version": "1.0.0",
        "status": "active"
    }

@app.post("/auth/register")
async def register(user: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt())
    
    # Create user
    user_id = str(uuid.uuid4())
    user_data = {
        "user_id": user_id,
        "email": user.email,
        "password": hashed_password.decode('utf-8'),
        "full_name": user.full_name,
        "phone": user.phone,
        "role": user.role,
        "created_at": datetime.utcnow().isoformat(),
        "is_active": True
    }
    
    await db.users.insert_one(user_data)
    
    # Create token
    token = create_access_token({"user_id": user_id, "email": user.email, "role": user.role})
    
    return {
        "message": "User registered successfully",
        "token": token,
        "user": {
            "user_id": user_id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role
        }
    }

@app.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email})
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not bcrypt.checkpw(credentials.password.encode('utf-8'), user["password"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token
    token = create_access_token({
        "user_id": user["user_id"],
        "email": user["email"],
        "role": user["role"]
    })
    
    return {
        "message": "Login successful",
        "token": token,
        "user": {
            "user_id": user["user_id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"]
        }
    }

@app.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "user_id": current_user["user_id"],
        "email": current_user["email"],
        "full_name": current_user["full_name"],
        "role": current_user["role"],
        "phone": current_user["phone"]
    }

@app.post("/claims/create")
async def create_claim(claim: ClaimCreate, current_user: dict = Depends(get_current_user)):
    claim_id = str(uuid.uuid4())
    
    claim_data = {
        "claim_id": claim_id,
        "user_id": current_user["user_id"],
        "claim_type": claim.claim_type,
        "policy_number": claim.policy_number,
        "incident_date": claim.incident_date,
        "description": claim.description,
        "claim_amount": claim.claim_amount,
        "status": ClaimStatus.SUBMITTED,
        "fraud_score": None,
        "ai_assessment": None,
        "documents": [],
        "timeline": [
            {
                "status": ClaimStatus.SUBMITTED,
                "timestamp": datetime.utcnow().isoformat(),
                "note": "Claim submitted by user"
            }
        ],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    await db.claims.insert_one(claim_data)
    
    return {
        "message": "Claim created successfully",
        "claim_id": claim_id,
        "status": ClaimStatus.SUBMITTED
    }

@app.get("/claims/my-claims")
async def get_my_claims(current_user: dict = Depends(get_current_user)):
    claims_cursor = db.claims.find({"user_id": current_user["user_id"]})
    claims = await claims_cursor.to_list(length=100)
    
    # Remove MongoDB _id field
    for claim in claims:
        claim.pop("_id", None)
    
    return {"claims": claims}

@app.get("/claims/{claim_id}")
async def get_claim(claim_id: str, current_user: dict = Depends(get_current_user)):
    claim = await db.claims.find_one({"claim_id": claim_id})
    
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    # Check authorization
    if current_user["role"] == UserRole.USER and claim["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to view this claim")
    
    claim.pop("_id", None)
    return claim

@app.post("/claims/{claim_id}/upload-document")
async def upload_document(
    claim_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    claim = await db.claims.find_one({"claim_id": claim_id})
    
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    if claim["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Save file (in production, use S3/Cloud Storage)
    file_id = str(uuid.uuid4())
    file_path = f"uploads/{claim_id}_{file_id}_{file.filename}"
    
    os.makedirs("uploads", exist_ok=True)
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Update claim
    document_info = {
        "document_id": file_id,
        "filename": file.filename,
        "file_path": file_path,
        "uploaded_at": datetime.utcnow().isoformat()
    }
    
    await db.claims.update_one(
        {"claim_id": claim_id},
        {
            "$push": {"documents": document_info},
            "$set": {
                "status": ClaimStatus.DOCUMENT_VERIFIED,
                "updated_at": datetime.utcnow().isoformat()
            },
            "$push": {
                "timeline": {
                    "status": ClaimStatus.DOCUMENT_VERIFIED,
                    "timestamp": datetime.utcnow().isoformat(),
                    "note": f"Document uploaded: {file.filename}"
                }
            }
        }
    )
    
    return {
        "message": "Document uploaded successfully",
        "document_id": file_id,
        "filename": file.filename
    }

@app.post("/claims/{claim_id}/process")
async def process_claim(claim_id: str, current_user: dict = Depends(get_current_user)):
    """Trigger AI processing pipeline"""
    claim = await db.claims.find_one({"claim_id": claim_id})
    
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    # Simulate AI processing
    import random
    
    fraud_score = random.randint(0, 100)
    ai_assessment = {
        "extracted_data": {
            "hospital_name": "City Hospital" if claim["claim_type"] == "health" else None,
            "treatment_date": claim["incident_date"],
            "total_amount": claim["claim_amount"]
        },
        "fraud_score": fraud_score,
        "risk_level": "low" if fraud_score < 30 else "medium" if fraud_score < 70 else "high",
        "recommendation": "approve" if fraud_score < 50 else "review",
        "confidence": random.uniform(0.85, 0.98)
    }
    
    new_status = ClaimStatus.APPROVED if fraud_score < 50 else ClaimStatus.UNDER_REVIEW
    
    await db.claims.update_one(
        {"claim_id": claim_id},
        {
            "$set": {
                "status": new_status,
                "fraud_score": fraud_score,
                "ai_assessment": ai_assessment,
                "updated_at": datetime.utcnow().isoformat()
            },
            "$push": {
                "timeline": {
                    "status": new_status,
                    "timestamp": datetime.utcnow().isoformat(),
                    "note": f"AI processing complete. Fraud score: {fraud_score}"
                }
            }
        }
    )
    
    return {
        "message": "Claim processed successfully",
        "fraud_score": fraud_score,
        "status": new_status,
        "ai_assessment": ai_assessment
    }

@app.get("/admin/claims")
async def get_all_claims(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in [UserRole.ADMIN, UserRole.INSURER]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    claims_cursor = db.claims.find({})
    claims = await claims_cursor.to_list(length=1000)
    
    for claim in claims:
        claim.pop("_id", None)
    
    return {"claims": claims}

@app.put("/admin/claims/{claim_id}")
async def update_claim_status(
    claim_id: str,
    update: ClaimUpdate,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in [UserRole.ADMIN, UserRole.INSURER]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    claim = await db.claims.find_one({"claim_id": claim_id})
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    await db.claims.update_one(
        {"claim_id": claim_id},
        {
            "$set": {
                "status": update.status,
                "updated_at": datetime.utcnow().isoformat()
            },
            "$push": {
                "timeline": {
                    "status": update.status,
                    "timestamp": datetime.utcnow().isoformat(),
                    "note": update.reviewer_notes or f"Status updated to {update.status}",
                    "updated_by": current_user["email"]
                }
            }
        }
    )
    
    return {"message": "Claim updated successfully"}

@app.get("/stats/dashboard")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    if current_user["role"] == UserRole.USER:
        # User stats
        total_claims = await db.claims.count_documents({"user_id": current_user["user_id"]})
        approved_claims = await db.claims.count_documents({
            "user_id": current_user["user_id"],
            "status": ClaimStatus.APPROVED
        })
        pending_claims = await db.claims.count_documents({
            "user_id": current_user["user_id"],
            "status": {"$in": [ClaimStatus.SUBMITTED, ClaimStatus.UNDER_REVIEW]}
        })
        
        return {
            "total_claims": total_claims,
            "approved_claims": approved_claims,
            "pending_claims": pending_claims,
            "rejected_claims": total_claims - approved_claims - pending_claims
        }
    else:
        # Admin stats
        total_claims = await db.claims.count_documents({})
        approved_claims = await db.claims.count_documents({"status": ClaimStatus.APPROVED})
        pending_claims = await db.claims.count_documents({
            "status": {"$in": [ClaimStatus.SUBMITTED, ClaimStatus.UNDER_REVIEW]}
        })
        total_users = await db.users.count_documents({})
        
        return {
            "total_claims": total_claims,
            "approved_claims": approved_claims,
            "pending_claims": pending_claims,
            "rejected_claims": total_claims - approved_claims - pending_claims,
            "total_users": total_users
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)