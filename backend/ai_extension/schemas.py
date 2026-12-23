from pydantic import BaseModel, Field
from typing import Optional


class AssessmentRequest(BaseModel):
    description: str = Field(default="", max_length=4000)
    selected_symptoms: list[str] = Field(default_factory=list, max_length=60)
    location: Optional[str] = Field(default=None, max_length=160)
    language: Optional[str] = Field(default=None, max_length=40)


class SymptomExtraction(BaseModel):
    present_symptoms: list[str] = Field(default_factory=list)
    absent_symptoms: list[str] = Field(default_factory=list)
    uncertain_symptoms: list[str] = Field(default_factory=list)
    duration: Optional[str] = None
    severity: Optional[str] = None
    notes: list[str] = Field(default_factory=list)
