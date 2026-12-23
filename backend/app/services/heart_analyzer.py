"""
OpenAI-based heart sound analysis service
Uses GPT-4 for intelligent audio feature interpretation
"""

import numpy as np
import json
from typing import Dict, List, Optional, Tuple
from ..services.openai_service import OpenAIService
from ..prompts import get_analysis_prompt


class HeartSoundAnalyzer:
    """Advanced heart sound analysis using OpenAI GPT-4"""
    
    def __init__(self):
        self.openai_service = OpenAIService()
        self.class_labels = ['normal', 'murmur', 'extrastole', 'artifact']
    
    def analyze_audio_features(
        self, 
        audio_features: Dict,
        analysis_type: str = "standard"
    ) -> Dict:
        """
        Analyze heart sound using OpenAI based on extracted audio features
        
        Args:
            audio_features: Dictionary containing audio analysis results
            analysis_type: Type of analysis (standard/quick/murmur/rhythm/emergency)
            
        Returns:
            Comprehensive analysis results
        """
        if not self.openai_service.is_available:
            return self._fallback_analysis(audio_features)
        
        # Build comprehensive prompt with all audio features
        user_prompt = self._build_analysis_prompt(audio_features, analysis_type)
        system_prompt = get_analysis_prompt(analysis_type)
        
        try:
            # Get analysis from OpenAI
            response = self.openai_service.chat_completion(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,  # Lower for consistent medical analysis
                max_tokens=1000
            )
            
            if not response:
                return self._fallback_analysis(audio_features)
            
            # Parse JSON response
            analysis = self._parse_analysis_response(response)
            
            # Add raw features for reference
            analysis['audio_features'] = audio_features
            analysis['analysis_engine'] = 'openai-gpt4'
            
            return analysis
            
        except Exception as e:
            print(f"OpenAI analysis error: {e}")
            return self._fallback_analysis(audio_features)
    
    def _build_analysis_prompt(self, features: Dict, analysis_type: str) -> str:
        """Build detailed prompt from audio features"""
        
        prompt = f"""
**AUDIO SIGNAL CHARACTERISTICS:**
- Duration: {features.get('duration', 0):.2f} seconds
- Sample Rate: {features.get('sample_rate', 0)} Hz
- Signal Quality: {features.get('signal_quality', 'unknown')}

**FREQUENCY DOMAIN ANALYSIS:**
- Dominant Frequency: {features.get('dominant_frequency', 0):.1f} Hz
- Spectral Centroid: {features.get('spectral_centroid', 0):.1f} Hz
- Spectral Bandwidth: {features.get('spectral_bandwidth', 0):.1f} Hz
- Spectral Rolloff: {features.get('spectral_rolloff', 0):.1f} Hz

**FREQUENCY DISTRIBUTION:**
- Low Frequency Energy (20-150 Hz): {features.get('spectral_energy_low', 0):.3f}
- Mid Frequency Energy (150-400 Hz): {features.get('spectral_energy_mid', 0):.3f}
- High Frequency Energy (400+ Hz): {features.get('spectral_energy_high', 0):.3f}

**TIME DOMAIN ANALYSIS:**
- RMS Energy: {features.get('rms_energy', 0):.4f}
- Zero Crossing Rate: {features.get('zero_crossing_rate', 0):.1f}
- Signal-to-Noise Ratio: {features.get('snr_db', 0):.1f} dB

**RHYTHM ANALYSIS:**
- Heart Rate: {features.get('heart_rate_bpm', 0):.1f} BPM
- Rhythm Regularity: {features.get('rhythm_regularity', 'unknown')}
- Beat Count: {features.get('beat_count', 0)}

**TEMPORAL FEATURES:**
- S1 Peak Count: {features.get('s1_peak_count', 0)}
- S2 Peak Count: {features.get('s2_peak_count', 0)}
- Systolic/Diastolic Ratio: {features.get('systolic_diastolic_ratio', 0):.2f}

**MURMUR DETECTION:**
- Systolic Murmur Detected: {features.get('systolic_murmur_detected', False)}
- Diastolic Murmur Detected: {features.get('diastolic_murmur_detected', False)}
- Murmur Intensity: {features.get('murmur_intensity', 'none')}
- Murmur Frequency Range: {features.get('murmur_frequency_range', 'N/A')}

**ADVANCED FEATURES:**
- Mel-Frequency Cepstral Coefficients (MFCCs): {len(features.get('mfccs', []))} coefficients extracted
- Spectral Contrast: {features.get('spectral_contrast_mean', 0):.3f}
- Chroma Features: {features.get('chroma_stft_mean', 0):.3f}

**ARTIFACT ASSESSMENT:**
- Clipping Detected: {features.get('clipping_detected', False)}
- Silence Ratio: {features.get('silence_ratio', 0):.2%}
- Background Noise Level: {features.get('noise_level', 'unknown')}

---

Based on these comprehensive acoustic measurements, provide your expert cardiac analysis in the following JSON format:

{{
  "predicted_condition": "normal|murmur|extrastole|artifact",
  "probabilities": {{
    "normal": 0.0-1.0,
    "murmur": 0.0-1.0,
    "extrastole": 0.0-1.0,
    "artifact": 0.0-1.0
  }},
  "confidence": 0.0-1.0,
  "clinical_diagnosis": "Primary cardiac finding",
  "detailed_classification": {{
    "main_type": "Systolic|Diastolic|Continuous|None",
    "sub_type": "Crescendo-Decrescendo|Holosystolic|Decrescendo|Decrescendo-Crescendo|None",
    "side_focus": "Left|Right|None",
    "specific_cause": "Specific disease from the classification tree"
  }},
  "differential_diagnosis": ["Most likely", "Second most likely", "Alternative consideration"],
  "pathophysiology": "Brief explanation of underlying mechanism (50-100 words)",
  "murmur_characteristics": {{
    "timing": "systolic|diastolic|continuous|none",
    "grade": "1-6/6 or N/A",
    "location": "aortic|pulmonic|tricuspid|mitral|none",
    "radiation": "description or N/A",
    "quality": "blowing|harsh|musical|rumbling|N/A"
  }},
  "rhythm_assessment": {{
    "regularity": "regular|irregular|regularly_irregular",
    "rate": "bradycardia|normal|tachycardia",
    "abnormal_beats": ["type of abnormality if detected"]
  }},
  "hemodynamic_significance": "benign|mild|moderate|severe",
  "urgency": "routine|priority|urgent|emergent",
  "recommended_workup": [
    "Specific test 1",
    "Specific test 2",
    "Clinical correlation needed"
  ],
  "follow_up": "Specific timeline and recommendations",
  "clinical_pearls": "Key teaching point or important consideration",
  "limitations": "Acoustic diagnosis limitations and need for clinical correlation"
}}

**CRITICAL: Respond ONLY with valid JSON. No additional text before or after.**
"""
        return prompt.strip()
    
    def _parse_analysis_response(self, response: str) -> Dict:
        """Parse JSON response from OpenAI"""
        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if not json_match:
                raise ValueError("No JSON found in response")
            
            data = json.loads(json_match.group())
            
            # Validate probabilities
            probs = data.get('probabilities', {})
            for label in self.class_labels:
                probs.setdefault(label, 0.0)
            
            # Normalize probabilities
            total = sum(probs.values()) or 1.0
            data['probabilities'] = {k: float(v) / total for k, v in probs.items()}
            
            return data
            
        except Exception as e:
            print(f"Failed to parse analysis response: {e}")
            raise
    
    def _fallback_analysis(self, features: Dict) -> Dict:
        """Simple rule-based fallback when OpenAI unavailable"""
        
        # Simple heuristic analysis
        rms = features.get('rms_energy', 0)
        dominant_freq = features.get('dominant_frequency', 0)
        zcr = features.get('zero_crossing_rate', 0)
        
        probabilities = {label: 0.0 for label in self.class_labels}
        
        # Very low energy = artifact
        if rms < 0.02:
            probabilities['artifact'] = 0.8
            probabilities['normal'] = 0.2
            predicted = 'artifact'
        
        # High zero crossing rate = artifact/noise
        elif zcr > 0.3:
            probabilities['artifact'] = 0.7
            probabilities['normal'] = 0.3
            predicted = 'artifact'
        
        # Mid-high frequency content = possible murmur
        elif 150 < dominant_freq < 500:
            probabilities['murmur'] = 0.5
            probabilities['normal'] = 0.3
            probabilities['extrastole'] = 0.2
            predicted = 'murmur'
        
        # Default to normal
        else:
            probabilities['normal'] = 0.6
            probabilities['murmur'] = 0.2
            probabilities['artifact'] = 0.2
            predicted = 'normal'
        
        return {
            'predicted_condition': predicted,
            'probabilities': probabilities,
            'confidence': probabilities[predicted],
            'clinical_diagnosis': 'Automated analysis unavailable',
            'analysis_engine': 'fallback-heuristic',
            'note': 'OpenAI analysis unavailable, using basic heuristics'
        }
    
    def analyze_with_context(
        self,
        audio_features: Dict,
        patient_context: Optional[Dict] = None
    ) -> Dict:
        """
        Analyze with patient clinical context
        
        Args:
            audio_features: Audio analysis results
            patient_context: Patient age, symptoms, history, etc.
            
        Returns:
            Context-aware analysis
        """
        # Add patient context to analysis
        if patient_context:
            audio_features['patient_context'] = patient_context
        
        # Determine analysis type based on context
        analysis_type = "standard"
        if patient_context:
            age = patient_context.get('age', 0)
            if age < 18:
                analysis_type = "pediatric"
            elif patient_context.get('acute_presentation'):
                analysis_type = "emergency"
        
        return self.analyze_audio_features(audio_features, analysis_type)
