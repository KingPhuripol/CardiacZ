"""
Audio processing utilities for heart sound analysis.
Handles audio file loading, preprocessing, and feature extraction.
"""

import numpy as np
import librosa
from pathlib import Path
from typing import Dict, Optional, Tuple
from pydub import AudioSegment

from ..core.config import settings
from ..core.logging import logger

class AudioProcessor:
    """Audio processing for heart sound analysis."""
    
    def __init__(self, sample_rate: int = None, duration: float = None):
        self.sample_rate = sample_rate or settings.SAMPLE_RATE
        self.duration = duration or settings.AUDIO_DURATION
    
    def load_audio_file(self, file_path: str) -> Optional[Dict]:
        """
        Load and preprocess audio file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Dictionary with audio data and metadata, or None if failed
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                logger.error(f"Audio file not found: {file_path}")
                return None
            
            audio_data, sr = librosa.load(
                str(file_path),
                sr=self.sample_rate,
                duration=self.duration
            )
            
            if len(audio_data) == 0:
                logger.warning("Loaded audio is empty")
                return None
            
            logger.info(f"Loaded audio: {len(audio_data)} samples at {sr} Hz")
            
            return {
                'raw_audio': audio_data,
                'sample_rate': sr,
                'duration': len(audio_data) / sr,
                'file_path': str(file_path)
            }
            
        except Exception as e:
            logger.error(f"Failed to load audio file: {e}")
            return None
    
    def convert_audio_format(
        self,
        input_path: str,
        output_path: str,
        output_format: str = "wav"
    ) -> bool:
        """
        Convert audio file to different format.
        
        Args:
            input_path: Input file path
            output_path: Output file path
            output_format: Target format (wav, mp3, etc.)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            audio = AudioSegment.from_file(input_path)
            audio.export(output_path, format=output_format)
            logger.info(f"Converted {input_path} to {output_format}")
            return True
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            return False
    
    def extract_features(self, audio_data: np.ndarray) -> Dict:
        """
        Extract audio features for analysis.
        
        Args:
            audio_data: Raw audio signal
            
        Returns:
            Dictionary of extracted features
        """
        try:
            features = {}
            
            features['rms_energy'] = float(np.sqrt(np.mean(audio_data ** 2)))
            
            features['zero_crossing_rate'] = float(
                np.mean(np.abs(np.diff(np.signbit(audio_data))))
            )
            
            fft = np.fft.rfft(audio_data)
            freqs = np.fft.rfftfreq(len(audio_data), 1/self.sample_rate)
            magnitude = np.abs(fft)
            
            if len(magnitude) > 0:
                dom_idx = int(np.argmax(magnitude))
                features['dominant_frequency'] = float(
                    freqs[dom_idx] if dom_idx < len(freqs) else 0.0
                )
            else:
                features['dominant_frequency'] = 0.0
            
            low_freq_mask = (freqs >= 20) & (freqs < 150)
            mid_freq_mask = (freqs >= 150) & (freqs < 500)
            high_freq_mask = (freqs >= 500) & (freqs < 1200)
            
            features['spectral_energy_low'] = float(np.sum(magnitude[low_freq_mask]))
            features['spectral_energy_mid'] = float(np.sum(magnitude[mid_freq_mask]))
            features['spectral_energy_high'] = float(np.sum(magnitude[high_freq_mask]))
            
            features['spectral_centroid'] = float(
                np.sum(freqs * magnitude) / (np.sum(magnitude) + 1e-10)
            )
            
            return features
            
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return {}
    
    def normalize_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """
        Normalize audio signal.
        
        Args:
            audio_data: Raw audio signal
            
        Returns:
            Normalized audio signal
        """
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            return audio_data / max_val
        return audio_data

audio_processor = AudioProcessor()
