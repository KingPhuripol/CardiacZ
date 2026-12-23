"""
Pydantic models for request/response validation.
Defines data structures for API endpoints and internal processing.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class ChatHistory(BaseModel):
    role: str = Field(..., description="Message role: user or assistant")
    text: str = Field(..., description="Message content")

class ChatMessage(BaseModel):
    message: str = Field(..., description="User message")
    history: List[ChatHistory] = Field(default_factory=list)
    context: Optional[Dict] = Field(None, description="Additional context")
    language: str = Field("th", description="Language code: th or en")

class VoiceTalkRequest(BaseModel):
    language: str = Field("th", description="Language code: th or en")
    context: Optional[Dict] = Field(None, description="Conversation context")

class VoiceTalkResponse(BaseModel):
    transcribed_text: str = Field(..., description="Transcribed user speech")
    response_text: str = Field(..., description="AI response text")
    audio_url: str = Field(..., description="URL to response audio file")
    language: str = Field(..., description="Response language")
    timestamp: str = Field(..., description="Response timestamp")

class VoiceConfig(BaseModel):
    language: str = Field("th", description="Voice language")
    voice_speed: float = Field(1.0, ge=0.5, le=2.0)
    voice_gender: str = Field("female", description="Voice gender: male or female")

class PatientProfile(BaseModel):
    id: Optional[str] = None
    name: str = Field(..., description="Patient full name")
    age: str = Field(..., description="Patient age in years")
    gender: str = Field(..., description="Patient gender: male or female")
    symptoms: List[str] = Field(default_factory=list)
    medical_history: List[str] = Field(default_factory=list)
    risk_factors: List[str] = Field(default_factory=list)
    current_medications: str = Field("", description="Current medications")
    additional_info: str = Field("", description="Additional medical information")
    created_at: Optional[str] = None

class PatientCreateRequest(BaseModel):
    name: str
    age: str
    gender: str
    symptoms: List[str] = Field(default_factory=list)
    medical_history: List[str] = Field(default_factory=list)
    risk_factors: List[str] = Field(default_factory=list)
    current_medications: str = ""
    additional_info: str = ""

class PatientUpdateRequest(BaseModel):
    name: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    symptoms: Optional[List[str]] = None
    medical_history: Optional[List[str]] = None
    risk_factors: Optional[List[str]] = None
    current_medications: Optional[str] = None
    additional_info: Optional[str] = None

class AnalysisReportRequest(BaseModel):
    predicted_condition: str
    confidence: float = Field(..., ge=0.0, le=100.0)
    medical_info: Optional[Dict] = None
    is_artifact: bool = False
    probabilities: Optional[Dict] = None
    language: str = "th"
    include_recommendations: bool = True
    include_risk_assessment: bool = True

class PatientInfo(BaseModel):
    age: Optional[int] = None
    gender: Optional[str] = None
    symptoms: Optional[str] = None
    medical_history: Optional[str] = None

class EnhancedAnalysisRequest(BaseModel):
    language: str = "th"
    patient_info: Optional[PatientInfo] = None
    generate_report: bool = True

class AnalysisResult(BaseModel):
    predicted_condition: str = Field(..., description="Detected condition")
    confidence: float = Field(..., ge=0.0, le=100.0)
    probabilities: Dict[str, float] = Field(..., description="Probability distribution")
    medical_info: Dict = Field(..., description="Medical information")
    murmur_classification: Optional[Dict] = None
    reasoning: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())

class HealthResponse(BaseModel):
    status: str = Field(..., description="Health status: healthy or unhealthy")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    version: str = Field(..., description="API version")
    features: Dict[str, bool] = Field(..., description="Available features")

class SystemStatusResponse(BaseModel):
    status: str = Field(..., description="System status")
    features: Dict[str, bool] = Field(..., description="Feature availability")
    models: Dict[str, bool] = Field(..., description="Model availability")
    version: str = Field(..., description="System version")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
