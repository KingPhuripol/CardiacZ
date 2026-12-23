"""
Configuration management for CardiacZ application.
Centralizes all environment variables and application settings.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Application
    APP_NAME: str = "CardiacZ API"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # API Keys
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # Model Configuration
    HEART_ANALYSIS_ENGINE: str = os.getenv("HEART_ANALYSIS_ENGINE", "hybrid")
    OPENAI_HEART_MODEL: str = os.getenv("HEART_OPENAI_MODEL", "gpt-4o-mini")
    
    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    MODEL_DIR: Path = BASE_DIR / "models"
    MODEL_FILE: Path = MODEL_DIR / "my_model.h5"
    LABELS_FILE: Path = MODEL_DIR / "labels.csv"
    TEMP_AUDIO_DIR: Path = BASE_DIR / "temp_audio"
    
    # ML Configuration
    CLASS_LABELS: list = ["normal", "murmur", "extrastole", "artifact"]
    ADVANCED_CLASS_LABELS: list = [
        "normal", "murmur", "mitral_stenosis", 
        "aortic_stenosis", "tachycardia", "bradycardia"
    ]
    
    # Feature Flags
    TENSORFLOW_AVAILABLE: bool = True
    OPENAI_AVAILABLE: bool = True
    SCIPY_AVAILABLE: bool = True
    SPEECH_AVAILABLE: bool = True
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 1
    
    # CORS
    CORS_ORIGINS: list = ["*"]
    
    # Audio Processing
    SAMPLE_RATE: int = 22050
    AUDIO_DURATION: float = 5.0
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.TEMP_AUDIO_DIR.mkdir(exist_ok=True, parents=True)
        
        try:
            import tensorflow as tf
            self.TENSORFLOW_AVAILABLE = True
        except ImportError:
            self.TENSORFLOW_AVAILABLE = False
            
        try:
            import openai
            self.OPENAI_AVAILABLE = bool(self.OPENAI_API_KEY)
        except ImportError:
            self.OPENAI_AVAILABLE = False
            
        try:
            import scipy
            self.SCIPY_AVAILABLE = True
        except ImportError:
            self.SCIPY_AVAILABLE = False
            
        try:
            import speech_recognition
            from gtts import gTTS
            self.SPEECH_AVAILABLE = True
        except ImportError:
            self.SPEECH_AVAILABLE = False

settings = Settings()
