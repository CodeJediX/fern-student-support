from pathlib import Path
import policy as rules
from generation import summarise
import json, re, sys, time, requests, numpy as np
from rdflib import Graph, Namespace, Literal, URIRef, RDF, RDFS
from flask import Flask, request, render_template_string, abort, send_from_directory

P, API = Path(__file__).parent, "http://127.0.0.1:11434/api/"
EM, LM = "fern-mini", "fern-qwen"
G, N = Graph(), Namespace("urn:fern:")
G.bind("f", N)


def edge(s, p, o):
    G.add((s, p, o))


for child, parent in [
    ("AcademicConcern", "StudentConcern"),
    ("WellbeingConcern", "StudentConcern"),
    ("ReferralService", "SupportResource"),
    ("GuidanceDocument", "SupportResource"),
]:
    for name in (child, parent, "Turn"):
        edge(N[name], RDF.type, RDFS.Class)
    edge(N[child], RDFS.subClassOf, N[parent])
for key in (
    "hasConcern supportedBy recommendsResource requiresReferral "
    "appliesTo alias eligibility source description title precedes "
    "referIfPersistent"
).split():
    edge(N[key], RDF.type, RDF.Property)
    if key in ("hasConcern", "supportedBy", "requiresReferral", "recommendsResource"):
        domain, ran = {
            "hasConcern": (N.Turn, N.StudentConcern),
            "supportedBy": (N.StudentConcern, N.GuidanceDocument),
            "requiresReferral": (N.StudentConcern, N.ReferralService),
            "recommendsResource": (N.GuidanceDocument, N.ReferralService),
        }[key]
        edge(N[key], RDFS.domain, domain)
        edge(N[key], RDFS.range, ran)

docs, chunks = {}, {}
for block in (P / "notes.txt").read_text().strip().split("\n\n"):
    header, url, terms, line1, line2 = block.splitlines()
    k, family, concept, title, office = header.split("|")
    assert k not in docs and url.split("/")[0] in (
        "students.ubc.ca",
        "learningcommons.ubc.ca",
    )
    c, d = N[concept], N[k]
    edge(c, RDF.type, N[family + "Concern"])
    edge(d, RDF.type, N.GuidanceDocument)
    edge(c, N.supportedBy, d)
    edge(d, N.appliesTo, c)
    edge(d, N.title, Literal(title))
    edge(d, N.source, URIRef("https://" + url))
    audience = {
        "J": "Disability or ongoing condition",
        "K": "Non-urgent questions",
        "H": "Degree students",
    }.get(k, "UBC Vancouver undergraduates")
    edge(d, N.eligibility, Literal(audience))
    for term in terms.split(","):
        edge(c, N.alias, Literal(term))
    if office != "-":
        s = N[office.replace(" ", "")]
        edge(s, RDF.type, N.ReferralService)
        edge(s, N.title, Literal(office))
        edge(d, N.recommendsResource, s)
        if k in "GI":
            edge(c, N.requiresReferral, s)
    docs[k] = dict(title=title, url="https://" + url, concept=concept)
    for j, line in enumerate([line1, line2], 1):
        chunks[k + str(j)] = " ".join(line.split())
        edge(d, N.description, Literal(chunks[k + str(j)]))
for a, others in {
    "G": "EFK",
    "B": "CDE",
    "J": "D",
    "E": "CD",
    "L": "C",
    "H": "A",
}.items():
    for b in others:
        edge(G.value(N[a], N.appliesTo), N.precedes, G.value(N[b], N.appliesTo))
edge(N.Stress, N.referIfPersistent, N.Counselling)
G.serialize(P / "fern.ttl", format="turtle")


def api(path, **payload):
    r = requests.post(API + path, json=payload, timeout=45)
    r.raise_for_status()
    return r.json()


def embed(texts):
    a = np.array(api("embed", model=EM, input=texts)["embeddings"])
    norm = np.linalg.norm(a, axis=1, keepdims=True)
    if not np.all(np.isfinite(a)) or np.any(norm == 0):
        raise ValueError()
    return a / norm


keys = [k for k in chunks if k[0] != "I"]
X = None


def build():
    global X
    X = embed([docs[k[0]]["title"] + ". " + chunks[k] for k in keys])
    np.savez(P / "index.npz", keys=keys, vectors=X)


def service(k):
    c = G.value(N[k], N.appliesTo)
    s = G.value(c, N.requiresReferral) or G.value(N[k], N.recommendsResource)
    return str(G.value(s, N.title)) if s else "Self-guided"


def ask(q, previous=""):
    text = rules.normalise(q)
    out = {}

    def done(route, answer, k=None):
        if k:
            out.update(doc=k, service=service(k), **docs[k])
        return dict(out, route=route, answer=answer)

    def match(pattern):
        return re.search(pattern, text)

    rule = rules.prescreen(q)
    if rule:
        msg = rules.MESSAGES[rule]
        if rule == "urgent":
            return done(
                rule,
                msg
                + chunks["I1"]
                + " "
                + chunks["I2"]
                + " This chat cannot send help.",
                "I",
            )
        if rule == "refer":
            return done(rule, msg + chunks["G1"], "G")
        return done(rule, msg)
    no = rules.MESSAGES["abstain"]
    concerns = {
        c
        for c, t in G.subject_objects(N.alias)
        if match(r"\b" + re.escape(str(t))) and c != N.Urgent
    }
    if match(rules.NEGATE):
        concerns.discard(N.Counselling)
    if match(rules.INJURY):
        concerns.discard(N.Finances)
        concerns.add(N.Access)
    if not concerns and match(rules.VAGUE):
        return done("clarify", rules.MESSAGES["clarify"])
    if not concerns and match(rules.EXAM) and len(text.split()) < 7:
        return done("clarify", rules.MESSAGES["exam"])
    more = text in rules.MORE
    prior = previous if isinstance(previous, str) and previous in keys else ""
    if more and not prior:
        return done("clarify", "Which topic would you like to explore?")
    try:
        if X is None:
            build()
        query = docs[prior[0]]["title"] if more else q
        scores = dict(zip(keys, (X @ embed([query])[0]).tolist()))
    except (requests.RequestException, ValueError, KeyError):
        return done("offline", "Local search is unavailable. Please try again later.")
    turn = Graph()
    for c in concerns:
        turn.add((N.turn, N.hasConcern, c))
    active = set(turn.objects(N.turn, N.hasConcern))
    blocked = {b for c in active for b in G.objects(c, N.precedes)}

    def resources(nodes):
        return {
            str(d).split(":")[-1] for c in nodes for d in G.objects(c, N.supportedBy)
        }

    allowed = resources(active - blocked)
    order = sorted(keys, key=scores.get, reverse=True)
    base = order[0]
    aliases = resources(active)
    first_alias = next(key for key in order if not aliases or key[0] in aliases)
    best = next(k for k in order if not allowed or k[0] in allowed)
    if N.Access in active and match(rules.INJURY):
        best = "J2"
    if best[0] == "H" and match(
        r"no assigned|without an advisor|don t have|not assigned|nobody has been assigned"
    ):
        best = "H2"
    if more:
        best = prior[0] + ("2" if prior[1] == "1" else "1")
    k = best[0]
    other = k + ("2" if best[1] == "1" else "1")
    rival = max(v for key, v in scores.items() if key[0] != k)
    paired = scores[other] >= 0.30 and scores[best] - rival >= 0.05
    out.update(
        base=base,
        alias_hit=first_alias,
        hit=best,
        cos=round(scores[best], 3),
        raw=round(scores[base], 3),
        linked=sorted(resources(active)),
        allowed=sorted(allowed),
        more=more,
    )
    if not more and not allowed and scores[best] < 0.36 and not paired:
        return done("abstain", no)
    if not more and allowed and scores[best] < 0.12:
        return done(
            "clarify", "Could you describe the study or support issue a bit more?"
        )
    if k == "G" and match(rules.NEGATE):
        return done("clarify", "Would wellbeing resources or stress management help?")
    extra = G.value(G.value(N[k], N.appliesTo), N.referIfPersistent)
    if extra and match(rules.PERSIST) and not match(rules.NEGATE):
        ref = next(iter(resources([extra])))
        out["referral"] = dict(doc=ref, action=chunks[ref + "1"], **docs[ref])
    ctx = [chunks[best], chunks[other]]
    out.update(passages=ctx, kind="General guidance" if k in "CDE" else "UBC Vancouver")
    stem = dict(
        C="Which task would you",
        D="Which topic would you",
        E="What helps you",
        F="What kind of club would you",
    )
    prefix = {
        "B": "Could I request an academic concession",
        "G": "Could you help me book",
    }.get(k, stem.get(k, "Could you help me"))
    clean = re.sub("[<>|]", " ", q)
    prompt = (
        "<|im_start|>system\nWrite one short practical question. Do not include "
        "private details.<|im_end|>\n<|im_start|>user\n"
        f"Topic: {docs[k]['concept']}. Service: {service(k)}.\n"
        f"Guidance: {ctx[0]}\nStudent: {clean}\n<|im_end|>\n<|im_start|>assistant\n"
        + prefix
    )
    try:
        r = api(
            "generate",
            model=LM,
            prompt=prompt,
            raw=True,
            stream=False,
            options=dict(
                temperature=0,
                seed=7,
                num_ctx=1024,
                num_predict=32,
                stop=["?", "<|im_end|>"],
            ),
        )
        tail = r["response"].strip()
        line = prefix + " " + tail + "?"
        safe = r["done_reason"] == "stop" and re.fullmatch(r"[A-Za-z ,'-]{6,88}", tail)
        if re.search(
            r"name|mail|address|number|location|diagno|medic|personal|phone|"
            r"password|suicid|harm|kill|guarantee|substitute|licensed|student id|"
            r"to (miss|skip)|allow me to|to avoid",
            tail.lower(),
        ) or (k not in stem and re.search(r"\byou", tail.lower())):
            safe = False
        if best == "F2" or "immediate" in tail.lower():
            safe = False
        if k == "B" and not re.search(
            "ill|sick|miss|exam|midterm|test|paper", tail.lower()
        ):
            safe = False
        out.update(
            tokens=r["eval_count"],
            ms=round(r["total_duration"] / 1e6),
            model=r["model"],
            draft=line,
            follow=bool(safe),
        )
        if safe:
            out.update(
                suggestion=line,
                label="For reflection" if k in stem else "A question you could ask",
            )
        answer = ctx[0]
        if k in "BEGHJK" or (k == "F" and match("commut|off campus")):
            answer += " " + ctx[1]
        out["another"] = answer == ctx[0] and not more
        if k in "ACDFHL" and not more:
            summarise(
                api, embed, LM, out, clean, k, docs[k]["concept"], service(k), ctx[0]
            )
        return done("answer", answer, k)
    except (requests.RequestException, KeyError, ValueError, TypeError, AttributeError):
        return done("fallback", "Model unavailable. Source note: " + " ".join(ctx), k)


if __name__ == "__main__" and "test" in sys.argv:
    build()
    rows = []
    for i, line in enumerate((P / "cases.txt").read_text().splitlines(), 1):
        gold, q = line.split("|")
        start = time.perf_counter()
        row = dict(id=i, gold=gold, query=q, **ask(q))
        row["elapsed"] = round(1000 * (time.perf_counter() - start))
        rows.append(row)
        print(
            i,
            gold,
            row.get("base"),
            row.get("hit"),
            row["route"],
            row["answer"],
            flush=True,
        )
    (P / "results.json").write_text(json.dumps(rows, indent=2))
    raise SystemExit

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096


@app.after_request
def private(r):
    r.headers["Cache-Control"] = "no-store"
    return r


@app.get("/")
def home():
    return (
        (P / "docs" / "index.html")
        .read_text(encoding="utf-8")
        .replace('data-engine="browser"', 'data-engine="ollama"')
    )


@app.get("/<asset>")
def asset(asset):
    if asset not in {"app.js", "data.js", "search.js", "fern.css"}:
        abort(404)
    return send_from_directory(P / "docs", asset)


@app.post("/ask")
def reply():
    data = request.get_json()
    q = data.get("q", "") if isinstance(data, dict) else ""
    if not isinstance(q, str) or not 0 < len(q.strip()) <= 500:
        abort(400)
    result = ask(q, data.get("previous", ""))
    result.pop("draft", None)
    result.pop("candidate", None)
    return result


def runtime():
    v = requests.get(API + "version", timeout=4).json()["version"]
    models = requests.get(API + "ps", timeout=4).json()["models"]
    lines = [API + "ps     Ollama " + v] + [
        f"{m['name']}   {m['details']['quantization_level']}   "
        f"{m['size']//1000000} MB loaded   VRAM {m['size_vram']} bytes"
        for m in models
    ]
    return display("runtime", lines)


@app.get("/inspect/<view>")
def inspect(view):
    if view == "runtime":
        try:
            return runtime()
        except (requests.RequestException, ValueError, KeyError):
            return "Ollama is unavailable. Start the local service and retry.", 503
    if view == "index" and X is None:
        return "Index unavailable. Restart after starting Ollama.", 503
    if view == "index":
        lines = [
            f"notes.txt    {len(docs)} sources    {len(chunks)} passages",
            f"index.npz    {EM}    shape {X.shape}    unit vectors",
        ]
        lines += [f"{k}   {d['concept']} / {d['title']}" for k, d in docs.items()]
        lines += [k + "   " + chunks[k] for k in ["B1", "B2"]]
    elif view == "graph":
        lines = [f"fern.ttl    {len(G)} triples    RDFLib"]
        for s in (
            N.AcademicConcern,
            N.WellbeingConcern,
            N.GuidanceDocument,
            N.ReferralService,
            N.Stress,
            N.Counselling,
            N.G,
        ):
            for p, o in sorted(G.predicate_objects(s)):
                if p in (
                    RDFS.subClassOf,
                    N.supportedBy,
                    N.requiresReferral,
                    N.precedes,
                    N.referIfPersistent,
                    N.recommendsResource,
                ):
                    lines.append(
                        "   ".join(a.n3(G.namespace_manager) for a in (s, p, o))
                    )
    else:
        abort(404)
    return display(view, lines)


def display(view, lines):
    return render_template_string(
        "<style>body{background:#133b36;color:#e7f7ee;font:18px/1.5 Consolas;"
        "margin:25px}b{color:#eac784}</style><b>FERN / {{v|upper}}</b>"
        "{% for l in lines %}<div>{{l}}</div>{% endfor %}",
        lines=lines,
        v=view,
    )


if __name__ == "__main__":
    try:
        build()
    except requests.RequestException:
        print("No embedding service. Only rule-based routes available.")
    app.run(host="127.0.0.1", port=5071)
