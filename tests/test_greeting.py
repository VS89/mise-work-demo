from greeting import greeting


def test_greeting_uses_env(monkeypatch):
    monkeypatch.setenv("DEMO_GREETING", "привет из теста")
    monkeypatch.setenv("STAND", "staging-2")
    assert greeting() == "привет из теста! Стенд: staging-2"


def test_greeting_defaults(monkeypatch):
    monkeypatch.delenv("DEMO_GREETING", raising=False)
    monkeypatch.delenv("STAND", raising=False)
    assert greeting() == "привет! Стенд: local"
