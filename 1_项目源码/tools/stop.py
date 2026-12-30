import sys
import urllib.parse
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent.parent
try:
    token = (root / "logs" / "server.token").read_text(encoding="ascii").strip()
    request = urllib.request.Request("http://127.0.0.1:8765/api/stop",
        data=urllib.parse.urlencode({"token": token}).encode("ascii"), method="POST")
    with urllib.request.urlopen(request, timeout=5) as response:
        print("Q17 server is stopping.")
except FileNotFoundError:
    print("No running Q17 server token found. You can close its console manually.")
except Exception:
    print("Could not stop Q17. Press Ctrl+C in its server console.")
    sys.exit(1)
