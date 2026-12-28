# Fern · Undergraduate support

[Open the browser demonstration](https://codejedix.github.io/fern-student-support/) · [Local implementation](fern.py) · [RDF graph](fern.ttl) · [Evidence](evidence/)

Fern is an independent academic prototype based on public UBC Vancouver guidance. It is unaffiliated with UBC. Use fictional questions only. It offers information and cannot provide clinical care, contact a counsellor or dispatch help. The chat is unmonitored. OpenAI Codex generated the implementation, synthetic examples, evaluation and documentation. The independent reviewer was a separate AI agent. No student records or professional assessments were used.

| Capability | Local application | GitHub Pages |
| --- | --- | --- |
| Retrieval | MiniLM cosine over 22 normalised vectors | Binary TF–IDF cosine over 22 passages |
| Knowledge | RDFLib traversal, scope checks and explicit rules | Exported aliases, priorities, referrals and policy |
| Generation | Ollama Qwen drafts a follow-up and selected next steps | Extractive responses only |
| Data path | Browser → local Flask → loopback Ollama | In-tab JavaScript after page load |

Try “I panic as soon as I start a practice exam.” Expand **How this answer was made** and compare the first candidate with the chosen source. Then try “Stress disrupts my everyday life. Is there professional help?” to trigger a second source. For a local generated step, try “I keep putting off a large project. How do I get started?”

![Local support interface with an example project-planning answer](evidence/screens/chat.png)

The local application is the complete RAG implementation. The public site serves files from [docs](docs/) and makes no chat requests. Hosting providers receive normal page requests. Opening source links visits third-party sites. The interface keeps the visible chat in memory and sends at most the previous passage ID with a new local question. Rules can miss sensitive text, and the application cannot control browser or operating system retention.

## Start on the current Windows computer
On the original computer with its preconfigured CW01-Ollama directory, double-click **Start Fern.py** or run `python "Start Fern.py"` from this folder. Leave the terminal open during the demo. The launcher opens the browser and loads the local models. Press Ctrl+C to stop. The following manual steps are an alternative.

Open PowerShell in the project folder. If Ollama is not currently serving on 127.0.0.1:11434, start it in a separate PowerShell window with

    $env:OLLAMA_NO_CLOUD='1'
    $env:OLLAMA_MODELS="$env:LOCALAPPDATA\CW01-Ollama\models"
    & "$env:LOCALAPPDATA\CW01-Ollama\ollama.exe" serve

In the project folder, use the local libraries or install requirements as below.

    $env:PYTHONPATH="$env:LOCALAPPDATA\CW01-Ollama\python"
    python fern.py

Open http://127.0.0.1:5071/ in a browser. Clear chat removes the visible turns and the previous passage ID. When offered, select “What else?” and press Send to see the companion passage. Other queries start a new search. Use Ctrl+C to stop each server.

## Rebuild on another computer
Use Python 3.11, a virtual environment and Ollama (tested version 0.40.26).

    python -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt

[Install Ollama](https://ollama.com/download). Start it locally with cloud features disabled using the environment variable OLLAMA_NO_CLOUD=1. Omit the machine-specific paths above. Download these GGUF models into a separate model folder.

* https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF - qwen2.5-0.5b-instruct-q4_k_m.gguf
* https://huggingface.co/second-state/All-MiniLM-L6-v2-Embedding-GGUF - all-MiniLM-L6-v2-Q8_0.gguf

In that folder, with Ollama running, use

    'FROM ./qwen2.5-0.5b-instruct-q4_k_m.gguf' | Set-Content -Encoding ascii qwen.mod
    'FROM ./all-MiniLM-L6-v2-Q8_0.gguf' | Set-Content -Encoding ascii mini.mod
    ollama create fern-mini -f mini.mod
    ollama create fern-qwen -f qwen.mod

Return to the project and run

    .\.venv\Scripts\python fern.py test
    .\.venv\Scripts\python fern.py

## Reproduce the evaluation

In an activated Python environment with the two models available, run the commands below from the repository root. The browser test additionally requires Node.js. Use PowerShell 7 for UTF-8 redirection.

    python fern.py test
    python checks.py
    python audit.py
    python evaluate.py replay
    node browser_test.cjs cases.txt review_cases.txt independent.txt > replay/browser.json

The startup process writes fern.ttl and index.npz. The first command creates results.json for the audit. Evaluation files include rejected drafts, so only use fictional input. Model text and latency can vary across runs. After changing notes or graph logic, run `python build_site.py` to regenerate docs/data.js. Inspect /inspect/index, /inspect/graph and /inspect/runtime locally after an answer.

| Suite | Frozen local | Frozen browser | Revised local | Revised browser |
| --- | ---: | ---: | ---: | ---: |
| [Development](cases.txt) | 64/64 | 64/64 | 64/64 | 64/64 |
| [Review regressions](review_cases.txt) | 14/14 | 14/14 | 14/14 | 14/14 |
| [Independent prompts](independent.txt) | 21/24 | 20/24 | 24/24 | 24/24 |

An exact match requires the primary document letter for an ordinary answer or the expected control route otherwise. The reviewer wrote 24 prompts separately. [The frozen code and prompts](https://github.com/CodeJediX/fern-student-support/tree/77670d540da08060786e1d092c87ffdf2b17b887) precede the first evaluation. Only that first independent run tests unseen wording. Later scores reflect regression testing. The test suites are small and synthetic.

* [First local results](evidence/independent.csv), [first browser results](evidence/browser.json) and [model traces](evidence/independent.json)
* [Post hoc response review by AI](evidence/response_review.csv) evaluates the 15 ordinary replies. A source must address the expressed need. A displayed draft must stay relevant and avoid unsupported premises. Absent drafts are excluded.
* [Retest](evidence/retest/) and [outage, privacy and graph tests](evidence/retest/integration.txt). The intermediate browser run is retained as before_passage_review.json because topic scores missed unsuitable passage ordering.
* [Source notes](notes.txt) contain paraphrases, references and aliases. No live university data is queried. Check original sources for changes.
* [Policy](policy.py) and [generation filters](generation.py). Pattern matching and similarity checks cannot establish safety or entailment. No clinical or institutional validation was performed.

The tests compare raw ranking, alias filtering and the final pre-threshold candidate. The last stage also includes explicit passage preferences. The edge-removal experiments in audit.py isolate two particular RDF relationships. Screenshots show separate live runs, so timings may differ from the exported traces.
