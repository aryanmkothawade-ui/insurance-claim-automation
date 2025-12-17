"""
Seed Data Script for Insurance Claim Automation System
Populates database with sample users, claims, and data for testing
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import bcrypt
import uuid
from datetime import datetime, timedelta
import random

# MongoDB Configuration
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "insurance_claims_db"

async def seed_database():
    """Seed the database with sample data"""
    
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    print("=" * 60)
    print("INSURANCE CLAIM AUTOMATION - DATABASE SEEDING")
    print("=" * 60)
    
    # Clear existing data
    print("\n1. Clearing existing data...")
    await db.users.delete_many({})
    await db.claims.delete_many({})
    print("✓ Database cleared")
    
    # Create sample users
    print("\n2. Creating sample users...")
    
    users = [
        {
            "user_id": str(uuid.uuid4()),
            "email": "demo@example.com",
            "password": bcrypt.hashpw("demo123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "full_name": "Demo User",
            "phone": "+1-555-0100",
            "role": "user",
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True
        },
        {
            "user_id": str(uuid.uuid4()),
            "email": "admin@insuranceai.com",
            "password": bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "full_name": "Admin User",
            "phone": "+1-555-0200",
            "role": "admin",
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True
        },
        {
            "user_id": str(uuid.uuid4()),
            "email": "insurer@company.com",
            "password": bcrypt.hashpw("insurer123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "full_name": "Insurer Agent",
            "phone": "+1-555-0300",
            "role": "insurer",
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True
        },
        {
            "user_id": str(uuid.uuid4()),
            "email": "john.doe@email.com",
            "password": bcrypt.hashpw("password123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "full_name": "John Doe",
            "phone": "+1-555-0400",
            "role": "user",
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True
        },
        {
            "user_id": str(uuid.uuid4()),
            "email": "jane.smith@email.com",
            "password": bcrypt.hashpw("password123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            "full_name": "Jane Smith",
            "phone": "+1-555-0500",
            "role": "user",
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True
        }
    ]
    
    await db.users.insert_many(users)
    print(f"✓ Created {len(users)} users")
    
    # Print user credentials
    print("\n📋 Sample User Credentials:")
    print("-" * 60)
    print("| Role     | Email                  | Password    |")
    print("-" * 60)
    print("| User     | demo@example.com       | demo123     |")
    print("| Admin    | admin@insuranceai.com  | admin123    |")
    print("| Insurer  | insurer@company.com    | insurer123  |")
    print("| User     | john.doe@email.com     | password123 |")
    print("| User     | jane.smith@email.com   | password123 |")
    print("-" * 60)
    
    # Create sample claims
    print("\n3. Creating sample claims...")
    
    claim_statuses = ["submitted", "document_verified", "ai_processing", "under_review", "approved", "rejected", "paid"]
    claim_types = ["health", "vehicle"]
    
    sample_health_descriptions = [
        "Medical treatment for appendicitis surgery",
        "Physiotherapy sessions for back pain",
        "Emergency room visit for broken arm",
        "Dental surgery for tooth extraction",
        "Eye surgery for cataract removal",
        "Hospitalization for pneumonia treatment",
        "MRI scan and consultation for knee injury",
        "Chemotherapy treatment session"
    ]
    
    sample_vehicle_descriptions = [
        "Front bumper damage from parking lot collision",
        "Side door dent from shopping cart impact",
        "Windshield crack from road debris",
        "Rear-end collision at traffic light",
        "Side mirror damage from hit-and-run",
        "Hood damage from hail storm",
        "Scratch on passenger door",
        "Multiple damages from highway accident"
    ]
    
    claims = []
    
    for user in users:
        if user["role"] == "user":
            # Create 3-5 claims per user
            num_claims = random.randint(3, 5)
            
            for i in range(num_claims):
                claim_type = random.choice(claim_types)
                status = random.choice(claim_statuses)
                
                # Generate dates
                days_ago = random.randint(1, 90)
                incident_date = datetime.utcnow() - timedelta(days=days_ago + 5)
                created_at = datetime.utcnow() - timedelta(days=days_ago)
                
                # Select description based on claim type
                if claim_type == "health":
                    description = random.choice(sample_health_descriptions)
                    claim_amount = random.randint(500, 50000)
                else:
                    description = random.choice(sample_vehicle_descriptions)
                    claim_amount = random.randint(200, 15000)
                
                # Generate fraud score
                if status in ["approved", "paid"]:
                    fraud_score = random.randint(0, 40)
                elif status == "rejected":
                    fraud_score = random.randint(70, 95)
                else:
                    fraud_score = random.randint(20, 60)
                
                # Create timeline
                timeline = [
                    {
                        "status": "submitted",
                        "timestamp": created_at.isoformat(),
                        "note": "Claim submitted by user"
                    }
                ]
                
                if status != "submitted":
                    timeline.append({
                        "status": "document_verified",
                        "timestamp": (created_at + timedelta(minutes=30)).isoformat(),
                        "note": "Documents uploaded and verified"
                    })
                
                if status in ["ai_processing", "under_review", "approved", "rejected", "paid"]:
                    timeline.append({
                        "status": "ai_processing",
                        "timestamp": (created_at + timedelta(hours=1)).isoformat(),
                        "note": f"AI processing complete. Fraud score: {fraud_score}"
                    })
                
                if status in ["under_review", "approved", "rejected"]:
                    timeline.append({
                        "status": status,
                        "timestamp": (created_at + timedelta(hours=2)).isoformat(),
                        "note": f"Claim {status} by reviewer"
                    })
                
                if status == "paid":
                    timeline.append({
                        "status": "paid",
                        "timestamp": (created_at + timedelta(days=1)).isoformat(),
                        "note": "Payment processed successfully"
                    })
                
                claim = {
                    "claim_id": str(uuid.uuid4()),
                    "user_id": user["user_id"],
                    "claim_type": claim_type,
                    "policy_number": f"POL-{random.randint(100000, 999999)}",
                    "incident_date": incident_date.isoformat(),
                    "description": description,
                    "claim_amount": float(claim_amount),
                    "status": status,
                    "fraud_score": fraud_score,
                    "ai_assessment": {
                        "fraud_score": fraud_score,
                        "risk_level": "low" if fraud_score < 30 else "medium" if fraud_score < 60 else "high",
                        "recommendation": "approve" if fraud_score < 50 else "review",
                        "confidence": round(random.uniform(0.80, 0.98), 2)
                    },
                    "documents": [
                        {
                            "document_id": str(uuid.uuid4()),
                            "filename": f"{'medical_bill' if claim_type == 'health' else 'damage_photo'}_{i+1}.jpg",
                            "file_path": f"uploads/{user['user_id']}/document_{i+1}.jpg",
                            "uploaded_at": (created_at + timedelta(minutes=10)).isoformat()
                        }
                    ],
                    "timeline": timeline,
                    "created_at": created_at.isoformat(),
                    "updated_at": (created_at + timedelta(hours=3)).isoformat()
                }
                
                claims.append(claim)
    
    await db.claims.insert_many(claims)
    print(f"✓ Created {len(claims)} claims")
    
    # Print statistics
    print("\n4. Database Statistics:")
    print("-" * 60)
    total_users = await db.users.count_documents({})
    total_claims = await db.claims.count_documents({})
    approved_claims = await db.claims.count_documents({"status": "approved"})
    pending_claims = await db.claims.count_documents({"status": {"$in": ["submitted", "under_review"]}})
    
    print(f"Total Users: {total_users}")
    print(f"Total Claims: {total_claims}")
    print(f"Approved Claims: {approved_claims}")
    print(f"Pending Claims: {pending_claims}")
    
    # Claims by type
    health_claims = await db.claims.count_documents({"claim_type": "health"})
    vehicle_claims = await db.claims.count_documents({"claim_type": "vehicle"})
    print(f"Health Claims: {health_claims}")
    print(f"Vehicle Claims: {vehicle_claims}")
    
    print("\n" + "=" * 60)
    print("✅ DATABASE SEEDING COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\n🚀 You can now start the application and login with sample credentials")
    print("   Frontend: http://localhost:3000")
    print("   Backend:  http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_database())