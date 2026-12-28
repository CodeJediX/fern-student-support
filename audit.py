import json, fern as f
import numpy as np, requests
from pathlib import Path
from unittest.mock import patch
from werkzeug.test import Client
from rdflib import Graph

p = f.P
rows = json.loads((p / "results.json").read_text())
assert len(rows) == 64
f.build()
graph = Graph().parse(p / "fern.ttl")
assert set(graph) == set(f.G)
assert np.allclose(np.linalg.norm(f.X, axis=1), 1)
assert f.X.shape == (22, 384)
for k in f.docs:
    c = graph.value(f.N[k], f.N.appliesTo)
    assert (c, f.N.supportedBy, f.N[k]) in graph
    assert graph.value(f.N[k], f.N.source)
    assert len(list(graph.objects(f.N[k], f.N.description))) == 2
print(len(graph), "triples, graph round-trip and all records pass")
for r in rows:
    if r["route"] == "answer":
        assert r["answer"].startswith(f.chunks[r["hit"]])
        assert r["url"] == f.docs[r["doc"]]["url"]
        assert r["tokens"] > 0 and r["model"] == f.LM
print("All answers trace to the primary source and local model.")
client = Client(f.app)


def send(q, prev=""):
    return client.post("/ask", json=dict(q=q, previous=prev)).json


for a in [send("What else?"), send("What else?", "I1"), send("What else?", ["C1"])]:
    assert a["route"] == "clarify"
assert send("What else?", "C1")["hit"] == "C2"
assert send("How do I make friends?", "C1")["doc"] == "F"
with patch.object(f, "api", side_effect=requests.ConnectionError) as offline:
    assert send("I cannot stay safe", "D1")["route"] == "urgent"
    assert send("My email is example@example.org")["route"] == "privacy"
    assert send("Can you diagnose me?")["route"] == "refer"
    assert offline.call_count == 0
print("Context, topic switch, invalid IDs, offline safety and privacy checks pass")


def drop(s, pred, o, query):
    edge = (s, pred, o)
    assert edge in f.G
    a = f.ask(query)
    f.G.remove(edge)
    try:
        b = f.ask(query)
    finally:
        f.G.add(edge)
    return a, b


for i, s, pred, o in [
    (11, f.N.Stress, f.N.precedes, f.N.Revision),
    (34, f.N.Stress, f.N.referIfPersistent, f.N.Counselling),
]:
    a, b = drop(s, pred, o, rows[i - 1]["query"])
    print(i, "with/without", a["hit"], b["hit"], "referral" in a, "referral" in b)
    if i == 11:
        assert a["hit"] == "E1" and b["hit"] == "D1"
    else:
        assert "referral" in a and "referral" not in b and a["hit"] == b["hit"]
assert len(f.G) == len(graph)
