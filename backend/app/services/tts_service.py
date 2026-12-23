"""
ElevenLabs Text-to-Speech Service for CardiacZ
Uses ElevenLabs API for high-quality Thai female voice (Maya)
"""

import os
from typing import Optional
from pathlib import Path
from datetime import datetime

from ..core.logging import logger

# ElevenLabs configuration
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "827c62bcba0d3823e674b06cca2a6a22ac4c4780fd1d8a0de1cd390dd1379f9c")
ELEVENLABS_VOICE_ID = "B8gJV1IhpuegLxdpXFOE"  # Maya (Female Thai voice)
ELEVENLABS_MODEL_ID = "eleven_multilingual_v2"  # Best for Thai language

# Try importing ElevenLabs
try:
    from elevenlabs.client import ElevenLabs
    ELEVENLABS_AVAILABLE = True
    logger.info("ElevenLabs library loaded successfully")
except ImportError:
    ELEVENLABS_AVAILABLE = False
    logger.warning("ElevenLabs library not available, falling back to gTTS")

# Fallback to gTTS
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False


class TTSService:
    """Text-to-Speech service using ElevenLabs with gTTS fallback."""
    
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
        """Initialize ElevenLabs client."""
        if not ELEVENLABS_AVAILABLE:
            logger.warning("ElevenLabs not available, will use gTTS fallback")
            self._client = None
            return
        
        if not ELEVENLABS_API_KEY:
            logger.warning("ElevenLabs API key not configured, will use gTTS fallback")
            self._client = None
            return
        
        try:
            self._client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
            logger.info("ElevenLabs client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize ElevenLabs client: {e}")
            self._client = None
    
    @property
    def is_elevenlabs_available(self) -> bool:
        """Check if ElevenLabs service is available."""
        return self._client is not None
    
    def text_to_speech(
        self,
        text: str,
        output_path: str,
        language: str = "th"
    ) -> Optional[str]:
        """
        Convert text to speech and save to file.
        
        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            language: Language code (th or en)
            
        Returns:
            Path to the generated audio file or None if failed
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for TTS")
            return None
        
        # Try ElevenLabs first
        if self.is_elevenlabs_available:
            result = self._generate_elevenlabs(text, output_path)
            if result:
                return result
            logger.warning("ElevenLabs generation failed, falling back to gTTS")
        
        # Fallback to gTTS
        if GTTS_AVAILABLE:
            return self._generate_gtts(text, output_path, language)
        
        logger.error("No TTS service available")
        return None
    
    def _generate_elevenlabs(self, text: str, output_path: str) -> Optional[str]:
        """Generate speech using ElevenLabs API."""
        try:
            logger.info(f"Generating speech with ElevenLabs (voice: Maya)")
            
            audio = self._client.text_to_speech.convert(
                voice_id=ELEVENLABS_VOICE_ID,
                model_id=ELEVENLABS_MODEL_ID,
                text=text,
                output_format="mp3_44100_128",
            )
            
            # Write audio chunks to file
            with open(output_path, "wb") as f:
                for chunk in audio:
                    f.write(chunk)
            
            logger.info(f"ElevenLabs audio saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"ElevenLabs TTS error: {e}")
            return None
    
    def _generate_gtts(self, text: str, output_path: str, language: str) -> Optional[str]:
        """Generate speech using gTTS as fallback."""
        try:
            logger.info(f"Generating speech with gTTS (language: {language})")
            
            lang_code = "th" if language == "th" else "en"
            tts = gTTS(text=text, lang=lang_code, slow=False)
            tts.save(output_path)
            
            logger.info(f"gTTS audio saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"gTTS error: {e}")
            return None
    
    def generate_speech_for_response(
        self,
        text: str,
        temp_audio_dir: Path,
        language: str = "th"
    ) -> Optional[str]:
        """
        Generate speech for a response and save to temp directory.
        
        Args:
            text: Response text to convert
            temp_audio_dir: Directory to save audio file
            language: Language code
            
        Returns:
            Path to the generated audio file
        """
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        audio_filename = f"response_{timestamp}.mp3"
        audio_file_path = temp_audio_dir / audio_filename
        
        return self.text_to_speech(text, str(audio_file_path), language)


# Singleton instance
tts_service = TTSService()
