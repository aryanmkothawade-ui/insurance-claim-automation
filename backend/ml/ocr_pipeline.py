# =================================================================
# SECTION 1: OCR PIPELINE (MEDICAL BILL PARSER)
# File: backend/ml/ocr_pipeline.py
# =================================================================

"""
OCR Pipeline for Medical Bill Processing
Uses Tesseract + NLP for text extraction and parsing
"""

import pytesseract
from PIL import Image
import cv2
import numpy as np
import re
from datetime import datetime
import json

class MedicalBillOCR:
    def __init__(self):
        # Configure tesseract (update path based on your system)
        # Windows: pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        pass
    
    def preprocess_image(self, image_path):
        """Enhance image quality for better OCR"""
        img = cv2.imread(image_path)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        # Deskew (if needed)
        coords = np.column_stack(np.where(denoised > 0))
        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
        
        (h, w) = denoised.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(denoised, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        
        return rotated
    
    def extract_text(self, image_path):
        """Extract text using Tesseract OCR"""
        try:
            # Preprocess
            processed_img = self.preprocess_image(image_path)
            
            # OCR
            text = pytesseract.image_to_string(processed_img, config='--psm 6')
            
            return text
        except Exception as e:
            print(f"OCR Error: {e}")
            return ""
    
    def parse_medical_bill(self, text):
        """Extract structured data from medical bill text"""
        data = {
            "hospital_name": None,
            "patient_name": None,
            "bill_date": None,
            "admission_date": None,
            "discharge_date": None,
            "total_amount": None,
            "items": [],
            "diagnosis": None,
            "doctor_name": None,
            "bill_number": None
        }
        
        lines = text.split('\n')
        
        # Extract hospital name (usually first few lines)
        for i, line in enumerate(lines[:5]):
            if len(line) > 10 and any(word in line.lower() for word in ['hospital', 'clinic', 'medical', 'healthcare']):
                data["hospital_name"] = line.strip()
                break
        
        # Extract dates
        date_pattern = r'\b(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b'
        dates = re.findall(date_pattern, text)
        if dates:
            data["bill_date"] = dates[0]
            if len(dates) > 1:
                data["admission_date"] = dates[1]
            if len(dates) > 2:
                data["discharge_date"] = dates[2]
        
        # Extract amounts
        amount_pattern = r'(?:Rs\.?|INR|₹)\s*(\d+(?:,\d+)*(?:\.\d{2})?)'
        amounts = re.findall(amount_pattern, text)
        if amounts:
            # Last amount is usually total
            data["total_amount"] = float(amounts[-1].replace(',', ''))
        
        # Alternative amount pattern
        if not data["total_amount"]:
            amount_pattern2 = r'\b(\d+(?:,\d+)*(?:\.\d{2})?)\s*(?:Rs|INR|₹)'
            amounts = re.findall(amount_pattern2, text)
            if amounts:
                data["total_amount"] = float(amounts[-1].replace(',', ''))
        
        # Extract bill number
        bill_patterns = [
            r'Bill\s*(?:No|Number|#)\s*:?\s*([A-Z0-9]+)',
            r'Invoice\s*(?:No|Number|#)\s*:?\s*([A-Z0-9]+)'
        ]
        for pattern in bill_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data["bill_number"] = match.group(1)
                break
        
        # Extract patient name
        name_pattern = r'Patient\s*(?:Name)?\s*:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
        match = re.search(name_pattern, text, re.IGNORECASE)
        if match:
            data["patient_name"] = match.group(1)
        
        # Extract diagnosis
        diagnosis_keywords = ['diagnosis', 'disease', 'condition', 'ailment']
        for i, line in enumerate(lines):
            if any(keyword in line.lower() for keyword in diagnosis_keywords):
                # Next line might contain diagnosis
                if i + 1 < len(lines):
                    data["diagnosis"] = lines[i + 1].strip()
                break
        
        # Extract line items (simplified)
        for line in lines:
            # Look for lines with item and amount
            if re.search(r'\d+(?:,\d+)*(?:\.\d{2})?', line) and len(line.strip()) > 10:
                parts = line.split()
                if len(parts) >= 2:
                    amount_match = re.search(r'(\d+(?:,\d+)*(?:\.\d{2})?)', line)
                    if amount_match:
                        item_name = line[:amount_match.start()].strip()
                        amount = float(amount_match.group(1).replace(',', ''))
                        if item_name and amount > 0:
                            data["items"].append({
                                "description": item_name,
                                "amount": amount
                            })
        
        return data
    
    def process_bill(self, image_path):
        """Complete processing pipeline"""
        print(f"Processing medical bill: {image_path}")
        
        # Extract text
        text = self.extract_text(image_path)
        
        if not text:
            return {
                "success": False,
                "error": "Could not extract text from image",
                "raw_text": ""
            }
        
        # Parse structured data
        parsed_data = self.parse_medical_bill(text)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(parsed_data)
        
        return {
            "success": True,
            "confidence": confidence,
            "data": parsed_data,
            "raw_text": text[:500]  # First 500 chars for reference
        }
    
    def _calculate_confidence(self, data):
        """Calculate confidence score based on extracted fields"""
        total_fields = 7
        filled_fields = sum([
            1 if data.get("hospital_name") else 0,
            1 if data.get("patient_name") else 0,
            1 if data.get("bill_date") else 0,
            1 if data.get("total_amount") else 0,
            1 if data.get("bill_number") else 0,
            1 if data.get("diagnosis") else 0,
            1 if len(data.get("items", [])) > 0 else 0
        ])
        
        return round((filled_fields / total_fields) * 100, 2)


# FastAPI Integration
from fastapi import APIRouter, UploadFile, File, HTTPException
import os

router = APIRouter(prefix="/ml/ocr", tags=["ML - OCR"])

ocr_engine = MedicalBillOCR()

@router.post("/process-medical-bill")
async def process_medical_bill(file: UploadFile = File(...)):
    """Process medical bill image and extract structured data"""
    
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Save temporarily
    temp_path = f"temp_{file.filename}"
    try:
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Process
        result = ocr_engine.process_bill(temp_path)
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
    
    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)