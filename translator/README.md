# Language Translator (Python + Flask)

## Run
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## Use Google or Microsoft
Copy `.env.example` to `.env`, set `TRANSLATOR` and the matching key, then restart.

## Test
    pytest

## Deploy (Linux host)
    pip install gunicorn
    gunicorn app:app
Add rate limiting before exposing a paid API key to the public.
