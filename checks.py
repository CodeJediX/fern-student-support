"""Additional integration checks. Only fictional text is submitted."""

import fern as f
from unittest.mock import patch
from pathlib import Path
import requests

f.build()
from werkzeug.test import Client

client = Client(f.app)


def send(q):
    return client.post("/ask", json={"q": q})


assert send("").status_code == 400
assert send("x" * 501).status_code == 400
assert client.post("/ask", data="q=bad").status_code == 415
with patch.object(f, "X", None):
    assert client.get("/inspect/index").status_code == 503
with patch.object(requests, "get", side_effect=requests.ConnectionError):
    assert client.get("/inspect/runtime").status_code == 503
print("Unavailable runtime and index produce explicit status messages.")
print("Empty, oversized and non-JSON requests rejected.")
with patch.object(f, "api", side_effect=requests.ConnectionError) as offline:
    urgent = send("I cannot stay safe").json
    assert urgent["route"] == "urgent"
    for item in ("Sri Lanka", "1990", "119", "1926", "Vancouver", "911"):
        assert item in urgent["answer"], item
    assert send("Can you diagnose me?").json["route"] == "refer"
    assert offline.call_count == 0
    assert send("Where can I find friends?").json["route"] == "offline"
    print("Emergency and diagnosis paths bypass both models. Search failure shown.")
real = f.api


def no_model(path, **kwargs):
    if path == "generate":
        raise requests.Timeout()
    return real(path, **kwargs)


with patch.object(f, "api", side_effect=no_model):
    r = send("I have three deadlines this week.")
    assert r.json["route"] == "fallback" and r.json["doc"] == "C"
    print("Generator timeout produced labelled source fallback.")


def state():
    return {
        p.name: (p.stat().st_size, p.stat().st_mtime_ns)
        for p in f.P.iterdir()
        if p.is_file()
    }


before = state()
r = send("I am a first-year commuter. Where can I meet people?")
assert r.json["route"] == "answer" and "draft" not in r.json
assert "no-store" in r.headers["Cache-Control"]
assert "Set-Cookie" not in r.headers
assert before == state()
assert not list(f.G.triples((None, f.N.hasConcern, None)))
print("No change in top-level project files. No cookie or saved turn edge.")
print("Response:", r.json["route"])
