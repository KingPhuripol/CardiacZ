"""
OpenAI client service for AI-powered analysis and chat.
Provides centralized OpenAI API integration with proper error handling.
"""

import os
from typing import Dict, List, Optional
from openai import OpenAI

from ..core.config import settings
from ..core.logging import logger

class OpenAIService:
    """Singleton service for OpenAI API interactions."""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client with API key."""
        if not settings.OPENAI_API_KEY:
            logger.warning("OpenAI API key not configured")
            self._client = None
            return
        
        try:
            self._clear_proxy_environment()
            self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info("OpenAI client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            self._client = None
    
    @staticmethod
    def _clear_proxy_environment():
        """Remove proxy-related environment variables that may interfere."""
        proxy_vars = [
            'HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy',
            'NO_PROXY', 'no_proxy', 'REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE',
            'SSL_CERT_FILE', 'SSL_CERT_DIR'
        ]
        for var in proxy_vars:
            os.environ.pop(var, None)
    
    @property
    def is_available(self) -> bool:
        """Check if OpenAI service is available."""
        return self._client is not None
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        max_tokens: int = 500,
        temperature: float = 0.7,
        **kwargs
    ) -> Optional[str]:
        """
        Create a chat completion using OpenAI API.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model name (defaults to configured model)
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature
            **kwargs: Additional parameters for API call
            
        Returns:
            Response text or None if service unavailable
        """
        if not self.is_available:
            logger.warning("OpenAI service not available for chat completion")
            return None
        
        try:
            response = self._client.chat.completions.create(
                model=model or settings.OPENAI_HEART_MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            return None
    
    def transcribe_audio(
        self,
        audio_file_path: str,
        language: str = "th"
    ) -> Optional[str]:
        """
        Transcribe audio file using Whisper API.
        
        Args:
            audio_file_path: Path to audio file
            language: Language code (th or en)
            
        Returns:
            Transcribed text or None if failed
        """
        if not self.is_available:
            logger.warning("OpenAI service not available for transcription")
            return None
        
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = self._client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=language
                )
            return transcript.text.strip()
        except Exception as e:
            logger.error(f"Audio transcription failed: {e}")
            return None

openai_service = OpenAIService()
