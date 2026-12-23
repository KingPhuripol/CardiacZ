"""The app must never invent a result. Run from backend/: python -m pytest tests"""
import io
import os

import numpy as np
import pytest
import soundfile

os.environ["OPENAI_API_KEY"] = ""  # set before the import, so .env cannot start paid calls
os.environ["HEART_ANALYSIS_ENGINE"] = "hybrid"

from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)
RATE = 4000


def wav(signal):
    out = io.BytesIO()
    soundfile.write(out, signal, RATE, format="WAV")
    return out.getvalue()


def beats(seconds=6):
    t = np.arange(seconds * RATE) / RATE
    lub, dub = (np.exp(-(((t - d) % 0.85) / 0.05) ** 2) for d in (0.1, 0.4))
    return 0.8 * (lub + 0.6 * dub) * np.sin(2 * np.pi * 60 * t)


def post(audio, **data):
    return client.post("/analyze/enhanced", files={"file": ("a.wav", audio, "audio/wav")}, data=data)


def test_a_recording_gets_a_waveform_and_no_result():
    body = post(wav(beats()), waveform_only="true").json()
    assert len(body["waveform"]) > 100
    assert body["analysis_method"] is None
    assert not {"predicted_condition", "confidence", "probabilities"} & set(body)


def test_an_unreadable_recording_is_an_error():
    assert post(b"not audio", waveform_only="true").status_code == 400


def test_an_upload_says_how_it_was_scored():
    body = post(wav(beats())).json()
    assert body["analysis_method"] == "rules"
    assert body["confidence"] == pytest.approx(100 * max(body["probabilities"].values()), abs=0.01)
    assert body["confidence"] < 98


def test_a_failure_is_never_reported_as_normal(monkeypatch):
    def broken(*_):
        raise RuntimeError("broken")

    monkeypatch.setattr(main, "analyze_heart_rate_advanced", broken)
    assert post(wav(beats())).status_code == 500
