import app as application

client = application.app.test_client()
BODY = {"text": "Hello", "source": "en", "target": "ur"}


def test_page_loads():
    assert client.get("/").status_code == 200


def test_rejects_empty_text():
    assert client.post("/api/translate", json={**BODY, "text": " "}).status_code == 400


def test_translates(monkeypatch):
    monkeypatch.setenv("TRANSLATOR", "mymemory")
    monkeypatch.setattr(application, "call_api", lambda *a, **k: {
        "responseStatus": 200, "responseData": {"translatedText": "ہیلو"}})
    assert client.post("/api/translate", json=BODY).json == {"translation": "ہیلو"}
