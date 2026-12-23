<div align="center">

<img src="assets/logo.svg" alt="CardiacZ logo: a heart crossed by a pulse line" height="96">

# CardiacZ

### Heart sound screening from one recording to a result a doctor can check

*It listens first. The doctor decides.*

![Research use only](https://img.shields.io/badge/research%20use%20only-not%20a%20diagnostic%20device-1D4ED8)
![React 18](https://img.shields.io/badge/React-18-20232a?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)

Gold Medal, INOVA 2025 · 1st Runner-Up, APICTA Awards 2025

<img src="assets/analysis.png" alt="CardiacZ result screen: the predicted class above the heart sound waveform" width="860">

</div>

> [!IMPORTANT]
> **Real:** the web app, the patient list, the audio upload, the signal processing and the waveform.
>
> **Demo:** the patients on this page are made up and the recording is from a public dataset. The class shown comes from hand-written rules, which are not accurate enough for real use. CardiacZ is not a diagnostic device and has not been through a clinical study.

## Contents

[Why it matters](#why-it-matters) · [Workflow](#workflow) · [Screens](#screens) · [Architecture](#architecture) · [Real vs demo](#real-vs-demo) · [Results](#results) · [Run it](#run-it) · [Limits](#limits) · [Team](#team) · [Image credits](#image-credits) · [License](#license)

## Why it matters

Listening to the heart is cheap and quick, but hearing a murmur takes years of practice. Many clinics have no heart specialist nearby. CardiacZ studies whether a recording and a computer can help staff decide who should be sent for a proper check.

## Workflow

| Step | What happens | Status |
|---|---|---|
| Patient | Age, sex and history are entered | Working |
| Sound | A WAV or MP3 recording is uploaded | Working |
| Signal | Heart rate, rhythm and frequency content are measured | Working |
| Class | Normal, murmur, valve narrowing, fast or slow rate | Experimental, rule-based |
| Live recording | Sound is recorded from the microphone | Waveform only, no class |
| Questions | The user asks about the result in Thai or English | Needs an external language model |

## Screens

Captured from the running app in December 2026.

| Web | |
|---|---|
| ![Patients](assets/patients.png)<br>Patient list, with made-up patients | ![Upload](assets/upload.png)<br>Add a recording |

## Architecture

```mermaid
flowchart LR
  MIC["Heart sound<br/>recording"] --> WEB["Web app"]
  PT["Patient history"] --> WEB
  WEB --> API["FastAPI"]
  API --> PRE["Clean and<br/>resample"]
  PRE --> FEAT["Rate, rhythm,<br/>frequency"]
  FEAT --> RULE["Rule-based<br/>class"]
  RULE --> RES["Result and<br/>waveform"]
  RES --> CHAT["Questions in<br/>Thai or English"]
  RES --> DOC["Doctor"]
```

## Real vs demo

| Item | Real | Demo or simulated |
|---|---|---|
| Upload, signal processing, waveform | Working software | |
| Class on screen | Computed from the uploaded sound by rules | The score is not a measured probability of disease |
| Microphone recording | The waveform is real | It is not analysed |
| Trained neural network | Trained during the project | Not connected to this web app |

## Results

These are tests of the rule-based class in the web app. None of them is a clinical performance claim.

| Result | Number | Read it with |
|---|---|---|
| Computer-made heart sounds, 6 classes | 9 of 18 correct | Test from September 2025. Valve narrowing and slow rate were all called murmur |
| Real normal recordings called normal | 21 of 349 | PASCAL 2011 set, December 2026. Most were called fast heart rate |
| Real murmur recordings called murmur | 32 of 125 | Same set and date |

The rules do not carry over to real recordings. The next step is to connect a trained model and test it on patients it has never seen.

## Run it

Needs Docker. The question chat also needs your own OpenAI API key; the sound upload works without one.

```bash
cp env.example .env
docker compose up --build
```

Open http://localhost:58502. The sign-in is a demo: any name works, so do not put this app on the internet or enter real patient data.

Without Docker, run `uvicorn app.main:app --port 8001` in `backend/` and `npm install && npm run dev` in `frontend/`. The backend needs Python 3.11 and FFmpeg. Tests: `python -m pytest tests` in `backend/`.

## Limits

- The class on screen must not be used for any decision about a patient.
- It has not been tested in a clinical study.
- Noise, movement and the choice of microphone change the result.
- A heart sound alone cannot confirm a valve disease. That needs an echocardiogram.

## Team

A team project with King Mongkut's University of Technology Thonburi (KMUTT). It was the first project in this series, before SmartLiva and PhatoX.

## Image credits

The waveform is from the PASCAL Classifying Heart Sounds Challenge 2011 (Bentley, Nordehn, Coimbra and Mannor). Patient names are made up.

## License

All rights reserved. The source code is here to read. The trained model weights and the recordings are not included.
