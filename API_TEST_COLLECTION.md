# API Testing Collection

Complete set of API calls for testing the Insurance Claim Automation System.

## Base Configuration

```
Base URL: http://localhost:8000
Content-Type: application/json
```

---

## 1. Authentication APIs

### Register New User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "secure123",
    "full_name": "John Doe",
    "phone": "+1-555-1234",
    "role": "user"
  }'
```

**Response:**
```json
{
  "message": "User registered successfully",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "email": "newuser@example.com",
    "full_name": "John Doe",
    "role": "user"
  }
}
```

### Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "demo123"
  }'
```

**Response:**
```json
{
  "message": "Login successful",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "user_id": "456e7890-e89b-12d3-a456-426614174001",
    "email": "demo@example.com",
    "full_name": "Demo User",
    "role": "user"
  }
}
```

### Get Current User

```bash
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response:**
```json
{
  "user_id": "456e7890-e89b-12d3-a456-426614174001",
  "email": "demo@example.com",
  "full_name": "Demo User",
  "role": "user",
  "phone": "+1-555-0100"
}
```

---

## 2. Claim Management APIs

### Create Health Insurance Claim

```bash
curl -X POST http://localhost:8000/claims/create \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_type": "health",
    "policy_number": "POL-123456",
    "incident_date": "2024-12-10",
    "description": "Emergency room visit for broken arm. Received X-ray and cast application.",
    "claim_amount": 2500.00
  }'
```

**Response:**
```json
{
  "message": "Claim created successfully",
  "claim_id": "789a0123-e89b-12d3-a456-426614174002",
  "status": "submitted"
}
```

### Create Vehicle Insurance Claim

```bash
curl -X POST http://localhost:8000/claims/create \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_type": "vehicle",
    "policy_number": "POL-789012",
    "incident_date": "2024-12-15",
    "description": "Front bumper damage from parking lot collision. Minor dent and scratches.",
    "claim_amount": 1200.00
  }'
```

### Get My Claims

```bash
curl -X GET http://localhost:8000/claims/my-claims \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response:**
```json
{
  "claims": [
    {
      "claim_id": "789a0123-e89b-12d3-a456-426614174002",
      "claim_type": "health",
      "policy_number": "POL-123456",
      "claim_amount": 2500.00,
      "status": "approved",
      "fraud_score": 15,
      "created_at": "2024-12-17T10:30:00",
      "updated_at": "2024-12-17T12:45:00"
    }
  ]
}
```

### Get Specific Claim

```bash
curl -X GET http://localhost:8000/claims/789a0123-e89b-12d3-a456-426614174002 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response:**
```json
{
  "claim_id": "789a0123-e89b-12d3-a456-426614174002",
  "user_id": "456e7890-e89b-12d3-a456-426614174001",
  "claim_type": "health",
  "policy_number": "POL-123456",
  "incident_date": "2024-12-10",
  "description": "Emergency room visit for broken arm...",
  "claim_amount": 2500.00,
  "status": "approved",
  "fraud_score": 15,
  "ai_assessment": {
    "fraud_score": 15,
    "risk_level": "low",
    "recommendation": "approve",
    "confidence": 0.95
  },
  "documents": [
    {
      "document_id": "doc-001",
      "filename": "medical_bill.jpg",
      "uploaded_at": "2024-12-17T10:35:00"
    }
  ],
  "timeline": [
    {
      "status": "submitted",
      "timestamp": "2024-12-17T10:30:00",
      "note": "Claim submitted by user"
    },
    {
      "status": "document_verified",
      "timestamp": "2024-12-17T11:00:00",
      "note": "Documents uploaded and verified"
    },
    {
      "status": "approved",
      "timestamp": "2024-12-17T12:45:00",
      "note": "Claim approved automatically"
    }
  ]
}
```

---

## 3. Document Upload APIs

### Upload Document

```bash
curl -X POST http://localhost:8000/claims/789a0123-e89b-12d3-a456-426614174002/upload-document \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@/path/to/medical_bill.jpg"
```

**Response:**
```json
{
  "message": "Document uploaded successfully",
  "document_id": "doc-123",
  "filename": "medical_bill.jpg"
}
```

### Process Claim with AI

```bash
curl -X POST http://localhost:8000/claims/789a0123-e89b-12d3-a456-426614174002/process \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response:**
```json
{
  "message": "Claim processed successfully",
  "fraud_score": 25,
  "status": "approved",
  "ai_assessment": {
    "extracted_data": {
      "hospital_name": "City Hospital",
      "treatment_date": "2024-12-10",
      "total_amount": 2500.00
    },
    "fraud_score": 25,
    "risk_level": "low",
    "recommendation": "approve",
    "confidence": 0.93
  }
}
```

---

## 4. ML Processing APIs

### OCR - Process Medical Bill

```bash
curl -X POST http://localhost:8000/ml/ocr/process-medical-bill \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@/path/to/medical_bill.jpg"
```

**Response:**
```json
{
  "success": true,
  "confidence": 94.5,
  "data": {
    "hospital_name": "City Medical Center",
    "patient_name": "John Doe",
    "bill_date": "2024-12-10",
    "total_amount": 2500.00,
    "items": [
      {
        "description": "Emergency Room Visit",
        "amount": 1500.00
      },
      {
        "description": "X-Ray",
        "amount": 500.00
      },
      {
        "description": "Cast Application",
        "amount": 500.00
      }
    ],
    "diagnosis": "Fractured Radius"
  },
  "raw_text": "City Medical Center..."
}
```

### Computer Vision - Detect Vehicle Damage

```bash
curl -X POST http://localhost:8000/ml/damage/detect-vehicle-damage \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@/path/to/car_damage.jpg"
```

**Response:**
```json
{
  "success": true,
  "image_analyzed": "car_damage.jpg",
  "total_damage_regions": 2,
  "damage_details": [
    {
      "region_id": 0,
      "bbox": {"x": 120, "y": 80, "width": 150, "height": 100},
      "area": 15000,
      "damage_type": "dent",
      "severity": "moderate",
      "car_part": "front_bumper",
      "confidence": 0.89,
      "estimated_repair_cost": 450.00
    },
    {
      "region_id": 1,
      "bbox": {"x": 300, "y": 150, "width": 80, "height": 60},
      "area": 4800,
      "damage_type": "scratch",
      "severity": "minor",
      "car_part": "front_bumper",
      "confidence": 0.92,
      "estimated_repair_cost": 150.00
    }
  ],
  "overall_assessment": {
    "total_estimated_cost": 600.00,
    "highest_severity": "moderate",
    "recommended_action": "repair"
  },
  "summary": "Detected 2 damage region(s). Affected parts: front_bumper. Damage types: dent, scratch. Severity: moderate. Estimated repair cost: $600.00."
}
```

### Fraud Detection - Check Claim

```bash
curl -X POST http://localhost:8000/ml/fraud/check-fraud \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_data": {
      "claim_amount": 50000,
      "claim_type": "vehicle",
      "incident_date": "2024-10-01",
      "created_at": "2024-12-17T10:00:00",
      "description": "Accident",
      "documents": []
    },
    "user_history": [
      {
        "claim_amount": 5000,
        "created_at": "2024-11-01T10:00:00"
      },
      {
        "claim_amount": 3000,
        "created_at": "2024-11-15T10:00:00"
      }
    ]
  }'
```

**Response:**
```json
{
  "fraud_score": 75.5,
  "risk_level": "high",
  "confidence": 4.2,
  "risk_breakdown": {
    "claim_amount_anomaly": 85.5,
    "claim_frequency": 50.0,
    "time_pattern": 70.0,
    "document_quality": 80.0,
    "behavioral_patterns": 60.0,
    "geographic_anomaly": 25.0
  },
  "red_flags": [
    "Claim amount significantly higher than historical average",
    "Suspicious timing between incident and claim submission",
    "Missing or insufficient documentation",
    "Round number claim amount (common fraud indicator)"
  ],
  "recommendation": "Detailed investigation required - Critical risk",
  "requires_manual_review": true
}
```

---

## 5. Admin APIs

### Get All Claims (Admin Only)

```bash
curl -X GET http://localhost:8000/admin/claims \
  -H "Authorization: Bearer ADMIN_JWT_TOKEN"
```

### Update Claim Status (Admin Only)

```bash
curl -X PUT http://localhost:8000/admin/claims/789a0123-e89b-12d3-a456-426614174002 \
  -H "Authorization: Bearer ADMIN_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved",
    "reviewer_notes": "All documents verified. Claim approved for payment."
  }'
```

**Response:**
```json
{
  "message": "Claim updated successfully"
}
```

---

## 6. Dashboard Stats APIs

### Get Dashboard Statistics

```bash
curl -X GET http://localhost:8000/stats/dashboard \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**User Response:**
```json
{
  "total_claims": 5,
  "approved_claims": 3,
  "pending_claims": 1,
  "rejected_claims": 1
}
```

**Admin Response:**
```json
{
  "total_claims": 150,
  "approved_claims": 95,
  "pending_claims": 35,
  "rejected_claims": 20,
  "total_users": 50
}
```

---

## Testing Workflow

### Complete End-to-End Test

```bash
#!/bin/bash

# 1. Register
TOKEN=$(curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","full_name":"Test User","phone":"1234567890"}' \
  | jq -r '.token')

echo "Token: $TOKEN"

# 2. Create Claim
CLAIM_ID=$(curl -s -X POST http://localhost:8000/claims/create \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"claim_type":"health","policy_number":"POL-TEST","incident_date":"2024-12-15","description":"Test claim","claim_amount":1000}' \
  | jq -r '.claim_id')

echo "Claim ID: $CLAIM_ID"

# 3. Upload Document
curl -X POST "http://localhost:8000/claims/$CLAIM_ID/upload-document" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sample_bill.jpg"

# 4. Process Claim
curl -X POST "http://localhost:8000/claims/$CLAIM_ID/process" \
  -H "Authorization: Bearer $TOKEN"

# 5. Check Status
curl -X GET "http://localhost:8000/claims/$CLAIM_ID" \
  -H "Authorization: Bearer $TOKEN" \
  | jq '.'
```

---

## Postman Collection

Import this JSON into Postman:

```json
{
  "info": {
    "name": "Insurance Claim Automation API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "baseUrl",
      "value": "http://localhost:8000"
    },
    {
      "key": "token",
      "value": ""
    }
  ],
  "item": [
    {
      "name": "Authentication",
      "item": [
        {
          "name": "Register",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/auth/register",
            "body": {
              "mode": "raw",
              "raw": "{\"email\":\"user@example.com\",\"password\":\"pass123\",\"full_name\":\"John Doe\",\"phone\":\"+1234567890\"}"
            }
          }
        },
        {
          "name": "Login",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/auth/login"
          }
        }
      ]
    }
  ]
}
```

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Invalid credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Not authorized to view this claim"
}
```

### 404 Not Found
```json
{
  "detail": "Claim not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Processing error: ..."
}
```

---

**For interactive API documentation, visit: http://localhost:8000/docs**