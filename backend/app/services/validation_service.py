"""Validation Service - Validate extracted operational data"""

import logging
import re
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class ValidationError:
    """Validation error"""
    def __init__(self, field: str, message: str, severity: str = "error"):
        self.field = field
        self.message = message
        self.severity = severity

    def to_dict(self):
        return {
            "field": self.field,
            "message": self.message,
            "severity": self.severity
        }

class ValidationService:
    """Data validation service"""

    VALID_SHIFTS = ['I', 'II', 'III', 'A', 'B', 'C']
    MACHINE_PATTERN = r'^(?:M[A-Z]\d{4}|M[A-Z]-\d{2,4})$'  # Formats: MX0001 or MC-730
    MIN_QUANTITY = 0
    MAX_QUANTITY = 10000
    MIN_TIME = 0.1
    MAX_TIME = 24.0  # In hours

    @staticmethod
    def validate(extracted_data: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Validate extracted data
        Returns: list of validation errors
        """
        errors = []

        # Check mandatory fields
        if not extracted_data.get("date"):
            errors.append(ValidationError("date", "Date is required", "error").to_dict())
        else:
            if not ValidationService._is_valid_date(extracted_data["date"]):
                errors.append(ValidationError("date", "Invalid date format", "error").to_dict())

        if not extracted_data.get("shift"):
            errors.append(ValidationError("shift", "Shift is required", "error").to_dict())
        else:
            if extracted_data["shift"] not in ValidationService.VALID_SHIFTS:
                errors.append(ValidationError("shift", f"Shift must be one of {ValidationService.VALID_SHIFTS}", "error").to_dict())

        if not extracted_data.get("machine_number"):
            errors.append(ValidationError("machine_number", "Machine number is required", "error").to_dict())
        else:
            if not re.match(ValidationService.MACHINE_PATTERN, extracted_data["machine_number"]):
                errors.append(ValidationError("machine_number", "Invalid machine format. Expected XX0000 or XX-000", "warning").to_dict())

        if extracted_data.get("quantity_produced") is None or extracted_data.get("quantity_produced") == "":
            errors.append(ValidationError("quantity_produced", "Quantity is required", "error").to_dict())
        else:
            qty = extracted_data["quantity_produced"]
            if qty < ValidationService.MIN_QUANTITY or qty > ValidationService.MAX_QUANTITY:
                errors.append(ValidationError("quantity_produced", f"Quantity must be between {ValidationService.MIN_QUANTITY} and {ValidationService.MAX_QUANTITY}", "warning").to_dict())

        # Check time taken
        if extracted_data.get("time_taken"):
            time_val = extracted_data["time_taken"]
            if time_val < ValidationService.MIN_TIME:
                errors.append(ValidationError("time_taken", "Unusually short time taken in hours", "warning").to_dict())
            elif time_val > ValidationService.MAX_TIME:
                errors.append(ValidationError("time_taken", "Time taken in hours exceeds expected range", "warning").to_dict())

        # Check for duplicates (would require DB query in production)
        # if extracted_data.get("work_order_number"):
        #     if check_duplicate_work_order(extracted_data["work_order_number"]):
        #         errors.append(ValidationError("work_order_number", "Duplicate work order detected", "warning").to_dict())

        return errors

    @staticmethod
    def _is_valid_date(date_str: str) -> bool:
        """Check if date is valid"""
        valid_formats = ["%Y-%m-%d", "%d/%m/%y", "%d/%m/%Y", "%d-%m-%y", "%d-%m-%Y"]
        for fmt in valid_formats:
            try:
                datetime.strptime(date_str, fmt)
                return True
            except ValueError:
                continue
        return False

    @staticmethod
    def detect_anomalies(extracted_data: Dict[str, Any], confidence_scores: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Detect operational anomalies
        Returns: list of detected anomalies
        """
        anomalies = []

        # Check for low confidence extraction
        if confidence_scores.get("overall", 0) < 0.6:
            anomalies.append({
                "type": "Low Extraction Confidence",
                "message": f"Overall extraction confidence is {confidence_scores.get('overall', 0):.1%}. Please review manually.",
                "severity": "medium",
                "field": "overall"
            })

        # Check for unusual quantities
        qty = extracted_data.get("quantity_produced", 0)
        if qty and qty > 8000:
            anomalies.append({
                "type": "Unusually High Quantity",
                "message": f"Quantity of {qty} exceeds typical shift production. Verify accuracy.",
                "severity": "high",
                "field": "quantity_produced"
            })

        if qty and qty < 50 and qty > 0:
            anomalies.append({
                "type": "Unusually Low Quantity",
                "message": f"Quantity of {qty} is unusually low. Check for processing errors.",
                "severity": "medium",
                "field": "quantity_produced"
            })

        # Check for unusual time taken
        time_val = extracted_data.get("time_taken", 0)
        if time_val and time_val > 10:  # 10 hours
            anomalies.append({
                "type": "Long Duration Operation",
                "message": f"Operation duration of {time_val} hours exceeds typical.",
                "severity": "low",
                "field": "time_taken"
            })

        # Check for low confidence on critical fields
        critical_fields = ["shift", "machine_number", "quantity_produced"]
        for field in critical_fields:
            if confidence_scores.get(field, 1.0) < 0.7:
                anomalies.append({
                    "type": f"Low Confidence - {field}",
                    "message": f"Low confidence ({confidence_scores.get(field, 0):.1%}) for {field}. Manual review recommended.",
                    "severity": "medium",
                    "field": field
                })

        return anomalies

# Global validation service instance
_validation_service = None

def get_validation_service():
    """Get validation service instance"""
    global _validation_service
    if _validation_service is None:
        _validation_service = ValidationService()
    return _validation_service
