"""Start the coursework demo. The project stays on loopback."""
from pathlib import Path
import json, os, sys, subprocess, time, webbrowser, urllib.request
from threading import Timer
base = Path(os.environ.get("LOCALAPPDATA","."))/"CW01-Ollama"
sys.path.insert(0, str(base/"python"))
child = None
def inventory():
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags",timeout=2) as reply:
            return {m["name"].split(":")[0] for m in json.load(reply)["models"]}
    except OSError:
        return None
try:
    if inventory() is None:
        child = subprocess.Popen([str(base/"ollama.exe"),"serve"],
            env=dict(os.environ, OLLAMA_NO_CLOUD="1",OLLAMA_MODELS=str(base/"models"),
                     OLLAMA_HOST="127.0.0.1:11434"),
            creationflags=subprocess.CREATE_NO_WINDOW)
        for _ in range(40):
            if inventory() is not None:break
            time.sleep(.5)
    if not {"fern-mini","fern-qwen"} <= (inventory() or set()):
        raise RuntimeError("The coursework models are unavailable. See README.md.")
    import fern
    from werkzeug.serving import make_server
    fern.build()
    if "--check" in sys.argv:
        result=fern.ask("How should I plan my week?")
        print(result["route"],result.get("doc"),result.get("model"))
        assert result["route"]=="answer" and result["doc"]=="C"
    else:
        with make_server("127.0.0.1",5071,fern.app,threaded=True) as server:
            print("Open http://127.0.0.1:5071/  |  Press Ctrl+C to stop.")
            Timer(.5,webbrowser.open,args=("http://127.0.0.1:5071/",)).start()
            server.serve_forever()
except KeyboardInterrupt:
    pass
except Exception as exc:
    print(exc)
    if "--check" in sys.argv:raise
    input("Press Enter to close.")
finally:
    if child is not None:
        child.terminate()
        child.wait(timeout=10)
