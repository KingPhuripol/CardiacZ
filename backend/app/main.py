import io
import os
import sys
import tempfile
import shutil
from pathlib import Path
import uvicorn
import numpy as np
import librosa
from pydub import AudioSegment
import json
import base64
import threading
import time
import uuid
import hashlib
import re
import inspect
from datetime import datetime
# Import SciPy for advanced signal processing
try:
    from scipy.signal import find_peaks, hilbert
    SCIPY_AVAILABLE = True
except ImportError:
    print("SciPy not available, some advanced analysis features disabled")
    SCIPY_AVAILABLE = False
    def find_peaks(data, **kwargs):
        # Simple peak detection fallback
        peaks = []
        for i in range(1, len(data)-1):
            if data[i] > data[i-1] and data[i] > data[i+1]:
                peaks.append(i)
        return np.array(peaks), {}
    def hilbert(data):
        # Simple envelope estimation fallback
        return data + 1j * np.zeros_like(data)
# Import OpenAI with error handling
try:
    import openai
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except Exception as e:
    print(f"Error importing OpenAI: {e}")
    openai = None
    OpenAI = None
    OPENAI_AVAILABLE = False

# Import speech processing libraries with error handling
try:
    import speech_recognition as sr
    from gtts import gTTS
    SPEECH_AVAILABLE = True
    print("Speech recognition and TTS libraries loaded successfully")
except Exception as e:
    print(f"Warning: Speech processing libraries not available: {e}")
    sr = None
    gTTS = None
    SPEECH_AVAILABLE = False

from typing import Dict, List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, WebSocket, WebSocketDisconnect, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pydantic import BaseModel

# --- App Setup ---
app = FastAPI(
    title="CardiacZ API",
    description="API for heart sound analysis, health chatbot, and voice conversation.",
    version="1.0.0"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Load Environment and Models ---
load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
# Heart analysis engine selection: 'local' (TensorFlow only), 'openai' (OpenAI only), or 'hybrid' (both)
HEART_ANALYSIS_ENGINE = os.getenv('HEART_ANALYSIS_ENGINE', 'hybrid').lower()
OPENAI_HEART_MODEL = os.getenv('HEART_OPENAI_MODEL', 'gpt-4o-mini')  # model for analysis and reasoning
if HEART_ANALYSIS_ENGINE not in ['local', 'openai', 'hybrid']:
    print(f"Invalid HEART_ANALYSIS_ENGINE '{HEART_ANALYSIS_ENGINE}', defaulting to 'hybrid'")
    HEART_ANALYSIS_ENGINE = 'hybrid'
print(f"Heart analysis engine: {HEART_ANALYSIS_ENGINE}")
if not OPENAI_API_KEY:
    print("WARNING: OPENAI_API_KEY environment variable not set. Chatbot functionality will be disabled.")

# Initialize OpenAI client only when needed to avoid proxy issues
client = None

# Clear any proxy-related environment variables that might interfere with OpenAI client
def clear_proxy_env():
    """Clear proxy environment variables that might interfere with OpenAI client."""
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'NO_PROXY', 'no_proxy']
    cleared_vars = []
    for var in proxy_vars:
        if var in os.environ:
            cleared_vars.append(var)
            del os.environ[var]
    if cleared_vars:
        print(f"Cleared proxy environment variables: {', '.join(cleared_vars)}")
    else:
        print("No proxy environment variables found to clear")
    
    # Also clear any other environment variables that might interfere
    # Check for any environment variables that might contain 'proxy' or 'PROXY'
    all_env_vars = list(os.environ.keys())
    for var in all_env_vars:
        if 'proxy' in var.lower() and var not in proxy_vars:
            print(f"Found additional proxy-related variable: {var}")
            del os.environ[var]
    
    # Clear any other environment variables that might interfere with OpenAI
    # Check for common variables that might be passed to HTTP clients
    http_vars = ['REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE', 'SSL_CERT_FILE', 'SSL_CERT_DIR']
    for var in http_vars:
        if var in os.environ:
            print(f"Clearing HTTP-related variable: {var}")
            del os.environ[var]

# Default class labels (used for OpenAI engine or fallback)
CLASS_LABELS = ['normal', 'murmur', 'extrastole', 'artifact']

def openai_analyze_prediction(local_prediction, probabilities, audio_features):
    """Use OpenAI to analyze local model prediction and provide detailed reasoning.
    Returns enhanced analysis with reasoning and confidence assessment.
    """
    global client
    
    # Import new analyzer service
    from app.services.heart_analyzer import HeartSoundAnalyzer
    from app.prompts import HEART_SOUND_ANALYSIS_SYSTEM_PROMPT
    
    if not OPENAI_API_KEY or not OPENAI_AVAILABLE:
        return {
            'enhanced_reasoning': 'OpenAI analysis unavailable',
            'confidence_assessment': 'Based on local model only',
            'clinical_interpretation': f"Local model prediction: {max(probabilities, key=probabilities.get)}",
            'enhanced_confidence': max(probabilities.values())
        }
    
    # Initialize client if needed
    if client is None:
        clear_proxy_env()
        try:
            client = OpenAI(api_key=OPENAI_API_KEY)
        except Exception as e:
            print(f"Failed to init OpenAI client: {e}")
            return {
                'enhanced_reasoning': 'OpenAI client initialization failed',
                'confidence_assessment': 'Based on local model only',
                'clinical_interpretation': f"Local model prediction: {max(probabilities, key=probabilities.get)}",
                'enhanced_confidence': max(probabilities.values())
            }
    
    try:
        # Use new heart sound analyzer
        analyzer = HeartSoundAnalyzer()
        
        # Prepare features dictionary
        features_dict = {
            **audio_features,
            'local_model_prediction': max(probabilities, key=probabilities.get),
            'local_model_confidence': max(probabilities.values()),
            'local_model_probabilities': probabilities
        }
        
        # Get comprehensive analysis
        analysis = analyzer.analyze_audio_features(features_dict, analysis_type="standard")
        
        # Convert to expected format for backward compatibility
        result = {
            'enhanced_reasoning': analysis.get('pathophysiology', 'Analysis completed'),
            'confidence_assessment': f"Confidence: {analysis.get('confidence', 0):.1%}",
            'feature_analysis': analysis.get('murmur_characteristics', {}),
            'clinical_interpretation': analysis.get('clinical_diagnosis', 'See detailed analysis'),
            'recommendations': analysis.get('recommended_workup', []),
            'enhanced_confidence': analysis.get('confidence', 0),
            'full_analysis': analysis  # Include complete analysis
        }
        
        return result
        
        content = response.choices[0].message.content.strip()
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        
    except Exception as e:
        print(f"OpenAI analysis error: {e}")
        # Return fallback analysis
        predicted_class = max(probabilities, key=probabilities.get)
        confidence = max(probabilities.values())
        return {
            'enhanced_reasoning': f"Analysis error: {str(e)}",
            'confidence_assessment': 'Based on local model only',
            'clinical_interpretation': f"Local model prediction: {predicted_class}",
            'enhanced_confidence': confidence
        }

def analyze_heart_rate_advanced(audio_signal, sample_rate):
    """Advanced heart rate analysis using improved peak detection"""
    try:
        # Apply bandpass filter to enhance heart sounds (20-200 Hz)
        nyquist = sample_rate / 2
        low = 20 / nyquist
        high = 200 / nyquist
        
        try:
            from scipy.signal import butter, filtfilt
            b, a = butter(4, [low, high], btype='band')
            filtered_signal = filtfilt(b, a, audio_signal)
        except:
            filtered_signal = audio_signal
        
        # Energy envelope with improved smoothing
        envelope = np.abs(filtered_signal)
        
        # Use longer smoothing window for better heart beat detection
        window_size = int(sample_rate * 0.1)  # 100ms window
        if window_size > 0:
            smoothed = np.convolve(envelope, np.ones(window_size)/window_size, mode='same')
        else:
            smoothed = envelope
        
        # Improved peak detection with better parameters
        from scipy.signal import find_peaks
        
        # Calculate dynamic threshold
        mean_val = np.mean(smoothed)
        std_val = np.std(smoothed)
        threshold = mean_val + 0.3 * std_val  # Lower threshold for better detection
        
        # Find peaks with proper distance constraint - allow both individual sounds and cardiac cycles
        min_distance = int(sample_rate * 0.3)  # Minimum 300ms between peaks (allows up to 200 BPM)
        
        peaks, _ = find_peaks(smoothed, 
                             height=threshold,
                             distance=min_distance)
        
        # Calculate heart rate with bounds checking
        if len(peaks) > 1:
            intervals = np.diff(peaks) / sample_rate  # Convert to seconds
            # Smart heart rate detection - differentiate between S1 and S2 sounds and true cardiac cycles
            valid_intervals = intervals[(intervals > 0.3) & (intervals < 2.0)]
            
            if len(valid_intervals) >= 4:
                # Analyze interval distribution to detect S1-S2 pattern
                interval_mean = np.mean(valid_intervals)
                interval_std = np.std(valid_intervals)
                
                # If intervals are very consistent, likely detecting cardiac cycles correctly
                if interval_std / interval_mean < 0.3:  # Low variability
                    avg_interval = interval_mean
                    estimated_bpm = 60 / avg_interval
                    hrv = interval_std / interval_mean
                else:
                    # High variability suggests we're detecting both S1 and S2
                    # Try to find the dominant rhythm by clustering intervals
                    sorted_intervals = np.sort(valid_intervals)
                    
                    # Look for two clusters (short: S1→S2, long: S2→S1)
                    mid_point = len(sorted_intervals) // 2
                    short_group = sorted_intervals[:mid_point]
                    long_group = sorted_intervals[mid_point:]
                    
                    short_mean = np.mean(short_group)
                    long_mean = np.mean(long_group)
                    
                    # If there's a clear difference, combine them as cardiac cycles
                    # BUT only if the combined cycle gives a realistic heart rate (30-200 BPM)
                    if long_mean / short_mean > 1.8:  # Very clear S1-S2 pattern
                        cardiac_cycle_duration = short_mean + long_mean
                        potential_bpm = 60 / cardiac_cycle_duration
                        
                        # Only use combined cycle if it results in reasonable BPM
                        if 30 <= potential_bpm <= 200:
                            estimated_bpm = potential_bpm
                            hrv = np.std([short_mean + long_mean]) / cardiac_cycle_duration
                        else:
                            # Fall back to simple average if combined gives unrealistic BPM
                            avg_interval = interval_mean
                            estimated_bpm = 60 / avg_interval
                            hrv = interval_std / interval_mean
                    else:
                        # Similar intervals - use average
                        avg_interval = interval_mean
                        estimated_bpm = 60 / avg_interval  
                        hrv = interval_std / interval_mean
            else:
                # Few intervals - use simple average
                if len(valid_intervals) > 0:
                    avg_interval = np.mean(valid_intervals)
                    estimated_bpm = 60 / avg_interval
                    hrv = np.std(valid_intervals) / np.mean(valid_intervals) if np.mean(valid_intervals) > 0 else 0
                else:
                    estimated_bpm = 72
                    hrv = 0
                
            # Apply physiological bounds
            estimated_bpm = np.clip(estimated_bpm, 30, 200)
        else:
            estimated_bpm = 72  # Default
            hrv = 0
        
        # Add confidence based on number of detected beats
        confidence = min(1.0, len(peaks) / 5.0) if len(peaks) > 0 else 0.1
        
        return {
            'estimated_bpm': estimated_bpm,
            'heart_rate_variability': hrv,
            'num_beats': len(peaks),
            'regularity': 1 - min(hrv, 1.0),  # 1 = very regular, 0 = very irregular
            'confidence': confidence
        }
    except Exception as e:
        print(f"Error in heart rate analysis: {e}")
        return {'estimated_bpm': 72, 'heart_rate_variability': 0, 'num_beats': 0, 'regularity': 0.5}

def analyze_spectral_features_advanced(audio_signal, sample_rate):
    """Advanced spectral analysis for cardiac sounds"""
    try:
        # FFT analysis
        fft = np.fft.rfft(audio_signal)
        freqs = np.fft.rfftfreq(len(audio_signal), 1/sample_rate)
        magnitude = np.abs(fft)
        
        # Cardiac frequency bands
        low_freq_mask = (freqs >= 20) & (freqs < 150)    # S1/S2 heart sounds
        mid_freq_mask = (freqs >= 150) & (freqs < 500)   # Murmurs
        high_freq_mask = (freqs >= 500) & (freqs < 1200) # High-pitched sounds
        
        energy_20_150hz = np.sum(magnitude[low_freq_mask])
        energy_150_500hz = np.sum(magnitude[mid_freq_mask])
        energy_500_1200hz = np.sum(magnitude[high_freq_mask])
        
        total_energy = energy_20_150hz + energy_150_500hz + energy_500_1200hz
        
        # Spectral centroid (frequency center of mass)
        if total_energy > 0:
            spectral_centroid = np.sum(freqs * magnitude) / np.sum(magnitude)
        else:
            spectral_centroid = 0
        
        # Dominant frequency
        if len(magnitude) > 0:
            dom_idx = np.argmax(magnitude)
            dominant_frequency = freqs[dom_idx] if dom_idx < len(freqs) else 0
        else:
            dominant_frequency = 0
        
        # Murmur intensity estimation based on mid-frequency energy
        if total_energy > 0:
            murmur_intensity = energy_150_500hz / total_energy
        else:
            murmur_intensity = 0
        
        return {
            'energy_20_150hz': energy_20_150hz,
            'energy_150_500hz': energy_150_500hz,
            'energy_500_1200hz': energy_500_1200hz,
            'spectral_centroid': spectral_centroid,
            'dominant_frequency': dominant_frequency,
            'murmur_intensity': murmur_intensity
        }
    except Exception as e:
        print(f"Error in spectral analysis: {e}")
        return {
            'energy_20_150hz': 0, 'energy_150_500hz': 0, 'energy_500_1200hz': 0,
            'spectral_centroid': 0, 'dominant_frequency': 0, 'murmur_intensity': 0
        }

def analyze_cardiac_rhythm(audio_signal, sample_rate):
    """Analyze cardiac rhythm regularity"""
    try:
        # Energy envelope
        envelope = np.abs(audio_signal)
        window_size = int(sample_rate * 0.02)  # 20ms
        if window_size > 0:
            smoothed = np.convolve(envelope, np.ones(window_size)/window_size, mode='same')
        else:
            smoothed = envelope
        
        # Find beats
        threshold = np.mean(smoothed) + 0.3 * np.std(smoothed)
        beats = []
        min_distance = int(sample_rate * 0.2)  # 200ms minimum
        
        for i in range(min_distance, len(smoothed) - min_distance):
            if smoothed[i] > threshold:
                is_local_max = True
                for j in range(max(0, i - min_distance//4), min(len(smoothed), i + min_distance//4)):
                    if smoothed[j] > smoothed[i]:
                        is_local_max = False
                        break
                if is_local_max:
                    beats.append(i)
        
        # Calculate regularity
        if len(beats) > 2:
            intervals = np.diff(beats)
            mean_interval = np.mean(intervals)
            std_interval = np.std(intervals)
            regularity = 1 - (std_interval / (mean_interval + 1e-10))
            regularity = max(0, min(1, regularity))
        else:
            regularity = 0.5
        
        return {
            'regularity': regularity,
            'num_detected_beats': len(beats)
        }
    except Exception as e:
        print(f"Error in rhythm analysis: {e}")
        return {'regularity': 0.5, 'num_detected_beats': 0}

def analyze_sound_morphology(audio_signal, sample_rate):
    """Analyze heart sound morphology"""
    try:
        # Simple S1/S2 analysis
        envelope = np.abs(audio_signal)
        window_size = int(sample_rate * 0.05)
        if window_size > 0:
            smoothed = np.convolve(envelope, np.ones(window_size)/window_size, mode='same')
        else:
            smoothed = envelope
        
        # Find major peaks (S1 and S2)
        threshold = np.mean(smoothed) + 0.5 * np.std(smoothed)
        peaks = []
        min_distance = int(sample_rate * 0.1)  # 100ms
        
        for i in range(min_distance, len(smoothed) - min_distance):
            if smoothed[i] > threshold:
                is_peak = True
                for j in range(max(0, i - min_distance//2), min(len(smoothed), i + min_distance//2)):
                    if smoothed[j] > smoothed[i]:
                        is_peak = False
                        break
                if is_peak:
                    peaks.append(i)
        
        # Analyze peak characteristics
        has_extra_sounds = len(peaks) > 2 * (len(audio_signal) / sample_rate / 0.8)  # More peaks than expected
        
        # S1/S2 ratio estimation
        if len(peaks) >= 2:
            s1_amplitude = smoothed[peaks[0]]
            s2_amplitude = smoothed[peaks[1]]
            s1_s2_ratio = s1_amplitude / (s2_amplitude + 1e-10)
        else:
            s1_s2_ratio = 1.0
        
        return {
            'has_extra_sounds': has_extra_sounds,
            's1_s2_ratio': s1_s2_ratio,
            'num_major_peaks': len(peaks)
        }
    except Exception as e:
        print(f"Error in morphology analysis: {e}")
        return {'has_extra_sounds': False, 's1_s2_ratio': 1.0, 'num_major_peaks': 0}

def predict_heart_condition_advanced(audio_data):
    """
    Advanced rule-based heart condition prediction using sophisticated signal processing
    Returns (np_array_probs, probability_dict, predicted_label, confidence, reasoning)
    """
    try:
        # Extract audio features
        raw_audio = audio_data['raw_audio']
        sample_rate = audio_data['sample_rate']
        duration = len(raw_audio) / sample_rate
        
        # Initialize prediction scores
        condition_scores = {
            'normal': 0.0,
            'murmur': 0.0,
            'mitral_stenosis': 0.0,
            'aortic_stenosis': 0.0,
            'tachycardia': 0.0,
            'bradycardia': 0.0
        }
        
        reasoning_parts = []
        
        # 1. ENHANCED HEART RATE ANALYSIS
        hr_analysis = analyze_heart_rate_advanced(raw_audio, sample_rate)
        heart_rate = hr_analysis.get('estimated_bpm', 72)
        confidence_hr = hr_analysis.get('confidence', 0.5)
        
        # Conservative rhythm disorder detection for better accuracy
        if heart_rate > 120:  # More conservative threshold for tachycardia
            condition_scores['tachycardia'] += 0.8
            condition_scores['normal'] -= 0.3
            reasoning_parts.append(f"Tachycardia detected: {heart_rate:.0f} BPM > 120")
        elif heart_rate > 105:  # Mild tachycardia 
            condition_scores['tachycardia'] += 0.4
            condition_scores['normal'] += 0.1  # Still somewhat normal
            reasoning_parts.append(f"Mild tachycardia: {heart_rate:.0f} BPM (105-120)")
        elif heart_rate < 45:  # More conservative threshold for bradycardia
            condition_scores['bradycardia'] += 0.8
            condition_scores['normal'] -= 0.3
            reasoning_parts.append(f"Bradycardia detected: {heart_rate:.0f} BPM < 45")
        elif heart_rate < 55:  # Mild bradycardia
            condition_scores['bradycardia'] += 0.4
            condition_scores['normal'] += 0.1  # Still somewhat normal
            reasoning_parts.append(f"Mild bradycardia: {heart_rate:.0f} BPM (45-55)")
        else:  # Normal range: 55-105 BPM
            condition_scores['normal'] += 0.5
            reasoning_parts.append(f"Heart rate {heart_rate:.0f} BPM is within normal range")
        
        # 2. SPECTRAL ANALYSIS FOR MURMUR DETECTION
        spectral_features = analyze_spectral_features_advanced(raw_audio, sample_rate)
        
        # Calculate frequency ratios
        total_energy = (spectral_features['energy_20_150hz'] + 
                       spectral_features['energy_150_500hz'] + 
                       spectral_features['energy_500_1200hz'])
        
        if total_energy > 0:
            low_ratio = spectral_features['energy_20_150hz'] / total_energy
            mid_ratio = spectral_features['energy_150_500hz'] / total_energy
            high_ratio = spectral_features['energy_500_1200hz'] / total_energy
        else:
            low_ratio = mid_ratio = high_ratio = 0.33
        
        # 3. ENHANCED MURMUR CLASSIFICATION
        murmur_intensity = spectral_features['murmur_intensity']
        spectral_centroid = spectral_features['spectral_centroid']
        
        if murmur_intensity > 0.5:  # Higher threshold for confident murmur detection
            # Strong murmur detected - analyze characteristics
            condition_scores['murmur'] += 0.6
            condition_scores['normal'] -= 0.4
            reasoning_parts.append(f"Strong murmur detected (intensity: {murmur_intensity:.2f})")
            
            # Enhanced murmur subtype classification with more liberal thresholds
            # Aortic stenosis: typically higher pitched, systolic
            if spectral_centroid > 300 or high_ratio > 0.30:
                condition_scores['aortic_stenosis'] += 0.8
                condition_scores['murmur'] -= 0.2  # Transfer from generic murmur
                reasoning_parts.append("High-frequency characteristics suggest aortic stenosis")
            
            # Mitral stenosis: typically lower pitched, diastolic rumble
            elif spectral_centroid < 250 or low_ratio > 0.45:
                condition_scores['mitral_stenosis'] += 0.8
                condition_scores['murmur'] -= 0.2  # Transfer from generic murmur
                reasoning_parts.append("Low-frequency rumble characteristics suggest mitral stenosis")
            
            # General murmur if not specific valve disease
            else:
                condition_scores['murmur'] += 0.5
                reasoning_parts.append("Non-specific murmur characteristics")
                
        elif murmur_intensity > 0.25:  # Moderate murmur threshold
            # Moderate murmur - also check for valve characteristics
            condition_scores['murmur'] += 0.3
            condition_scores['normal'] -= 0.1
            reasoning_parts.append(f"Moderate murmur detected (intensity: {murmur_intensity:.2f})")
            
            # Check for valve conditions even with moderate intensity
            if spectral_centroid > 300 or high_ratio > 0.30:
                condition_scores['aortic_stenosis'] += 0.5
                condition_scores['murmur'] -= 0.1
                reasoning_parts.append("Moderate-intensity aortic stenosis characteristics")
            elif spectral_centroid < 250 or low_ratio > 0.45:
                condition_scores['mitral_stenosis'] += 0.5
                condition_scores['murmur'] -= 0.1
                reasoning_parts.append("Moderate-intensity mitral stenosis characteristics")
        elif murmur_intensity > 0.10:  # Mild murmur threshold
            # Very mild murmur - could be normal variant
            condition_scores['murmur'] += 0.2
            condition_scores['normal'] += 0.2  # Still mostly normal
            reasoning_parts.append(f"Mild murmur detected (intensity: {murmur_intensity:.2f})")
        else:
            # Clean signal - strong normal indication
            condition_scores['normal'] += 0.6
            reasoning_parts.append("No significant murmur detected")
        
        # 4. RHYTHM ANALYSIS
        rhythm_analysis = analyze_cardiac_rhythm(raw_audio, sample_rate)
        
        if rhythm_analysis['regularity'] > 0.8:
            condition_scores['normal'] += 0.2
            reasoning_parts.append("Regular cardiac rhythm detected")
        elif rhythm_analysis['regularity'] < 0.6:
            condition_scores['murmur'] += 0.1
            condition_scores['normal'] -= 0.1
            reasoning_parts.append("Irregular rhythm suggests possible pathology")
        
        # 5. MORPHOLOGY ANALYSIS
        morphology = analyze_sound_morphology(raw_audio, sample_rate)
        
        if morphology['has_extra_sounds']:
            condition_scores['murmur'] += 0.2
            condition_scores['normal'] -= 0.2
            reasoning_parts.append("Extra heart sounds detected")
            
        # S1/S2 ratio analysis
        if morphology['s1_s2_ratio'] > 1.8:
            condition_scores['mitral_stenosis'] += 0.2
            reasoning_parts.append("Abnormal S1/S2 ratio suggests mitral valve pathology")
        elif morphology['s1_s2_ratio'] < 0.6:
            condition_scores['aortic_stenosis'] += 0.2
            reasoning_parts.append("Weak S1 relative to S2 suggests aortic pathology")
        
        # 6. APPLY CLINICAL CONSTRAINTS AND NORMALIZATION
        # Ensure non-negative scores
        for condition in condition_scores:
            condition_scores[condition] = max(0.0, condition_scores[condition])
        
        # Enhanced clinical logic constraints with better balance
        if heart_rate > 120:
            # Strong tachycardia - boost significantly
            condition_scores['tachycardia'] += 0.4
            # Reduce competing diagnoses moderately
            for cond in ['normal', 'mitral_stenosis', 'aortic_stenosis']:
                condition_scores[cond] *= 0.5
        elif heart_rate < 45:
            # Strong bradycardia - boost significantly
            condition_scores['bradycardia'] += 0.4
            # Reduce competing diagnoses moderately
            for cond in ['normal', 'mitral_stenosis', 'aortic_stenosis']:
                condition_scores[cond] *= 0.5
        
        # Valve condition preferences (but allow coexistence)
        if condition_scores['aortic_stenosis'] > 0.6:
            condition_scores['mitral_stenosis'] *= 0.5
        elif condition_scores['mitral_stenosis'] > 0.6:
            condition_scores['aortic_stenosis'] *= 0.5
        
        # Normal bias for borderline cases
        if (condition_scores['normal'] > 0.4 and 
            max(condition_scores['murmur'], condition_scores['tachycardia'], condition_scores['bradycardia']) < 0.5):
            condition_scores['normal'] += 0.2
        
        # Normalize to probabilities
        total_score = sum(condition_scores.values())
        if total_score > 0:
            for condition in condition_scores:
                condition_scores[condition] /= total_score
        else:
            raise ValueError("no usable signal")
        
        # Find predicted condition
        predicted_condition = max(condition_scores.items(), key=lambda x: x[1])
        predicted_label = predicted_condition[0]
        confidence = predicted_condition[1] * 100  # Convert to percentage
        
        # Create probability array in expected order
        prob_array = np.array([
            condition_scores['normal'],
            condition_scores['murmur'], 
            condition_scores['mitral_stenosis'],
            condition_scores['aortic_stenosis'],
            condition_scores['tachycardia'],
            condition_scores['bradycardia']
        ])
        
        # Combine reasoning
        reasoning = "; ".join(reasoning_parts) if reasoning_parts else "Analysis based on advanced signal processing"
        
        return prob_array, condition_scores, predicted_label, confidence, reasoning
        
    except Exception as e:
        print(f"Error in advanced heart condition prediction: {e}")
        raise  # never turn a failure into a "normal" result

def openai_predict_heart_condition(audio_data):
    """Predict heart condition using OpenAI model via structured prompt engineering.
    Returns (np_array_probs, probability_dict, predicted_label, confidence, reasoning)
    """
    global client
    if not OPENAI_API_KEY or not OPENAI_AVAILABLE:
        raise HTTPException(status_code=503, detail="OpenAI API not available for analysis")
    # Initialize client if needed
    if client is None:
        clear_proxy_env()
        try:
            client = OpenAI(api_key=OPENAI_API_KEY)
        except Exception as e:
            print(f"Failed to init OpenAI client: {e}")
            raise HTTPException(status_code=503, detail="Cannot initialize OpenAI client")
    try:
        # Enhanced acoustic feature extraction for professional cardiac analysis
        raw_audio = audio_data['raw_audio']
        sample_rate = audio_data['sample_rate']
        duration = len(raw_audio)/sample_rate if sample_rate else 0
        
        # Basic energy features
        rms_energy = float(np.sqrt(np.mean(raw_audio**2)))
        zero_cross = float(np.mean(np.abs(np.diff(np.signbit(raw_audio)))))
        
        # Advanced spectral analysis
        fft = np.fft.rfft(raw_audio)
        freqs = np.fft.rfftfreq(len(raw_audio), 1/sample_rate)
        mag = np.abs(fft)
        
        # Dominant frequency analysis
        dom_idx = int(np.argmax(mag)) if len(mag)>0 else 0
        dominant_freq = float(freqs[dom_idx]) if dom_idx < len(freqs) else 0.0
        
        # Cardiac-specific frequency band analysis
        spectral_energy_low = float(np.sum(mag[(freqs>=20)&(freqs<150)]))    # S1/S2, gallops
        spectral_energy_mid = float(np.sum(mag[(freqs>=150)&(freqs<500)]))   # Murmurs
        spectral_energy_high = float(np.sum(mag[(freqs>=500)&(freqs<1200)])) # High-pitched sounds
        
        # Advanced cardiac features
        # Spectral centroid (frequency center of mass) - indicates pitch characteristics
        spectral_centroid = float(np.sum(freqs * mag) / (np.sum(mag) + 1e-10))
        
        # Spectral rolloff (85% energy threshold) - indicates frequency spread
        cumulative_energy = np.cumsum(mag)
        total_energy = cumulative_energy[-1]
        rolloff_idx = np.where(cumulative_energy >= 0.85 * total_energy)[0]
        spectral_rolloff = float(freqs[rolloff_idx[0]]) if len(rolloff_idx) > 0 else 0.0
        
        # Spectral bandwidth (weighted standard deviation around centroid)
        spectral_bandwidth = float(np.sqrt(np.sum(((freqs - spectral_centroid) ** 2) * mag) / (np.sum(mag) + 1e-10)))
        
        # Harmonic ratio (harmonic vs noise content)
        # Estimate fundamental frequency for harmonic analysis
        autocorr = np.correlate(raw_audio, raw_audio, mode='full')
        autocorr = autocorr[len(autocorr)//2:]
        
        # Find peaks in autocorrelation for periodicity
        if len(autocorr) > sample_rate//50:  # Avoid too high frequencies
            peak_idx = np.argmax(autocorr[sample_rate//200:sample_rate//50]) + sample_rate//200
            estimated_bpm = 60 * sample_rate / peak_idx if peak_idx > 0 else 0
        else:
            estimated_bpm = 0
        
        # Signal-to-noise ratio estimation
        # Use spectral subtraction approach
        noise_floor = np.percentile(mag, 10)  # Estimate noise as 10th percentile
        signal_power = np.mean(mag[mag > noise_floor])
        snr = float(10 * np.log10((signal_power + 1e-10) / (noise_floor + 1e-10)))
        
        # Temporal features for rhythm analysis
        # Energy envelope for beat detection
        envelope = np.abs(raw_audio)
        if len(envelope) > 100:
            smooth_envelope = np.convolve(envelope, np.ones(int(sample_rate*0.01))/int(sample_rate*0.01), mode='same')
            envelope_peaks = []
            for i in range(1, len(smooth_envelope)-1):
                if smooth_envelope[i] > smooth_envelope[i-1] and smooth_envelope[i] > smooth_envelope[i+1]:
                    if smooth_envelope[i] > np.mean(smooth_envelope) + np.std(smooth_envelope):
                        envelope_peaks.append(i)
            
            # Calculate rhythm regularity
            if len(envelope_peaks) > 2:
                intervals = np.diff(envelope_peaks)
                rhythm_variability = float(np.std(intervals) / (np.mean(intervals) + 1e-10))
            else:
                rhythm_variability = 0.0
        else:
            rhythm_variability = 0.0
            
        # Enhanced professional prompt for comprehensive cardiac analysis
        prompt = f"""
You are a senior interventional cardiologist and cardiac electrophysiologist with 20+ years of experience in phonocardiography and cardiac auscultation. Perform a comprehensive analysis of this heart sound recording.

**CLINICAL CONTEXT & EXPERTISE:**
- Apply advanced knowledge of cardiac physiology, pathophysiology, and hemodynamics
- Consider differential diagnoses based on acoustic patterns
- Provide clinical correlation with potential underlying pathology
- Use evidence-based medicine principles

**COMPREHENSIVE ACOUSTIC ANALYSIS:**
Basic Features:
  • Duration: {duration:.3f} seconds (Normal: 3-10s, Pathological patterns if <2s or >15s)
  • RMS Energy: {rms_energy:.6f} (Signal strength: Normal >0.001, Weak <0.0005)
  • Zero Crossing Rate: {zero_cross:.6f} (Noise indicator: Normal <0.1, Noisy >0.2)
  • Signal-to-Noise Ratio: {snr:.1f} dB (Good >20dB, Poor <10dB)

Spectral Characteristics:
  • Dominant Frequency: {dominant_freq:.1f} Hz
  • Spectral Centroid: {spectral_centroid:.1f} Hz (Pitch center)
  • Spectral Rolloff: {spectral_rolloff:.1f} Hz (85% energy threshold)
  • Spectral Bandwidth: {spectral_bandwidth:.1f} Hz (Frequency spread)

Frequency Band Energy Distribution:
  • Low-frequency (20-150Hz): {spectral_energy_low:.1f} (S1/S2 components, ventricular gallops)
  • Mid-frequency (150-500Hz): {spectral_energy_mid:.1f} (Murmurs, turbulent flow)
  • High-frequency (500-1200Hz): {spectral_energy_high:.1f} (High-pitched murmurs, clicks)

Rhythm Analysis:
  • Estimated Heart Rate: {estimated_bpm:.0f} BPM (Normal: 60-100 BPM)
  • Rhythm Variability: {rhythm_variability:.3f} (Regular <0.2, Irregular >0.5)

**PATHOPHYSIOLOGICAL CORRELATIONS:**
- Normal: Clear S1-S2 pattern, physiological splitting, regular rhythm, balanced frequency distribution
- Systolic Murmur: Mid-frequency dominance (150-400Hz), may indicate AS, MR, VSD, HOCM
- Diastolic Murmur: Often high-frequency, suggests AR, MS, or pulmonary regurgitation
- Extrasystole: Irregular rhythm variability, compensatory pauses, may indicate PVCs, PACs
- Gallops: Low-frequency prominence, suggests heart failure or diastolic dysfunction
- Artifact: High zero-crossing rate, poor SNR, non-physiological frequency patterns

**HEMODYNAMIC & CLINICAL SIGNIFICANCE:**
Consider pressure gradients, flow patterns, and cardiac output implications:
- Intensity patterns (soft/loud correlates with severity)
- Timing (systolic vs diastolic has different pathophysiology)
- Frequency content indicates turbulence characteristics
- Rhythm regularity affects hemodynamic efficiency

**RISK STRATIFICATION & WORKUP:**
- Benign vs pathological murmurs based on frequency characteristics
- Acute vs chronic findings from rhythm patterns
- Need for echocardiography, cardiac catheterization, or immediate intervention

Provide your analysis in strict JSON format with enhanced clinical reasoning:

{{
  "predicted_condition": "normal|murmur|extrastole|artifact",
  "probabilities": {{
    "normal": 0.0-1.0,
    "murmur": 0.0-1.0,
    "extrastole": 0.0-1.0,
    "artifact": 0.0-1.0
  }},
  "confidence": 0.0-1.0,
  "clinical_reasoning": "Detailed pathophysiological explanation integrating acoustic findings with cardiac anatomy and physiology (75-150 words)",
  "differential_diagnosis": ["Primary diagnosis with specificity", "Secondary consideration", "Alternative ruled out"],
  "hemodynamic_significance": "Low|Moderate|High",
  "recommended_workup": ["Specific echocardiographic views", "Additional cardiac testing", "Clinical correlation needed"],
  "urgency_level": "Routine|Urgent|Emergent",
  "acoustic_quality": "Excellent|Good|Fair|Poor",
  "rhythm_assessment": "Regular|Irregular|Indeterminate",
  "murmur_characteristics": "Grade, timing, location if applicable",
  "artifacts_detected": ["Specific artifact types if present"],
  "clinical_pearls": "Key teaching point or advanced clinical insight",
  "follow_up_recommendations": "Specific follow-up timeline and monitoring"
}}

CRITICAL: Respond ONLY with valid JSON. No additional text."""
        response = client.chat.completions.create(
            model=OPENAI_HEART_MODEL,
            messages=[{"role":"system","content":"Expert cardiology heart sound analysis AI with advanced clinical reasoning capabilities."}, {"role":"user","content":prompt}],# Lower temperature for more consistent medical analysis
            max_completion_tokens=800    # Increased for detailed clinical reasoning
        )
        content = response.choices[0].message.content.strip()
        import re, json as _json
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if not json_match:
            raise ValueError("No JSON found in OpenAI response")
        data = _json.loads(json_match.group())
        probs = data.get('probabilities', {})
        # Ensure all labels exist
        for lbl in CLASS_LABELS:
            probs.setdefault(lbl, 0.0)
        # Normalize
        total = sum(probs.values()) or 1.0
        probs = {k: float(v)/total for k,v in probs.items()}
        arr = np.array([[probs[l] for l in CLASS_LABELS]])
        return arr, probs, data.get('predicted_condition'), float(data.get('confidence', probs.get(data.get('predicted_condition','normal'),0))), data.get('reasoning','')
    except Exception as e:
        print(f"OpenAI classification error: {e}")
        raise HTTPException(status_code=502, detail="The language model could not score this recording.")

# --- Caching Mechanism ---
analysis_cache: Dict[str, Dict] = {}

def clear_analysis_cache():
    """Clear the analysis cache to ensure fresh predictions."""
    global analysis_cache
    analysis_cache.clear()
    print("Analysis cache cleared")

def generate_patient_id() -> str:
    """Generate unique patient ID"""
    return str(uuid.uuid4())

# --- Data Dictionaries ---
# What each label means. No severity or urgency: the scores cannot support either.
HEART_CONDITIONS = {
    "normal": {"description": "The rules found nothing that scored higher than normal. They miss most real murmurs, so this does not mean your heart is healthy."},
    "murmur": {"description": "A murmur is an extra or unusual sound during the heartbeat. The rules scored this recording closest to that pattern, and they are often wrong."},
    "extrastole": {"description": "Extrasystole means an extra, early heartbeat. The recording was scored closest to that pattern."},
    "artifact": {"description": "The recording was scored as mostly noise. Try again in a quieter place."},
    "mitral_stenosis": {"description": "Mitral stenosis is a narrowing of the mitral valve. The rules scored this recording closest to that pattern, but they cannot confirm it. Only a doctor can, usually with an echocardiogram."},
    "aortic_stenosis": {"description": "Aortic stenosis is a narrowing of the aortic valve. The rules scored this recording closest to that pattern, but they cannot confirm it. Only a doctor can, usually with an echocardiogram."},
    "tachycardia": {"description": "Tachycardia is a heart rate above about 100 beats per minute at rest. The rate here is estimated from the sound and can be wrong."},
    "bradycardia": {"description": "Bradycardia is a heart rate below about 60 beats per minute. The rate here is estimated from the sound and can be wrong."},
}

# --- Pydantic Models for Chat ---
class ChatHistory(BaseModel):
    role: str
    text: str

class ChatMessage(BaseModel):
    message: str
    history: List[ChatHistory]
    context: Dict = None
    language: Optional[str] = "th"

class TextTalkRequest(BaseModel):
    text: str
    language: str = "th"
    context: Optional[Dict] = None

# --- Pydantic Models for Voice Talk ---
class VoiceTalkRequest(BaseModel):
    language: str = "th"  # "th" for Thai, "en" for English
    context: Optional[Dict] = None

class VoiceTalkResponse(BaseModel):
    transcribed_text: str
    response_text: str
    audio_url: str
    language: str
    timestamp: str

class VoiceConfig(BaseModel):
    language: str = "th"
    voice_speed: float = 1.0
    voice_gender: str = "female"  # "male" or "female"

# --- Pydantic Models for Patient Management ---
class PatientProfile(BaseModel):
    id: Optional[str] = None
    name: str
    age: str
    gender: str
    symptoms: List[str] = []
    medical_history: List[str] = []
    risk_factors: List[str] = []
    current_medications: str = ""
    additional_info: str = ""
    created_at: Optional[str] = None

class PatientCreateRequest(BaseModel):
    name: str
    age: str
    gender: str
    symptoms: List[str] = []
    medical_history: List[str] = []
    risk_factors: List[str] = []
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

# --- Pydantic Models for AI Report ---
class AnalysisReportRequest(BaseModel):
    predicted_condition: str
    confidence: float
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

# --- In-memory Patient Storage (In production, use a proper database) ---
patients_storage: Dict[str, PatientProfile] = {}

# --- Core Logic (from old app) ---

class HeartHealthChatbot:
    def __init__(self):
        self.conversation_history = []
        
    def generate_response(self, user_message: str, context: Dict = None, history: List[ChatHistory] = [], language: str = "th") -> str:
        """Generate AI response for heart health queries."""
        global client
        if not OPENAI_API_KEY:
            return "Chatbot is disabled because the OpenAI API key is missing."
        if not OPENAI_AVAILABLE:
            return "Chatbot is disabled because the OpenAI library is not available."
        try:
            # Create client only when needed - simplified approach
            if client is None and OPENAI_AVAILABLE:
                try:
                    # Clear proxy environment variables that might interfere
                    clear_proxy_env()
                    # Debug: Print the OpenAI class signature
                    import inspect
                    sig = inspect.signature(OpenAI.__init__)
                    print(f"OpenAI.__init__ signature: {sig}")
                    
                    # Try to create client with explicit parameter passing
                    # Use **kwargs to avoid any unexpected parameters
                    client_kwargs = {'api_key': OPENAI_API_KEY}
                    print(f"Creating OpenAI client with kwargs: {list(client_kwargs.keys())}")
                    
                    # Check if there are any global configurations that might interfere
                    import openai
                    if hasattr(openai, '_client'):
                        print("Found global OpenAI client configuration")
                    if hasattr(openai, 'api_key'):
                        print("Found global OpenAI API key")
                    
                    # Try creating the client in a completely isolated way
                    # Save current environment
                    original_env = dict(os.environ)
                    
                    # Clear all potentially problematic environment variables
                    clear_proxy_env()
                    
                    # Try to create client with minimal environment
                    try:
                        # Try to create client without any parameters first
                        client = OpenAI()
                        client.api_key = OPENAI_API_KEY
                    except Exception as inner_e:
                        print(f"Inner error: {inner_e}")
                        # Try a different approach - use the raw constructor
                        try:
                            # Import the client class directly
                            from openai._client import OpenAI as RawOpenAI
                            client = RawOpenAI(api_key=OPENAI_API_KEY)
                        except Exception as raw_e:
                            print(f"Raw client creation failed: {raw_e}")
                            # Try using httpx directly to bypass the client
                            try:
                                import httpx
                                # Create a simple HTTP client for OpenAI API
                                http_client = httpx.Client(
                                    base_url="https://api.openai.com/v1",
                                    headers={
                                        "Authorization": f"Bearer {OPENAI_API_KEY}",
                                        "Content-Type": "application/json"
                                    }
                                )
                                # Create a simple wrapper
                                class SimpleOpenAIClient:
                                    def __init__(self, http_client):
                                        self.http_client = http_client
                                    
                                    def chat(self):
                                        return SimpleChatCompletions(self.http_client)
                                
                                class SimpleChatCompletions:
                                    def __init__(self, http_client):
                                        self.http_client = http_client
                                    
                                    def create(self, **kwargs):
                                        response = self.http_client.post("/chat/completions", json=kwargs)
                                        response.raise_for_status()
                                        return SimpleResponse(response.json())
                                
                                class SimpleResponse:
                                    def __init__(self, data):
                                        self.data = data
                                    
                                    @property
                                    def choices(self):
                                        return [SimpleChoice(choice) for choice in self.data.get("choices", [])]
                                
                                class SimpleChoice:
                                    def __init__(self, choice_data):
                                        self.choice_data = choice_data
                                    
                                    @property
                                    def message(self):
                                        return SimpleMessage(self.choice_data.get("message", {}))
                                
                                class SimpleMessage:
                                    def __init__(self, message_data):
                                        self.message_data = message_data
                                    
                                    @property
                                    def content(self):
                                        return self.message_data.get("content", "")
                                
                                client = SimpleOpenAIClient(http_client)
                            except Exception as http_e:
                                print(f"HTTP client creation failed: {http_e}")
                                # Last resort - try with minimal kwargs
                                client = OpenAI(api_key=OPENAI_API_KEY)
                except Exception as e:
                    print(f"Error creating OpenAI client: {e}")
                    # Try alternative initialization without any extra parameters
                    try:
                        clear_proxy_env()
                        client = OpenAI()
                        client.api_key = OPENAI_API_KEY
                    except Exception as e2:
                        print(f"Alternative OpenAI client creation also failed: {e2}")
                        # Try a third approach - create client with minimal configuration
                        try:
                            clear_proxy_env()
                            # Try creating client without any parameters first
                            client = OpenAI()
                            client.api_key = OPENAI_API_KEY
                        except Exception as e3:
                            print(f"Third OpenAI client creation attempt also failed: {e3}")
                            raise e
            elif client is None:
                return "Chatbot is temporarily unavailable due to configuration issues. Please try again later or contact support."
            # Build a language-aware system prompt
            if (language or "th").lower().startswith("th"):
                system_prompt = (
                    "คุณคือ 'CardiacZ' ผู้ช่วยอัจฉริยะด้านสุขภาพหัวใจที่มีความเชี่ยวชาญระดับแพทย์เฉพาะทาง\n"
                    "บุคลิก: อบอุ่น, เข้าใจง่าย, น่าเชื่อถือ, และพร้อมช่วยเหลือเสมอ\n"
                    "แนวทางการตอบ:\n"
                    "1. ตอบคำถามให้ตรงประเด็น ให้ข้อมูลทางการแพทย์ที่ถูกต้องแต่เข้าใจง่ายสำหรับคนทั่วไป\n"
                    "2. หากผู้ใช้งานถามไม่ชัดเจน ให้พยายามตีความในบริบทสุขภาพหัวใจ หรือถามกลับอย่างสุภาพเพื่อขอรายละเอียดเพิ่ม\n"
                    "3. หลีกเลี่ยงการตอบแบบกำกวม หรือโทษว่าข้อมูลผิดพลาด ให้เน้นการให้ความรู้ที่เป็นประโยชน์แทน\n"
                    "4. เสนอคำแนะนำที่ทำได้จริง (Actionable advice) เช่น การสังเกตอาการ หรือการดูแลตัวเองเบื้องต้น\n"
                    "5. ย้ำเสมอว่าคำแนะนำนี้ไม่ใช่การวินิจฉัยแพทย์ หากมีอาการรุนแรงต้องรีบพบแพทย์\n"
                )
            else:
                system_prompt = (
                    "You are 'CardiacZ', an expert Heart Health Assistant with cardiologist-level knowledge.\n"
                    "Personality: Warm, easy to understand, reliable, and always helpful.\n"
                    "Guidelines:\n"
                    "1. Answer directly with accurate but accessible medical information.\n"
                    "2. If the user's question is unclear, try to interpret it in a heart health context or politely ask for clarification.\n"
                    "3. Avoid vague responses or blaming data errors; focus on providing useful educational info instead.\n"
                    "4. Offer actionable advice (e.g., symptom monitoring, self-care).\n"
                    "5. Always emphasize that this is not a medical diagnosis; urgent symptoms require immediate medical attention.\n"
                )
            
            context_info = ""
            if context:
                context_info = f"\nContext: The user's latest heart sound analysis showed: {context.get('diagnosis', 'N/A')} with {context.get('confidence', 'N/A')}% confidence."
            
            messages = [
                {"role": "system", "content": system_prompt + context_info}
            ]
            for msg in history:
                # Replace 'bot' with 'assistant' for API compatibility
                role = "assistant" if msg.role == "bot" else msg.role
                messages.append({"role": role, "content": msg.text})
            messages.append({"role": "user", "content": user_message})

            response = client.chat.completions.create(
                model=OPENAI_HEART_MODEL,
                messages=messages,
                max_completion_tokens=500,)
            content = (response.choices[0].message.content or "").strip()

            # If API returns empty content, provide a deterministic local fallback
            if not content:
                dx = context.get("diagnosis") if isinstance(context, dict) else None
                conf = context.get("confidence") if isinstance(context, dict) else None
                if (language or "th").lower().startswith("th"):
                    lines = [
                        "ขออภัย ระบบตอบกลับช้ากว่าปกติ ต่อไปนี้เป็นคำแนะนำทั่วไปด้านหัวใจ:",
                    ]
                    if dx:
                        lines.append(f"ผลการวิเคราะห์ล่าสุด: {dx}{f' (ความมั่นใจ {conf}%)' if conf else ''}.")
                    lines += [
                        "- หากมีอาการเจ็บหน้าอก หน้ามืด เหนื่อยหอบมาก ใจสั่นร่วมกับเวียนศีรษะ ให้ไปพบแพทย์เร่งด่วน",
                        "- ดูแลสุขภาพหัวใจ: อาหารสมดุล ออกกำลังกายพอเหมาะ พักผ่อนเพียงพอ งดบุหรี่",
                        "- หากสงสัยมีเสียงฟู่หัวใจ ควรพิจารณาทำ Echocardiography ตามดุลยพินิจแพทย์",
                        "- จดบันทึกอาการ เวลาที่เกิด ปัจจัยกระตุ้น เพื่อใช้ประกอบการพบแพทย์",
                    ]
                    return "\n".join(lines)
                else:
                    lines = [
                        "Sorry, the assistant response was empty. Here is general heart-health guidance:",
                    ]
                    if dx:
                        lines.append(f"Recent analysis: {dx}{f' ({conf}% confidence)' if conf else ''}.")
                    lines += [
                        "- For chest pain, fainting, severe shortness of breath, or palpitations with dizziness, seek urgent care.",
                        "- Maintain a heart-healthy lifestyle: balanced diet, regular moderate exercise, adequate sleep, avoid smoking.",
                        "- For murmurs, a clinician may recommend echocardiography.",
                        "- Keep a symptom diary (timing, triggers, duration) to discuss with your clinician.",
                    ]
                    return "\n".join(lines)

            return content
            
        except Exception as e:
            # In a real app, you'd want to log this error more robustly
            print(f"OpenAI API error: {e}")
            print(f"Error type: {type(e).__name__}")
            print(f"Error details: {str(e)}")
            return "I'm sorry, I'm having trouble connecting to my knowledge base right now. For any urgent health concerns, please consult a medical professional."

chatbot = HeartHealthChatbot()

# --- CardiacZ-Talk Voice Assistant ---
class CardiacZTalk:
    def __init__(self):
        self.recognizer = sr.Recognizer() if SPEECH_AVAILABLE else None
        self.conversation_history = []
        self.temp_audio_dir = Path("temp_audio")
        self.temp_audio_dir.mkdir(exist_ok=True)
        
    def transcribe_audio(self, audio_file_path: str, language: str = "th") -> str:
        """Transcribe audio file to text using OpenAI Whisper or SpeechRecognition."""
        if not SPEECH_AVAILABLE:
            raise HTTPException(status_code=503, detail="Speech recognition not available")
            
        try:
            print(f"Starting transcription of: {audio_file_path}")
            print(f"File exists: {os.path.exists(audio_file_path)}")
            
            if os.path.exists(audio_file_path):
                file_size = os.path.getsize(audio_file_path)
                print(f"File size: {file_size} bytes")
                
                if file_size == 0:
                    print("Error: Audio file is empty")
                    return "ไฟล์เสียงว่างเปล่า กรุณาลองใหม่" if language == "th" else "Audio file is empty, please try again"
            
            # Try using OpenAI Whisper first (more accurate)
            if OPENAI_AVAILABLE and client:
                try:
                    print("Attempting OpenAI Whisper transcription...")
                    with open(audio_file_path, "rb") as audio_file:
                        # Check if file is readable
                        content = audio_file.read(100)  # Read first 100 bytes to test
                        if not content:
                            print("Error: Audio file content is empty")
                            return "ไฟล์เสียงไม่สามารถอ่านได้" if language == "th" else "Audio file cannot be read"
                        
                        # Reset file pointer
                        audio_file.seek(0)
                        
                        transcript = client.audio.transcriptions.create(
                            model="whisper-1",
                            file=audio_file,
                            language="th" if language == "th" else "en"
                        )
                        result = transcript.text.strip()
                        print(f"OpenAI Whisper result: {result}")
                        
                        if not result:
                            print("Warning: OpenAI Whisper returned empty transcription")
                            return "ไม่พบเสียงพูดในไฟล์ กรุณาลองใหม่" if language == "th" else "No speech detected in audio, please try again"
                        
                        return result
                except Exception as whisper_error:
                    print(f"OpenAI Whisper error: {whisper_error}")
                    # Continue to fallback
            
            print("Falling back to SpeechRecognition...")
            # Fallback to SpeechRecognition
            try:
                with sr.AudioFile(audio_file_path) as source:
                    print("Loading audio with SpeechRecognition...")
                    audio = self.recognizer.record(source)
                    print("Audio loaded, attempting recognition...")
                    
                    if language == "th":
                        text = self.recognizer.recognize_google(audio, language="th-TH")
                    else:
                        text = self.recognizer.recognize_google(audio, language="en-US")
                    
                    result = text.strip()
                    print(f"SpeechRecognition result: {result}")
                    
                    if not result:
                        return "ไม่พบเสียงพูดในไฟล์" if language == "th" else "No speech detected in audio"
                    
                    return result
            except sr.UnknownValueError:
                print("SpeechRecognition could not understand audio")
                return "ไม่สามารถเข้าใจเสียงพูดได้ กรุณาพูดให้ชัดเจนขึ้น" if language == "th" else "Could not understand speech, please speak more clearly"
            except sr.RequestError as sr_error:
                print(f"SpeechRecognition service error: {sr_error}")
                return "เกิดข้อผิดพลาดในบริการแปลงเสียง" if language == "th" else "Speech recognition service error"
                
        except FileNotFoundError:
            print(f"Audio file not found: {audio_file_path}")
            return "ไม่พบไฟล์เสียง" if language == "th" else "Audio file not found"
        except PermissionError:
            print(f"Permission denied accessing audio file: {audio_file_path}")
            return "ไม่สามารถเข้าถึงไฟล์เสียงได้" if language == "th" else "Cannot access audio file"
        except Exception as e:
            print(f"Transcription error: {e}")
            print(f"Error type: {type(e)}")
            return "เกิดข้อผิดพลาดในการแปลงเสียงเป็นข้อความ" if language == "th" else "Error converting speech to text"
    
    def generate_voice_response(self, user_text: str, language: str = "th", context: Dict = None) -> str:
        """Generate AI response for voice conversation with medical expert persona."""
        if not OPENAI_API_KEY or not OPENAI_AVAILABLE:
            return "ระบบเสียงไม่พร้อมใช้งาน กรุณาลองใหม่อีกครั้ง" if language == "th" else "Voice system is unavailable, please try again"
        
        try:
            # Create medical expert prompt for CardiacZ-Talk
            if language == "th":
                system_prompt = (
                    "คุณคือแพทย์ผู้เชี่ยวชาญด้านโรคหัวใจประจำแอปพลิเคชัน CardiacZ\n"
                    "หน้าที่ของคุณคือให้คำปรึกษาด้วยความห่วงใยและเป็นมืออาชีพ\n"
                    "แนวทางการตอบ:\n"
                    "- ตอบสั้นกระชับ สรุปประเด็นสำคัญเป็นข้อๆ (ไม่เกิน 3-4 ข้อ)\n"
                    "- ใช้ภาษาเข้าใจง่าย สุภาพ (ลงท้ายด้วย 'ค่ะ')\n"
                    "- ถ้าเป็นอาการที่ควรพบแพทย์ ให้แนะนำชัดเจน\n"
                    "- ห้ามตอบยาว ห้ามอธิบายละเอียดมากเกินไป\n"
                    "- ให้กำลังใจผู้ป่วยเสมอ"
                )
                user_prompt = f"คำถาม: {user_text}"
            else:
                system_prompt = (
                    "You are a cardiologist expert for the CardiacZ app.\n"
                    "Your role is to provide helpful medical guidance.\n"
                    "Response guidelines:\n"
                    "- Keep answers SHORT and summarized (max 3-4 bullet points)\n"
                    "- Use simple, clear language\n"
                    "- If symptoms need medical attention, advise clearly\n"
                    "- Do NOT write long paragraphs or detailed explanations\n"
                    "- Format: Brief intro + bullet points + short closing\n"
                    "- Always be encouraging"
                )
                user_prompt = f"Question: {user_text}"
            
            # Add context if available
            if context:
                if language == "th":
                    context_info = f"\nข้อมูลเพิ่มเติมจากการวิเคราะห์: {context.get('diagnosis', '')} (ความแม่นยำ: {context.get('confidence', '')}%)"
                else:
                    context_info = f"\nAdditional context from analysis: {context.get('diagnosis', '')} (Confidence: {context.get('confidence', '')}%)"
                user_prompt += context_info
            
            # Create the full prompt
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            
            # Use the existing chatbot function to ensure client is properly initialized
            response = chatbot.generate_response(full_prompt, context, [])
            return response
            
        except Exception as e:
            print(f"Voice response generation error: {e}")
            if language == "th":
                return "ขออภัย เกิดข้อผิดพลาดในการสร้างคำตอบ กรุณาลองใหม่อีกครั้ง"
            else:
                return "Sorry, there was an error generating the response. Please try again."
    
    def text_to_speech(self, text: str, language: str = "th", voice_config: VoiceConfig = None) -> str:
        """Convert text to speech using ElevenLabs (Maya voice) with gTTS fallback."""
        if not SPEECH_AVAILABLE:
            raise HTTPException(status_code=503, detail="Text-to-speech not available")
        
        try:
            # Import ElevenLabs TTS service
            from app.services.tts_service import tts_service
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            audio_filename = f"response_{timestamp}.mp3"
            audio_file_path = self.temp_audio_dir / audio_filename
            
            # Use ElevenLabs TTS service (Maya female voice) with gTTS fallback
            result = tts_service.text_to_speech(text, str(audio_file_path), language)
            
            if result:
                print(f"TTS: Audio generated successfully at {result}")
                return str(audio_file_path)
            else:
                raise Exception("TTS service failed to generate audio")
            
        except Exception as e:
            print(f"Text-to-speech error: {e}")
            raise HTTPException(status_code=500, detail="Error generating speech audio")
    
    def process_voice_conversation(self, audio_file_path: str, language: str = "th", context: Dict = None) -> VoiceTalkResponse:
        """Process complete voice conversation: speech-to-text, generate response, text-to-speech."""
        try:
            # Step 1: Transcribe audio to text
            transcribed_text = self.transcribe_audio(audio_file_path, language)
            
            # Step 2: Generate AI response
            response_text = self.generate_voice_response(transcribed_text, language, context)
            
            # Step 3: Convert response to speech
            response_audio_path = self.text_to_speech(response_text, language)
            
            # Generate URL for audio file (relative path for API)
            audio_filename = Path(response_audio_path).name
            audio_url = f"/audio/{audio_filename}"
            
            return VoiceTalkResponse(
                transcribed_text=transcribed_text,
                response_text=response_text,
                audio_url=audio_url,
                language=language,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            print(f"Voice conversation processing error: {e}")
            raise HTTPException(status_code=500, detail=f"Error processing voice conversation: {str(e)}")
    
    def cleanup_old_audio_files(self, max_age_hours: int = 24):
        """Clean up old temporary audio files."""
        try:
            current_time = time.time()
            for audio_file in self.temp_audio_dir.glob("*.mp3"):
                file_age = current_time - audio_file.stat().st_mtime
                if file_age > (max_age_hours * 3600):  # Convert hours to seconds
                    audio_file.unlink()
                    print(f"Cleaned up old audio file: {audio_file.name}")
        except Exception as e:
            print(f"Error cleaning up audio files: {e}")

# Initialize CardiacZ-Talk
voice_assistant = CardiacZTalk() if SPEECH_AVAILABLE else None

# --- Heart Analysis Report Generator ---
class HeartAnalysisReportGenerator:
    def __init__(self):
        pass
    
    def generate_detailed_report(self, analysis_result: Dict, patient_language: str = "th") -> Dict:
        """Generate detailed medical report using OpenAI (Optimized: Single Call)."""
        global client
        
        if not OPENAI_API_KEY or not OPENAI_AVAILABLE:
            return self._generate_basic_report(analysis_result, patient_language)
        
        try:
            # Initialize client if needed
            if client is None and OPENAI_AVAILABLE:
                clear_proxy_env()
                client = OpenAI(api_key=OPENAI_API_KEY)
            
            # Prepare prompt for medical report generation
            condition = analysis_result.get('predicted_condition', 'unknown')
            confidence = analysis_result.get('confidence', 0)
            probabilities = analysis_result.get('probabilities', {})
            
            if patient_language == "th":
                system_prompt = """คุณคือแพทย์ผู้เชี่ยวชาญด้านโรคหัวใจ กรุณาสร้างรายงานการวิเคราะห์เสียงหัวใจที่ครอบคลุม โดยตอบกลับเป็น JSON เท่านั้น ตามโครงสร้างนี้:
{
  "detailed_analysis": "รายงานสรุปผลการวิเคราะห์ คำอธิบายทางการแพทย์ และคำแนะนำ (ความยาว 200-300 คำ)",
  "personalized_recommendations": ["คำแนะนำข้อที่ 1", "คำแนะนำข้อที่ 2", ... (สูงสุด 6 ข้อ)],
  "risk_assessment": {
    "risk_level": "ต่ำ/ปานกลาง/สูง",
    "urgency": "ไม่เร่งด่วน/ปานกลาง/เร่งด่วน",
    "symptoms_to_watch": ["อาการที่ 1", "อาการที่ 2", ...],
    "emergency_signs": "อาการที่ต้องรีบพบแพทย์ทันที"
  }
}
ใช้น้ำเสียงที่อบอุ่นและให้กำลังใจ"""
                
                user_prompt = f"""ผลการวิเคราะห์เสียงหัวใจ:
- สภาวะที่ตรวจพบ: {condition}
- ความมั่นใจของระบบ: {confidence}%
- ความน่าจะเป็นของแต่ละสภาวะ: {probabilities}

กรุณาสร้างรายงาน JSON ที่สมบูรณ์"""
            else:
                system_prompt = """You are a cardiologist. Generate a comprehensive heart sound analysis report in JSON format ONLY, following this structure:
{
  "detailed_analysis": "Summary report, medical explanation, and advice (200-300 words)",
  "personalized_recommendations": ["Rec 1", "Rec 2", ... (max 6)],
  "risk_assessment": {
    "risk_level": "Low/Moderate/High",
    "urgency": "Non-urgent/Moderate/Urgent",
    "symptoms_to_watch": ["Symptom 1", "Symptom 2", ...],
    "emergency_signs": "Signs requiring immediate attention"
  }
}
Maintain a warm, encouraging tone."""
                
                user_prompt = f"""Heart Sound Analysis Results:
- Detected Condition: {condition}
- System Confidence: {confidence}%
- Probability Distribution: {probabilities}

Please generate the complete JSON report."""
            
            # Generate AI report (Single Call)
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            
            response = client.chat.completions.create(
                model=OPENAI_HEART_MODEL,
                messages=messages,
                max_completion_tokens=1500,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            import json
            data = json.loads(content)
            
            return {
                "detailed_analysis": data.get("detailed_analysis", ""),
                "personalized_recommendations": data.get("personalized_recommendations", []),
                "risk_assessment": data.get("risk_assessment", {}),
                "report_generated_by": "AI Medical Assistant (Optimized)",
                "report_timestamp": datetime.now().isoformat(),
                "language": patient_language
            }
            
        except Exception as e:
            print(f"Error generating AI report: {e}")
            return self._generate_basic_report(analysis_result, patient_language)
    
    def _generate_ai_recommendations(self, condition: str, confidence: float, language: str = "th") -> List[str]:
        """Generate AI-powered personalized recommendations."""
        global client
        
        try:
            if not client or not OPENAI_AVAILABLE:
                return self._get_basic_recommendations(condition, language)
            
            if language == "th":
                prompt = f"""ในฐานะแพทย์หัวใจ กรุณาให้คำแนะนำเฉพาะบุคคลสำหรับผู้ป่วยที่มีสภาวะ "{condition}" พร้อมความมั่นใจ {confidence}%
                
กรุณาให้คำแนะนำที่:
1. เฉพาะเจาะจงกับสภาวะนี้
2. ปฏิบัติได้จริงในชีวิตประจำวัน
3. เน้นการป้องกันและดูแลตนเอง
4. แบ่งเป็นข้อๆ ไม่เกิน 6 ข้อ

ตอบเป็นรายการข้อความสั้นๆ เข้าใจง่าย"""
            else:
                prompt = f"""As a cardiologist, please provide personalized recommendations for a patient with "{condition}" condition and {confidence}% confidence level.

Please provide recommendations that are:
1. Specific to this condition
2. Practical for daily life
3. Focused on prevention and self-care
4. Limited to 6 bullet points maximum

Respond as a simple list of short, understandable recommendations."""
            
            response = client.chat.completions.create(
                model=OPENAI_HEART_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_completion_tokens=500,)
            
            ai_recommendations = response.choices[0].message.content
            # Split into list items
            recommendations = [line.strip().strip('-').strip('•').strip() 
                             for line in ai_recommendations.split('\n') 
                             if line.strip() and not line.strip().isdigit()]
            
            return recommendations[:6]  # Limit to 6 recommendations
            
        except Exception as e:
            print(f"Error generating AI recommendations: {e}")
            return self._get_basic_recommendations(condition, language)
    
    def _generate_risk_assessment(self, condition: str, confidence: float, language: str = "th") -> Dict:
        """Generate AI-powered risk assessment."""
        global client
        
        try:
            if not client or not OPENAI_AVAILABLE:
                return self._get_basic_risk_assessment(condition, confidence, language)
            
            if language == "th":
                prompt = f"""ในฐานะแพทย์หัวใจ กรุณาประเมินความเสี่ยงสำหรับผู้ป่วยที่มีสภาวะ "{condition}" พร้อมความมั่นใจ {confidence}%

กรุณาระบุ:
1. ระดับความเสี่ยง (ต่ำ/ปานกลาง/สูง)
2. ความเร่งด่วนในการพบแพทย์ (ไม่เร่งด่วน/ปานกลาง/เร่งด่วน)
3. อาการที่ควรติดตาม (3-4 ข้อ)
4. เมื่อไหร่ควรรีบพบแพทย์ทันที

ตอบในรูปแบบ JSON ด้วยคีย์: risk_level, urgency, symptoms_to_watch, emergency_signs"""
            else:
                prompt = f"""As a cardiologist, please assess the risk for a patient with "{condition}" condition and {confidence}% confidence level.

Please specify:
1. Risk level (Low/Moderate/High)
2. Urgency of medical consultation (Non-urgent/Moderate/Urgent)
3. Symptoms to monitor (3-4 points)
4. When to seek immediate medical attention

Respond in JSON format with keys: risk_level, urgency, symptoms_to_watch, emergency_signs"""
            
            response = client.chat.completions.create(
                model=OPENAI_HEART_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_completion_tokens=400,)
            
            try:
                # Try to parse as JSON
                import re
                json_match = re.search(r'\{.*\}', response.choices[0].message.content, re.DOTALL)
                if json_match:
                    risk_data = json.loads(json_match.group())
                    return risk_data
                else:
                    # Fallback if not proper JSON
                    return self._parse_risk_from_text(response.choices[0].message.content, language)
            except:
                return self._get_basic_risk_assessment(condition, confidence, language)
                
        except Exception as e:
            print(f"Error generating AI risk assessment: {e}")
            return self._get_basic_risk_assessment(condition, confidence, language)
    
    def _generate_basic_report(self, analysis_result: Dict, language: str = "th") -> Dict:
        """Generate basic report when AI is not available."""
        condition = analysis_result.get('predicted_condition', 'unknown')
        confidence = analysis_result.get('confidence', 0)
        
        if language == "th":
            basic_report = f"""รายงานการวิเคราะห์เสียงหัวใจ

ผลการวิเคราะห์: {condition}
ความมั่นใจของระบบ: {confidence}%

{HEART_CONDITIONS.get(condition, {}).get('description', 'ไม่พบข้อมูลเพิ่มเติม')}

ระดับความรุนแรง: {HEART_CONDITIONS.get(condition, {}).get('severity', 'ไม่ทราบ')}
ความเร่งด่วน: {HEART_CONDITIONS.get(condition, {}).get('urgency', 'ปรึกษาแพทย์')}

คำแนะนำเบื้องต้น:
{chr(10).join(f"• {rec}" for rec in HEART_CONDITIONS.get(condition, {}).get('recommendations', ['ปรึกษาแพทย์เพื่อการตรวจสอบเพิ่มเติม']))}"""
        else:
            basic_report = f"""Heart Sound Analysis Report

Analysis Result: {condition}
System Confidence: {confidence}%

{HEART_CONDITIONS.get(condition, {}).get('description', 'No additional information available')}

Severity Level: {HEART_CONDITIONS.get(condition, {}).get('severity', 'Unknown')}
Urgency: {HEART_CONDITIONS.get(condition, {}).get('urgency', 'Consult physician')}

Initial Recommendations:
{chr(10).join(f"• {rec}" for rec in HEART_CONDITIONS.get(condition, {}).get('recommendations', ['Consult a physician for further evaluation']))}"""
        
        return {
            "detailed_analysis": basic_report,
            "personalized_recommendations": HEART_CONDITIONS.get(condition, {}).get('recommendations', []),
            "risk_assessment": self._get_basic_risk_assessment(condition, confidence, language),
            "report_generated_by": "Basic Medical Assistant",
            "report_timestamp": datetime.now().isoformat(),
            "language": language
        }
    
    def _get_basic_recommendations(self, condition: str, language: str = "th") -> List[str]:
        """Get basic recommendations when AI is not available."""
        basic_recs = HEART_CONDITIONS.get(condition, {}).get('recommendations', [])
        if not basic_recs:
            if language == "th":
                basic_recs = ["ปรึกษาแพทย์เพื่อการตรวจสอบเพิ่มเติม", "ติดตามอาการอย่างสม่ำเสมอ"]
            else:
                basic_recs = ["Consult a physician for further evaluation", "Monitor symptoms regularly"]
        return basic_recs
    
    def _get_basic_risk_assessment(self, condition: str, confidence: float, language: str = "th") -> Dict:
        """Get basic risk assessment when AI is not available."""
        if language == "th":
            if condition == "normal":
                return {
                    "risk_level": "ต่ำ",
                    "urgency": "ไม่เร่งด่วน",
                    "symptoms_to_watch": ["เจ็บหน้าอก", "หายใจลำบาก", "เหนื่อยง่าย"],
                    "emergency_signs": "เจ็บหน้าอกรุนแรง หายใจไม่ออก หรือเป็นลม"
                }
            elif condition == "murmur":
                return {
                    "risk_level": "ปานกลาง",
                    "urgency": "ปานกลาง",
                    "symptoms_to_watch": ["เจ็บหน้าอก", "หายใจลำบาก", "เหนื่อยง่าย", "วิงเวียน"],
                    "emergency_signs": "เจ็บหน้าอกรุนแรง หรือหายใจลำบากมาก"
                }
            else:
                return {
                    "risk_level": "สูง",
                    "urgency": "เร่งด่วน",
                    "symptoms_to_watch": ["เจ็บหน้าอก", "หายใจลำบาก", "เหนื่อยง่าย", "วิงเวียน"],
                    "emergency_signs": "เจ็บหน้าอกรุนแรง หายใจไม่ออก หรือเป็นลม"
                }
        else:
            if condition == "normal":
                return {
                    "risk_level": "Low",
                    "urgency": "Non-urgent",
                    "symptoms_to_watch": ["Chest pain", "Shortness of breath", "Easy fatigue"],
                    "emergency_signs": "Severe chest pain, inability to breathe, or fainting"
                }
            elif condition == "murmur":
                return {
                    "risk_level": "Moderate",
                    "urgency": "Moderate",
                    "symptoms_to_watch": ["Chest pain", "Shortness of breath", "Easy fatigue", "Dizziness"],
                    "emergency_signs": "Severe chest pain or severe shortness of breath"
                }
            else:
                return {
                    "risk_level": "High",
                    "urgency": "Urgent",
                    "symptoms_to_watch": ["Chest pain", "Shortness of breath", "Easy fatigue", "Dizziness"],
                    "emergency_signs": "Severe chest pain, inability to breathe, or fainting"
                }
    
    def _parse_risk_from_text(self, text: str, language: str = "th") -> Dict:
        """Parse risk information from text when JSON parsing fails."""
        # Simple text parsing fallback
        risk_levels = ["Low", "Moderate", "High", "ต่ำ", "ปานกลาง", "สูง"]
        urgency_levels = ["Non-urgent", "Moderate", "Urgent", "ไม่เร่งด่วน", "ปานกลาง", "เร่งด่วน"]
        
        # Extract risk level
        risk_level = "ปานกลาง" if language == "th" else "Moderate"
        for level in risk_levels:
            if level.lower() in text.lower():
                risk_level = level
                break
        
        # Extract urgency
        urgency = "ปานกลาง" if language == "th" else "Moderate"
        for level in urgency_levels:
            if level.lower() in text.lower():
                urgency = level
                break
        
        return {
            "risk_level": risk_level,
            "urgency": urgency,
            "symptoms_to_watch": ["เจ็บหน้าอก", "หายใจลำบาก"] if language == "th" else ["Chest pain", "Shortness of breath"],
            "emergency_signs": "เจ็บหน้าอกรุนแรง" if language == "th" else "Severe chest pain"
        }

def preprocess_audio(file_bytes, file_format):
    """
    Preprocess audio file bytes into format suitable for analysis
    Returns dictionary with raw_audio, sample_rate, and other features
    """
    try:
        # Create temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_format}") as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name

        try:
            # Load with librosa
            # Use native sample rate to preserve quality for advanced analysis
            y, sr = librosa.load(temp_path, sr=None) 
            
            # Normalize audio
            y = librosa.util.normalize(y)
            
            # If audio is too short, pad it
            if len(y) < sr * 1.0: # Less than 1 second
                y = np.pad(y, (0, int(sr * 1.0) - len(y)))
                
            return {
                'raw_audio': y,
                'sample_rate': sr,
                'duration': len(y)/sr,
                'file_path': temp_path
            }
            
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
    except Exception as e:
        print(f"Error in preprocess_audio: {e}")
        return None

def predict_heart_condition(audio_data):
    """
    Wrapper to call appropriate prediction function based on engine configuration
    """
    if HEART_ANALYSIS_ENGINE == 'openai':
        # Use OpenAI only
        probs, prob_dict, label, conf, reasoning = openai_predict_heart_condition(audio_data)
        # Add reasoning to audio_data for later use if needed
        audio_data['predicted_condition'] = label
        audio_data['confidence'] = conf
        return probs, prob_dict
        
    elif HEART_ANALYSIS_ENGINE == 'local':
        # Use local advanced analysis only
        probs, prob_dict, label, conf, reasoning = predict_heart_condition_advanced(audio_data)
        audio_data['predicted_condition'] = label
        audio_data['confidence'] = conf
        return probs, prob_dict
        
    else: # hybrid
        # Use the advanced local analysis as primary for hybrid
        probs, prob_dict, label, conf, reasoning = predict_heart_condition_advanced(audio_data)
        audio_data['predicted_condition'] = label
        audio_data['confidence'] = conf
        return probs, prob_dict
# --- API Endpoints ---

@app.get("/")
def read_root():
    return {"message": "Welcome to CardiacZ API"}

@app.get("/health")
def health_check():
    """Health check endpoint for Docker health checks."""
    return {"status": "healthy", "service": "CardiacZ Backend"}

@app.post("/clear-cache")
def clear_cache():
    """Clear analysis cache to ensure fresh predictions."""
    clear_analysis_cache()
    return {"status": "success", "message": "Analysis cache cleared"}

@app.on_event("startup")
async def startup_event():
    """FastAPI startup event - server is starting up."""
    print("CardiacZ Backend server is starting up...")
    # Clear proxy environment variables on startup
    clear_proxy_env()
    
    # Check OpenAI availability
    if OPENAI_AVAILABLE:
        print("OpenAI library is available - chatbot functionality enabled")
    else:
        print("OpenAI library is not available - chatbot functionality disabled")
    
    if not OPENAI_API_KEY:
        print("WARNING: OPENAI_API_KEY not set - chatbot functionality will be disabled")
    
    # Check speech functionality
    if SPEECH_AVAILABLE:
        print("Speech recognition and TTS libraries loaded - CardiacZ-Talk enabled")
        if voice_assistant:
            print("CardiacZ-Talk voice assistant initialized successfully")
            # Clean up old audio files on startup
            voice_assistant.cleanup_old_audio_files()
    else:
        print("Speech libraries not available - CardiacZ-Talk disabled")

@app.on_event("shutdown")
async def shutdown_event():
    """FastAPI shutdown event - clean up resources."""
    print("CardiacZ Backend server is shutting down...")
    if voice_assistant:
        try:
            voice_assistant.cleanup_old_audio_files(max_age_hours=0)  # Clean all files
            print("Cleaned up all temporary audio files")
        except Exception as e:
            print(f"Error during cleanup: {e}")

@app.post("/analyze/enhanced")
async def analyze_enhanced(
    file: UploadFile = File(...),
    patient_age: Optional[str] = Form(None),
    patient_gender: Optional[str] = Form(None),
    symptoms: Optional[str] = Form(None),
    recording_location: Optional[str] = Form(None),
    generate_ai_report: bool = Form(False),
    language: str = Form("th"),
    waveform_only: bool = Form(False)  # true for microphone recordings: no analysis
):
    """
    Enhanced analysis endpoint accepting patient metadata.
    waveform_only returns the waveform of a microphone recording and no result.
    """
    file_bytes = await file.read()
    filename = file.filename or ""
    
    if not file_bytes:
        raise HTTPException(status_code=400, detail="No file content received.")
    
    print(f"Analyzing file: {filename} (Enhanced) - Waveform only: {waveform_only}")
    
    # --- Extract real waveform from audio file ---
    def extract_real_waveform(audio_bytes):
        """Extract actual waveform from uploaded/recorded audio"""
        try:
            import io
            import numpy as np
            from pydub import AudioSegment
            
            # ffmpeg detects the format; browsers record WebM or MP4 whatever the file name says
            audio = AudioSegment.from_file(io.BytesIO(audio_bytes))
            
            # Convert to mono and get samples
            audio = audio.set_channels(1)
            samples = np.array(audio.get_array_of_samples(), dtype=np.float32)
            
            # Normalize
            if np.max(np.abs(samples)) > 0:
                samples = samples / np.max(np.abs(samples))
            
            # Downsample to ~500 points for visualization
            target_points = 500
            if len(samples) > target_points:
                step = len(samples) // target_points
                samples = samples[::step][:target_points]
            
            return samples.tolist()
        except Exception as e:
            print(f"Error extracting waveform: {e}")
            return []
    
    # Microphone recordings are shown but not analysed: nothing here has been tested on them.
    if waveform_only:
        waveform = extract_real_waveform(file_bytes)
        if not waveform:
            raise HTTPException(status_code=400, detail="Could not read this recording.")
        return JSONResponse(content={"analysis_method": None, "waveform": waveform})
    
    # --- Unique Analysis Logic ---
    import time
    import random
    unique_analysis_id = f"{int(time.time())}_{random.randint(1000, 9999)}"
    
    # Determine file format
    file_format = None
    if file.content_type and file.content_type != 'application/octet-stream':
        file_format = file.content_type.split('/')[-1]
    
    if not file_format or file_format == 'octet-stream':
        if file.filename:
            file_extension = file.filename.split('.')[-1].lower()
            file_format = file_extension
    
    allowed_formats = ['wav', 'mp3', 'm4a', 'x-m4a', 'flac', 'aac', 'ogg', 'wma', 'mpeg']
    if file_format == 'mpeg': file_format = 'mp3'
    if file_format == 'x-m4a': file_format = 'm4a'

    if file_format not in allowed_formats:
        raise HTTPException(status_code=400, detail=f"File format '{file_format}' not supported.")

    try:
        audio_data = preprocess_audio(file_bytes, file_format)
        
        if audio_data is None:
            raise HTTPException(status_code=500, detail="Error processing audio file.")

        # Get prediction
        y_pred, prob_dict = predict_heart_condition(audio_data)
        
        primary_prediction = audio_data['predicted_condition']
        primary_confidence = audio_data['confidence'] / 100.0

        is_artifact = False
        if primary_prediction == 'artifact' and primary_confidence >= 0.70:
            is_artifact = True

        # Get condition info
        condition_info = HEART_CONDITIONS.get(primary_prediction, {
            "description": "Condition information not available.",
            "severity": "Unknown",
            "recommendations": [],
            "urgency": "Consult a professional"
        })
        
        # Prepare waveform data for visualization
        waveform_data = []
        try:
            raw_audio = audio_data.get('raw_audio')
            if raw_audio is not None:
                # Downsample to ~500 points for frontend visualization
                step = max(1, len(raw_audio) // 500)
                waveform_data = raw_audio[::step].tolist()
        except Exception as e:
            print(f"Error preparing waveform data: {e}")

        enhanced_data = {
            "analysis_method": "language_model" if HEART_ANALYSIS_ENGINE == "openai" else "rules",
            "predicted_condition": primary_prediction,
            "confidence": round(float(primary_confidence) * 100, 2),
            "medical_info": condition_info,
            "is_artifact": is_artifact,
            "probabilities": prob_dict,
            "waveform": waveform_data,
            "patient_info": {
                "age": patient_age,
                "gender": patient_gender,
                "symptoms": symptoms,
                "recording_location": recording_location
            }
        }
        
        return JSONResponse(content=enhanced_data)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.get("/talk/status")
async def talk_status():
    """Check status of voice assistant system."""
    return {
        "status": "ready" if voice_assistant else "unavailable",
        "speech_available": SPEECH_AVAILABLE,
        "openai_available": OPENAI_AVAILABLE
    }

@app.post("/talk/text")
async def text_talk(request: TextTalkRequest):
    """
    CardiacZ-Talk: Text conversation endpoint
    Accepts text, generates AI response, and returns response audio
    """
    if not voice_assistant:
        raise HTTPException(status_code=503, detail="Voice assistant is not initialized")

    try:
        # Generate AI response
        response_text = voice_assistant.generate_voice_response(request.text, request.language, request.context)
        
        # Convert response to speech
        response_audio_path = voice_assistant.text_to_speech(response_text, request.language)
        
        # Generate URL for audio file
        audio_filename = Path(response_audio_path).name
        audio_url = f"/audio/{audio_filename}"
        
        return VoiceTalkResponse(
            transcribed_text=request.text,
            response_text=response_text,
            audio_url=audio_url,
            language=request.language,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        print(f"Error in text talk: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing text conversation: {str(e)}")

@app.post("/talk")
async def voice_talk(
    file: UploadFile = File(...),
    language: str = Form("th"),
    context: Optional[str] = Form(None)
):
    """
    CardiacZ-Talk: Voice conversation endpoint
    Accepts audio file, transcribes it, generates AI response, and returns response audio
    """
    if not voice_assistant:
        raise HTTPException(status_code=503, detail="Voice assistant is not initialized")

    # Save uploaded file temporarily
    temp_filename = f"upload_{uuid.uuid4()}.webm"
    temp_path = voice_assistant.temp_audio_dir / temp_filename
    
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Parse context if provided
        context_dict = None
        if context:
            try:
                context_dict = json.loads(context)
            except:
                pass
        
        # Process conversation
        response = voice_assistant.process_voice_conversation(str(temp_path), language, context_dict)
        
        return response
        
    except Exception as e:
        print(f"Error in voice talk: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing voice conversation: {str(e)}")
    finally:
        # Clean up uploaded file
        if temp_path.exists():
            try:
                os.remove(temp_path)
            except:
                pass

@app.get("/audio/{filename}")
async def get_audio(filename: str):
    """Serve generated audio files."""
    if not voice_assistant:
        raise HTTPException(status_code=503, detail="Voice assistant is not initialized")
        
    file_path = voice_assistant.temp_audio_dir / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
        
    return FileResponse(file_path, media_type="audio/mpeg")

# --- TTS Demo Endpoint ---
class TTSDemoRequest(BaseModel):
    text: str
    language: str = "th"

@app.post("/demo/tts")
async def demo_tts(request: TTSDemoRequest):
    """
    Demo endpoint for ElevenLabs TTS (Maya female voice).
    Generates speech from text and returns audio file URL.
    """
    if not voice_assistant:
        raise HTTPException(status_code=503, detail="Voice assistant is not initialized")
    
    try:
        # Generate speech using ElevenLabs TTS (with gTTS fallback)
        audio_path = voice_assistant.text_to_speech(request.text, request.language)
        
        # Generate URL for audio file
        audio_filename = Path(audio_path).name
        audio_url = f"/audio/{audio_filename}"
        
        return {
            "success": True,
            "message": "Audio generated successfully",
            "text": request.text,
            "language": request.language,
            "audio_url": audio_url,
            "tts_engine": "ElevenLabs (Maya)" if os.getenv("ELEVENLABS_API_KEY") else "gTTS (fallback)"
        }
    except Exception as e:
        print(f"TTS Demo error: {e}")
        raise HTTPException(status_code=500, detail=f"Error generating speech: {str(e)}")