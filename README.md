# Golden Hour

A Marathi, Hindi and English assistant that helps cyber-fraud victims act in the first hour after a scam:
it shows the right emergency step at once, reads payment SMS and screenshots, and drafts the
cybercrime complaint and bank letter from facts the victim has confirmed.

It never promises money back, never files anything by itself, and never invents facts.

> Status: Stage 0 (setup). Built with fake data only.

## Setup (Windows)

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`, paste your Gemini API key, then:

```
python hello_gemini.py
```
