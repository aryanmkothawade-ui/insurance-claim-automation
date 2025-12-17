"""
=================================================================
FRAUD DETECTION PIPELINE - COMPLETE CODE
=================================================================
File: backend/ml/fraud_detection.py

This is the complete fraud detection system using:
- Isolation Forest (Anomaly Detection)
- Feature Engineering
- Risk Scoring
- Red Flag Identification
=================================================================
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
from datetime import datetime, timedelta
from typing import Dict, List
import json

class FraudDetectionEngine:
    def __init__(self):
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            contamination=0.1,  # Assume 10% of claims are fraudulent
            random_state=42,
            n_estimators=100
        )
        self.is_trained = False
        
        # Risk factors and weights
        self.risk_factors = {
            'claim_amount_anomaly': 0.25,
            'claim_frequency': 0.20,
            'time_pattern': 0.15,
            'document_quality': 0.15,
            'behavioral_patterns': 0.15,
            'geographic_anomaly': 0.10
        }
    
    def extract_features(self, claim_data: Dict, user_history: List[Dict]) -> np.ndarray:
        """Extract features for fraud detection"""
        
        features = []
        
        # 1. Claim Amount Features
        claim_amount = claim_data.get('claim_amount', 0)
        features.append(claim_amount)
        
        # Historical average
        if user_history:
            avg_amount = np.mean([c.get('claim_amount', 0) for c in user_history])
            features.append(claim_amount / avg_amount if avg_amount > 0 else 1)
        else:
            features.append(1)
        
        # 2. Claim Frequency
        features.append(len(user_history))
        
        # Recent claims (last 30 days)
        recent_claims = self._count_recent_claims(user_history, days=30)
        features.append(recent_claims)
        
        # 3. Time Patterns
        incident_date = datetime.fromisoformat(claim_data.get('incident_date', datetime.now().isoformat()))
        submission_date = datetime.fromisoformat(claim_data.get('created_at', datetime.now().isoformat()))
        
        # Days between incident and submission
        delay_days = (submission_date - incident_date).days
        features.append(delay_days)
        
        # Submission time (hour of day) - fraudsters often submit at odd hours
        features.append(submission_date.hour)
        
        # Weekend submission (1 if weekend, 0 otherwise)
        features.append(1 if submission_date.weekday() >= 5 else 0)
        
        # 4. Claim Pattern Features
        claim_type_health = 1 if claim_data.get('claim_type') == 'health' else 0
        features.append(claim_type_health)
        
        # Policy age (simulated)
        features.append(np.random.randint(1, 120))  # Months
        
        # 5. Document Features
        num_documents = len(claim_data.get('documents', []))
        features.append(num_documents)
        
        # 6. Behavioral Features
        # Claim description length
        description = claim_data.get('description', '')
        features.append(len(description))
        
        # Description complexity (unique words)
        unique_words = len(set(description.split()))
        features.append(unique_words)
        
        # 7. Amount Patterns
        # Round number check (fraudsters often use round numbers)
        is_round = 1 if claim_amount % 1000 == 0 else 0
        features.append(is_round)
        
        # Suspiciously high amount
        is_high = 1 if claim_amount > 50000 else 0
        features.append(is_high)
        
        return np.array(features).reshape(1, -1)
    
    def _count_recent_claims(self, history: List[Dict], days: int) -> int:
        """Count claims in last N days"""
        cutoff = datetime.now() - timedelta(days=days)
        recent = [
            c for c in history 
            if datetime.fromisoformat(c.get('created_at', '2020-01-01')) > cutoff
        ]
        return len(recent)
    
    def train(self, training_data: List[Dict]):
        """Train fraud detection model"""
        
        print("Training Fraud Detection Model...")
        
        # Extract features from all training claims
        X = []
        for claim in training_data:
            features = self.extract_features(claim, [])
            X.append(features.flatten())
        
        X = np.array(X)
        
        # Standardize features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Isolation Forest
        self.model.fit(X_scaled)
        self.is_trained = True
        
        print(f"Model trained on {len(training_data)} claims")
        
        return self
    
    def predict_fraud(self, claim_data: Dict, user_history: List[Dict]) -> Dict:
        """Predict fraud probability for a claim"""
        
        # Extract features
        features = self.extract_features(claim_data, user_history)
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict anomaly score
        anomaly_score = self.model.decision_function(features_scaled)[0]
        
        # Convert to probability (0-100)
        # Isolation Forest returns negative scores for anomalies
        fraud_score = self._convert_to_probability(anomaly_score)
        
        # Calculate individual risk scores
        risk_breakdown = self._calculate_risk_breakdown(claim_data, user_history)
        
        # Determine risk level
        risk_level = self._determine_risk_level(fraud_score)
        
        # Generate explanation
        red_flags = self._identify_red_flags(claim_data, user_history, risk_breakdown)
        
        return {
            "fraud_score": round(fraud_score, 2),
            "risk_level": risk_level,
            "confidence": round(abs(anomaly_score) * 10, 2),  # Simulated confidence
            "risk_breakdown": risk_breakdown,
            "red_flags": red_flags,
            "recommendation": self._get_recommendation(fraud_score),
            "requires_manual_review": fraud_score > 50
        }
    
    def _convert_to_probability(self, anomaly_score: float) -> float:
        """Convert anomaly score to fraud probability (0-100)"""
        # Isolation Forest scores typically range from -0.5 to 0.5
        # More negative = more anomalous = higher fraud risk
        
        # Normalize to 0-100 scale
        if anomaly_score < -0.3:
            prob = 80 + (abs(anomaly_score + 0.3) * 100)
        elif anomaly_score < 0:
            prob = 50 + (abs(anomaly_score) * 100)
        else:
            prob = 20 + (anomaly_score * 50)
        
        return min(100, max(0, prob))
    
    def _calculate_risk_breakdown(self, claim_data: Dict, user_history: List[Dict]) -> Dict:
        """Calculate risk scores for different factors"""
        
        scores = {}
        
        # 1. Claim Amount Anomaly
        claim_amount = claim_data.get('claim_amount', 0)
        if user_history:
            avg = np.mean([c.get('claim_amount', 0) for c in user_history])
            ratio = claim_amount / avg if avg > 0 else 1
            scores['claim_amount_anomaly'] = min(100, ratio * 30)
        else:
            scores['claim_amount_anomaly'] = 40  # First claim is inherently riskier
        
        # 2. Claim Frequency
        recent_claims = self._count_recent_claims(user_history, 30)
        scores['claim_frequency'] = min(100, recent_claims * 25)
        
        # 3. Time Pattern
        incident_date = datetime.fromisoformat(claim_data.get('incident_date', datetime.now().isoformat()))
        submission_date = datetime.fromisoformat(claim_data.get('created_at', datetime.now().isoformat()))
        delay = (submission_date - incident_date).days
        
        if delay > 30:
            scores['time_pattern'] = 70
        elif delay < 1:
            scores['time_pattern'] = 50
        else:
            scores['time_pattern'] = 20
        
        # 4. Document Quality
        num_docs = len(claim_data.get('documents', []))
        if num_docs == 0:
            scores['document_quality'] = 80
        elif num_docs < 2:
            scores['document_quality'] = 50
        else:
            scores['document_quality'] = 15
        
        # 5. Behavioral Patterns
        description_length = len(claim_data.get('description', ''))
        if description_length < 20:
            scores['behavioral_patterns'] = 60
        elif description_length > 500:
            scores['behavioral_patterns'] = 40
        else:
            scores['behavioral_patterns'] = 20
        
        # 6. Geographic Anomaly (simulated)
        scores['geographic_anomaly'] = np.random.randint(10, 40)
        
        return scores
    
    def _determine_risk_level(self, fraud_score: float) -> str:
        """Determine risk level based on fraud score"""
        if fraud_score < 30:
            return "low"
        elif fraud_score < 60:
            return "medium"
        elif fraud_score < 80:
            return "high"
        else:
            return "critical"
    
    def _identify_red_flags(self, claim_data: Dict, user_history: List[Dict], risk_breakdown: Dict) -> List[str]:
        """Identify specific red flags"""
        
        red_flags = []
        
        # High-risk factors
        for factor, score in risk_breakdown.items():
            if score > 60:
                flag_messages = {
                    'claim_amount_anomaly': "Claim amount significantly higher than historical average",
                    'claim_frequency': "Unusually high claim frequency in recent period",
                    'time_pattern': "Suspicious timing between incident and claim submission",
                    'document_quality': "Missing or insufficient documentation",
                    'behavioral_patterns': "Unusual claim description patterns",
                    'geographic_anomaly': "Claim location inconsistent with user profile"
                }
                red_flags.append(flag_messages.get(factor, f"High risk in {factor}"))
        
        # Additional checks
        if claim_data.get('claim_amount', 0) % 1000 == 0:
            red_flags.append("Round number claim amount (common fraud indicator)")
        
        if len(user_history) == 0 and claim_data.get('claim_amount', 0) > 20000:
            red_flags.append("First claim with high amount")
        
        recent_claims = self._count_recent_claims(user_history, 7)
        if recent_claims >= 2:
            red_flags.append("Multiple claims in short time period")
        
        return red_flags
    
    def _get_recommendation(self, fraud_score: float) -> str:
        """Get action recommendation"""
        if fraud_score < 30:
            return "Auto-approve - Low risk"
        elif fraud_score < 50:
            return "Spot check - Medium risk"
        elif fraud_score < 70:
            return "Manual review required - High risk"
        else:
            return "Detailed investigation required - Critical risk"
    
    def save_model(self, path: str = "fraud_detection_model.pkl"):
        """Save trained model"""
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained
        }, path)
        print(f"Model saved to {path}")
    
    def load_model(self, path: str = "fraud_detection_model.pkl"):
        """Load trained model"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.is_trained = data['is_trained']
        print(f"Model loaded from {path}")


# =================================================================
# FastAPI Integration
# =================================================================

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/ml/fraud", tags=["ML - Fraud Detection"])

fraud_detector = FraudDetectionEngine()

class FraudCheckRequest(BaseModel):
    claim_data: Dict
    user_history: List[Dict] = []

@router.post("/check-fraud")
async def check_fraud(request: FraudCheckRequest):
    """Check claim for fraud indicators"""
    
    try:
        result = fraud_detector.predict_fraud(
            request.claim_data,
            request.user_history
        )
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fraud detection error: {str(e)}")


# =================================================================
# Training Script
# =================================================================

def train_fraud_model():
    """Train fraud detection model with synthetic data"""
    
    print("Generating synthetic training data...")
    
    # Generate synthetic claims
    training_claims = []
    
    for i in range(1000):
        is_fraud = np.random.random() < 0.1  # 10% fraudulent
        
        if is_fraud:
            # Fraudulent claim characteristics
            claim = {
                'claim_id': f'CLAIM_{i}',
                'claim_amount': np.random.choice([10000, 20000, 50000, 100000]),  # Round numbers
                'claim_type': np.random.choice(['health', 'vehicle']),
                'incident_date': (datetime.now() - timedelta(days=np.random.randint(40, 100))).isoformat(),
                'created_at': datetime.now().isoformat(),
                'description': 'Accident',  # Short description
                'documents': [],  # No documents
                'is_fraud': True
            }
        else:
            # Legitimate claim
            claim = {
                'claim_id': f'CLAIM_{i}',
                'claim_amount': np.random.randint(500, 25000),
                'claim_type': np.random.choice(['health', 'vehicle']),
                'incident_date': (datetime.now() - timedelta(days=np.random.randint(1, 14))).isoformat(),
                'created_at': datetime.now().isoformat(),
                'description': 'Detailed description ' * np.random.randint(5, 20),
                'documents': [{'doc_id': f'doc_{j}'} for j in range(np.random.randint(1, 5))],
                'is_fraud': False
            }
        
        training_claims.append(claim)
    
    # Train model
    detector = FraudDetectionEngine()
    detector.train(training_claims)
    
    # Save model
    detector.save_model()
    
    print("Training complete!")
    
    return detector


# =================================================================
# Main Execution (for testing)
# =================================================================

if __name__ == "__main__":
    # Train and demo
    detector = train_fraud_model()
    
    # Test with sample claim
    test_claim = {
        'claim_amount': 50000,
        'claim_type': 'vehicle',
        'incident_date': (datetime.now() - timedelta(days=60)).isoformat(),
        'created_at': datetime.now().isoformat(),
        'description': 'Accident',
        'documents': []
    }
    
    result = detector.predict_fraud(test_claim, [])
    print("\nSample Fraud Check Result:")
    print(json.dumps(result, indent=2))
    
    # Example output:
    """
    {
      "fraud_score": 75.5,
      "risk_level": "high",
      "confidence": 4.2,
      "risk_breakdown": {
        "claim_amount_anomaly": 40.0,
        "claim_frequency": 0.0,
        "time_pattern": 70.0,
        "document_quality": 80.0,
        "behavioral_patterns": 60.0,
        "geographic_anomaly": 25.0
      },
      "red_flags": [
        "Suspicious timing between incident and claim submission",
        "Missing or insufficient documentation",
        "Round number claim amount (common fraud indicator)",
        "First claim with high amount"
      ],
      "recommendation": "Manual review required - High risk",
      "requires_manual_review": true
    }
    """