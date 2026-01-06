from datetime import datetime
from typing import Optional, List
from beanie import Document, Indexed, PydanticObjectId
from pydantic import BaseModel


class PatientInfo(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    date: Optional[str] = None


class TestResult(BaseModel):
    name: str
    value: Optional[float] = None
    value_string: Optional[str] = None  # For non-numeric values
    unit: Optional[str] = None
    normal_range: Optional[str] = None
    status: str = "normal"  # normal, mild, critical
    affected_organ: Optional[str] = None


class OrganFinding(BaseModel):
    organ: str
    severity: str = "normal"  # normal, mild, critical
    findings: List[str] = []
    color: str = "#39ff14"  # Default green for normal


class ParsedData(BaseModel):
    patient_info: PatientInfo = PatientInfo()
    tests: List[TestResult] = []
    summary: Optional[str] = None
    affected_organs: List[str] = []


class Report(Document):
    user_id: Indexed(PydanticObjectId)
    filename: str
    file_type: str  # pdf, png, jpg, jpeg, text
    file_path: Optional[str] = None
    raw_text: Optional[str] = None
    parsed_data: Optional[ParsedData] = None
    organ_findings: List[OrganFinding] = []
    ai_explanation_simple: Optional[str] = None
    ai_explanation_detailed: Optional[str] = None
    status: str = "uploaded"  # uploaded, processing, analyzed, error
    error_message: Optional[str] = None
    created_at: datetime = datetime.utcnow()

    class Settings:
        name = "reports"

    class Config:
        json_schema_extra = {
            "example": {
                "filename": "blood_test.pdf",
                "file_type": "pdf",
                "status": "analyzed",
            }
        }
