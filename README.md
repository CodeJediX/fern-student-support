# Fern · Student support chatbot

**[Try Fern in your browser](https://codejedix.github.io/fern-student-support/)** · [Run with Ollama](#run-with-ollama) · [See the test results](#test-results) · [Browse the source notes](notes.txt)

Fern helps undergraduates find study tips and campus services. Each answer based on a note links to its source. Open **How this answer was made** to see which passages matched and why Fern chose one over another.

**From UBC source** marks study and stress advice summarised from UBC pages. **UBC Vancouver** marks campus information. **AI draft** identifies wording suggested by the local model. Fern keeps the source text and referral links separate so you can check them even if a draft fails.

> **Use fictional questions only.** Fern is an independent coursework prototype based on public UBC Vancouver guidance. It has no affiliation with UBC. Nobody monitors the chat. Fern cannot diagnose a condition, book an appointment or send help.

## Try a question

> I panic as soon as I start a practice exam.

Should Fern suggest another practice exam? The local search ranks revision advice first. The knowledge graph gives stress priority, so Fern chooses the passage on managing stress. You can see both choices in the expanded reply.

<p align="center">
  <a href="evidence/screens/rule.png"><img src="evidence/screens/rule.png" width="640" alt="Local Fern reply showing the top revision passage D1 and the selected stress passage E1"></a>
</p>

[Compare the browser reply](evidence/screens/browser.png) · [See the rule in the graph](fern.ttl) · [Inspect the test that removes it](audit.py)

| Try these questions in the [demo](https://codejedix.github.io/fern-student-support/) | What to look for |
| --- | --- |
| How do I book a counselling appointment? | Fern finds the booking instructions and links to the university page. |
| How long is the wait for a counselling appointment this week? | The notes have no live waiting times. Fern says it cannot confirm the answer. |
| Stress disrupts my everyday life. Is there professional help? | A second source appears under **Campus support**. |
| I keep putting off a large project. How do I get started? | Fern suggests smaller tasks. Select **What else?** and press **Send** to see the other planning passage. |

## How Fern works

Both versions use [12 short notes](notes.txt). Each note has two passages. Fern keeps the two urgent support passages available for a direct reply. It searches the remaining 22 passages.

| | [Browser demo](https://codejedix.github.io/fern-student-support/) | [Local application](fern.py) |
| --- | --- | --- |
| Setup | Open the page. No account needed. | Python 3.11 and Ollama |
| Search | JavaScript compares words using TF–IDF. | MiniLM compares meaning using 384 numbers per passage. |
| Knowledge graph | Uses [exported rules](docs/data.js) for topics, priorities and referrals. | RDFLib reads the relationships in the [RDF graph](fern.ttl). |
| Reply | Shows saved guidance and source links. | Also uses Qwen to draft a follow-up question and, for some topics, a first step. |
| Where questions go | Stay in the tab after the page loads. | Go to Flask on the same computer. Flask calls Ollama locally. |

The local app uses **retrieval-augmented generation (RAG)**. It finds a passage first, then gives Qwen the passage, question, topic and service. Fern [checks the draft](generation.py) before showing it. If Qwen times out, the student can still read the source text.

### Why the model writes only part of the reply

The notes contain 24 passages. Fern keeps the two urgent-support passages in note I outside the search index. A rule can return them directly, even when Ollama is offline.

For ordinary questions, the app controls the wording of the guidance, links and referrals. Qwen can draft a follow-up question and, for selected topics, a short next step. In one planning test it suggested **15 minutes** per task. The source gave no time limit. Fern rejected that draft and kept the original advice.

See the [two requests sent to Ollama for case 12](evidence/case-12-prompts.json). The first uses a raw prompt. The second sends separate system and prompt fields. The file includes selected response fields from the same session.

[Local chat](evidence/screens/chat.png) · [Two-source reply](evidence/screens/trace.png) · [Search code](docs/search.js) · [Screening rules](policy.py)

## Run with Ollama

The instructions below use **Windows PowerShell**, Git, Python 3.11 and [Ollama](https://ollama.com/download). The recorded tests used Ollama 0.40.26.

<details>
<summary>Already on the original Windows computer with CW01-Ollama installed?</summary>

From the project folder, run `python "Start Fern.py"`. The [launcher](Start%20Fern.py) uses the models and libraries in `%LOCALAPPDATA%\CW01-Ollama`. It opens a browser when Fern is ready. Leave the terminal open. Press Ctrl+C to stop.

</details>

### 1. Get the code and install the Python packages

```powershell
git clone https://github.com/CodeJediX/fern-student-support.git
cd fern-student-support
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

### 2. Load the two models

Download these files into a **separate folder** outside the repository.

| Purpose | Model file | Local name |
| --- | --- | --- |
| Search | [all-MiniLM-L6-v2-Q8_0.gguf](https://huggingface.co/second-state/All-MiniLM-L6-v2-Embedding-GGUF/blob/main/all-MiniLM-L6-v2-Q8_0.gguf) | `fern-mini` |
| Writing | [qwen2.5-0.5b-instruct-q4_k_m.gguf](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf) | `fern-qwen` |

If Ollama is already running locally, use that instance. To start a fresh instance with cloud features disabled, run these commands in a second PowerShell window. Leave it open.

```powershell
$env:OLLAMA_NO_CLOUD = '1'
ollama serve
```

In the first window, open the folder containing the two downloads. Run these commands there.

```powershell
'FROM ./all-MiniLM-L6-v2-Q8_0.gguf' | Set-Content -Encoding ascii mini.mod
'FROM ./qwen2.5-0.5b-instruct-q4_k_m.gguf' | Set-Content -Encoding ascii qwen.mod
ollama create fern-mini -f mini.mod
ollama create fern-qwen -f qwen.mod
ollama list
```

### 3. Start Fern

Return to the `fern-student-support` folder.

```powershell
.\.venv\Scripts\python fern.py
```

Open [Fern on this computer](http://127.0.0.1:5071/). Look for **Local Ollama**. Try the project question above. Open **How this answer was made** to check the selected passage, model and generation time.

<details>
<summary>Check the local setup or update the notes</summary>

- **Search unavailable?** Check that Ollama is listening on `127.0.0.1:11434`. Run `ollama list` and check both model names.
- **No AI draft?** Fern can reject a draft or skip generation for a direct reply. After a normal answer, check [loaded models](http://127.0.0.1:5071/inspect/runtime), the [index](http://127.0.0.1:5071/inspect/index) and the [graph](http://127.0.0.1:5071/inspect/graph).
- **Changed a note or rule?** Restart Fern to rebuild `fern.ttl` and `index.npz`. Run `.\.venv\Scripts\python build_site.py` to refresh `docs/data.js` for the browser.
- **Finished?** Press Ctrl+C in each server window you started.

</details>

## Test results

A separate AI agent wrote 24 new questions after reviewing the earlier system. On the first run, the local app matched **21 of 24** expected outcomes. The browser matched **20 of 24**. The fixes were then tested on the same questions.

| Test set | Local first run | Browser first run | Local retest | Browser retest |
| --- | ---: | ---: | ---: | ---: |
| [Development](cases.txt) | 64/64 | 64/64 | 64/64 | 64/64 |
| [Earlier issues](review_cases.txt) | 14/14 | 14/14 | 14/14 | 14/14 |
| [New questions](independent.txt) | 21/24 | 20/24 | 24/24 | 24/24 |

A pass means Fern chose the expected note or took the expected action, such as asking for more detail. **A correct note does not guarantee a useful reply.** For example, booking instructions cannot answer a question about waiting times. An [AI assessor reviewed the 15 local replies](evidence/response_review.csv) that gave advice in the first independent test. It rated 10 of 14 displayed follow-up questions as relevant and supported by the source. No human or clinical scoring was performed.

All questions were fictional. Only the first attempt on the 24 new questions tested unfamiliar wording. The retest checks known cases. There was no clinical or institutional validation.

The [latest checks](evidence/verification.json) cover the same 102 questions. All 19 urgent cases included the Sri Lankan and Vancouver contacts in both versions. The original result files keep the wording from earlier runs. See the [terminal captures](evidence/terminal/) and [updated interface](evidence/screens/).

[Original code and questions](https://github.com/CodeJediX/fern-student-support/tree/77670d540da08060786e1d092c87ffdf2b17b887) · [Local replies](evidence/independent.csv) · [Browser results](evidence/browser.json) · [Retest records](evidence/retest/) · [Graph and outage checks](evidence/retest/integration.txt)

<details>
<summary>Repeat the tests and inspect the graph</summary>

Keep Ollama running. Use PowerShell 7 in the repository folder. The last command also needs Node.js.

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python fern.py test
& $python checks.py
& $python audit.py
& $python evaluate.py replay
node browser_test.cjs cases.txt review_cases.txt independent.txt > replay/browser.json
```

The first command creates `results.json` for [audit.py](audit.py). The audit removes one graph link at a time, repeats the question and restores the link.

| Case | With the link | Without it |
| --- | --- | --- |
| 11 · Panic during a practice exam | Stress passage E1 | Revision passage D1 |
| 34 · Stress affecting everyday life | E2 and a counselling referral | E2 alone |

[evaluate.py](evaluate.py) writes the local results to `replay/`. The [browser test](browser_test.cjs) runs the JavaScript search in Node.js. Generated text and timings can vary. Test files may include rejected drafts.

</details>

## Support contacts

The [urgent reply](evidence/screens/safety.png) and the page footer show contacts for Sri Lanka and Vancouver. In Sri Lanka, call [1990 Suwa Seriya](https://www.1990.lk/faq/) for an ambulance or [119 for police](https://police.lk/police-emergency/?lang=en). For mental health support, call 1926, the [National Mental Health Helpline](https://nimh.health.gov.lk/). Fern cannot contact these services for you.

## Privacy and project credits

Use made-up examples without names or personal details. **Clear chat** removes the visible replies and the last passage ID. The web host receives normal page requests. Opening a source link visits another site. Fern cannot control browser or device logs.

The notes summarise public material from UBC Student Services and the Chapman Learning Commons. They can go out of date. Check the linked university pages for current information.

The tests used fictional cases. No student records or personal counselling records were used.

**AI use in this coursework**

OpenAI Codex generated the implementation, test cases, analysis and report at my request. A separate AI agent wrote the 24 independent questions. An AI assessor reviewed the replies.

I reviewed the draft and flagged the missing Sri Lankan contacts in the urgent reply. I also identified the unfinished disclosure and requested corrections to the links and appendices.
