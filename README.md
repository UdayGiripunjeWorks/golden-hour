# Golden Hour

A Marathi, Hindi and English assistant that helps cyber-fraud victims act in the first hour after a scam:
it shows the right emergency step at once, reads payment SMS and screenshots, and drafts the
cybercrime complaint and bank letter from facts the victim has confirmed.

It never promises money back, never files anything by itself, and never invents facts.

> Status: Stage 2 (SMS extraction). Built with fake data only.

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

## Run the app

```
python -m streamlit run app.py
```

## Score the extractor on the fake test SMS

```
python check_extraction.py
```

## Results so far

**Stage 2, SMS extraction** (10 fake SMS, `gemini-3.5-flash-lite`, 11 Dec 2026)

| Field | Correct |
|---|---|
| Amount | 10/10 |
| Date | 10/10 |
| Payment type | 10/10 |
| Reference number | 10/10 |
| Scammer's UPI ID | 10/10 |

Limits of this result: the 10 cases were written by the developer, so they are cleaner than real
messages. Stage 6 extends the test set to 40 cases with messier and incomplete SMS.

**Model choice:** the free tier allows 20 requests a day for Gemini Flash but 500 for Flash-Lite.
Flash-Lite matched Flash on these cases (Flash scored 7/7 before hitting its daily limit), so
Flash-Lite is the default.

**Failures found and fixed**

- Marathi SMS: the reference came back in Devanagari digits (६३४८…). Python now converts it to 0-9.
