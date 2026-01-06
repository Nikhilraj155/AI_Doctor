from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class PatientInfoSchema(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    date: Optional[str] = None


class TestResultSchema(BaseModel):
    name: str
    value: Optional[float] = None
    value_string: Optional[str] = None
    unit: Optional[str] = None
    normal_range: Optional[str] = None
    status: str = "normal"
    affected_organ: Optional[str] = None


class OrganFindingSchema(BaseModel):
    organ: str
    severity: str = "normal"
    findings: List[str] = []
    color: str = "#39ff14"


class ParsedDataSchema(BaseModel):
    patient_info: PatientInfoSchema = PatientInfoSchema()
    tests: List[TestResultSchema] = []
    summary: Optional[str] = None
    affected_organs: List[str] = []


class ReportCreate(BaseModel):
    filename: str
    file_type: str
    raw_text: Optional[str] = None


class ReportResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    status: str
    parsed_data: Optional[ParsedDataSchema] = None
    organ_findings: List[OrganFindingSchema] = []
    ai_explanation_simple: Optional[str] = None
    ai_explanation_detailed: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ReportListItem(BaseModel):
    id: str
    filename: str
    file_type: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class VisualizationData(BaseModel):
    organ_findings: List[OrganFindingSchema]
    affected_organs: List[str]


class TextInput(BaseModel):
    text: str
