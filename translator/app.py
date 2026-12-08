import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

LANGUAGES = {
    "en": "English", "ur": "Urdu", "sd": "Sindhi", "hi": "Hindi", "ar": "Arabic",
    "fa": "Persian", "pa": "Punjabi", "bn": "Bengali", "zh": "Chinese",
    "ja": "Japanese", "ko": "Korean", "fr": "French", "de": "German",
    "es": "Spanish", "it": "Italian", "pt": "Portuguese", "ru": "Russian",
    "tr": "Turkish",
}


class TranslationError(Exception):
    pass


def call_api(method, url, **kwargs):
    try:
        response = requests.request(method, url, timeout=15, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.HTTPError as error:
        code = error.response.status_code
        raise TranslationError(f"Translation service returned error {code}.")
    except (requests.RequestException, ValueError):
        raise TranslationError("Could not reach the translation service.")


def mymemory(text, source, target):
    if len(text.encode()) > 500:
        raise TranslationError("The free service takes about 500 bytes. Shorten the text.")
    code = lambda c: {"zh": "zh-CN", "auto": "Autodetect"}.get(c, c)
    data = call_api("GET", "https://api.mymemory.translated.net/get",
                    params={"q": text, "langpair": f"{code(source)}|{code(target)}"})
    if str(data.get("responseStatus")) != "200":
        raise TranslationError(data.get("responseDetails") or "Translation failed.")
    return data["responseData"]["translatedText"]


def google(text, source, target):
    body = {"q": text, "target": target, "format": "text"}
    if source != "auto":
        body["source"] = source
    data = call_api("POST", "https://translation.googleapis.com/language/translate/v2",
                    headers={"X-goog-api-key": os.getenv("GOOGLE_API_KEY", "")}, json=body)
    return data["data"]["translations"][0]["translatedText"]


def microsoft(text, source, target):
    code = lambda c: "zh-Hans" if c == "zh" else c
    params = {"api-version": "3.0", "to": code(target)}
    if source != "auto":
        params["from"] = code(source)
    headers = {"Ocp-Apim-Subscription-Key": os.getenv("AZURE_TRANSLATOR_KEY", "")}
    if os.getenv("AZURE_TRANSLATOR_REGION"):
        headers["Ocp-Apim-Subscription-Region"] = os.environ["AZURE_TRANSLATOR_REGION"]
    data = call_api("POST", "https://api.cognitive.microsofttranslator.com/translate",
                    params=params, headers=headers, json=[{"Text": text}])
    return data[0]["translations"][0]["text"]


PROVIDERS = {"mymemory": mymemory, "google": google, "microsoft": microsoft}


@app.get("/")
def index():
    return render_template("index.html", languages=LANGUAGES)


@app.post("/api/translate")
def translate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object."), 400
    text, source, target = data.get("text"), data.get("source"), data.get("target")
    if not isinstance(text, str) or not text.strip():
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > 5000:
        return jsonify(error="Text is limited to 5000 characters."), 400
    valid = list(LANGUAGES)
    if source not in valid + ["auto"] or target not in valid:
        return jsonify(error="Choose supported languages."), 400
    if source == target:
        return jsonify(translation=text)
    provider = PROVIDERS.get(os.getenv("TRANSLATOR", "mymemory"))
    if provider is None:
        return jsonify(error="TRANSLATOR setting is invalid."), 500
    try:
        return jsonify(translation=provider(text.strip(), source, target))
    except TranslationError as error:
        return jsonify(error=str(error)), 502


if __name__ == "__main__":
    app.run(port=5000)
