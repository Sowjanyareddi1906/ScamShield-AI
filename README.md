
# ScamShield
## Offline Job & Internship Scam Detection System

ScamShield is a local Flask-based prototype designed to screen job and internship offer messages for common scam warning indicators.

## Features

- Three interactive Live Demo samples
- Manual job offer input and analysis
- Risk scoring and risk classification
- Detection of common scam indicators
- Explainable screening reasons
- Danger warning banner and alert sound
- Offline rule-based analysis
- Algorithm and scoring equation explanation

## Technology Stack

- Python
- Flask
- Regular Expressions
- HTML
- CSS
- JavaScript
- Web Audio API

## Run the Project

Create a Python virtual environment:

    python -m venv .venv

Install dependencies:

    .venv\Scripts\python.exe -m pip install -r requirements.txt

Start the application:

    .venv\Scripts\python.exe app.py

Open the local application:

    http://127.0.0.1:5000

## Screening Method

Risk Score = min(100, Baseline + Matched Rule Weights + Missing Information Penalties)

The system checks predefined warning indicators and adds heuristic weights to calculate a preliminary screening score.

## Limitation

This is an explainable rule-based prototype, not a validated machine learning classifier. Its score is not a probability of fraud and it may produce false positives or false negatives. It cannot guarantee that an offer is genuine or fraudulent. Users should verify employers independently.
