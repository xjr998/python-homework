"""Windows启动入口：只监听127.0.0.1，失败保留控制台；BAT负责pause。"""
import logging
import secrets
import socket
import sys
import threading
import time
import urllib.request
import json
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def main():
    (ROOT / "logs").mkdir(exist_ok=True)
    (ROOT / "logs" / "pyexe.txt").write_text(sys.executable, encoding="utf-8")
    url = "http://127.0.0.1:8765"
    try:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 8765))
    except OSError:
        try:
            data = json.load(urllib.request.urlopen(url + "/api/health", timeout=3))
            if data.get("app") == "q17-resume":
                print("Q17 is already running. Opening browser.")
                webbrowser.open(url)
                return
        except Exception:
            pass
        print("Port 8765 is in use. Close the conflicting program, then retry.")
        raise SystemExit(1)
    import uvicorn
    from backend.main import app
    token = secrets.token_urlsafe(32)
    (ROOT / "logs" / "server.token").write_text(token, encoding="ascii")
    app.state.stop_token = token
    config = uvicorn.Config(app, host="127.0.0.1", port=8765, access_log=False, log_level="info")
    server = uvicorn.Server(config)
    app.state.server = server
    handler = logging.FileHandler(ROOT / "logs" / "app.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger("uvicorn.error").addHandler(handler)

    def open_when_ready():
        for _ in range(80):
            if server.started:
                (ROOT / "logs" / "health.txt").write_text("ok " + url, encoding="ascii")
                webbrowser.open(url)
                return
            time.sleep(0.1)

    threading.Thread(target=open_when_ready, daemon=True).start()
    print("Q17 Resume Studio: " + url)
    print("Keep this window open. Press Ctrl+C or double-click stop.bat to stop.")
    try:
        server.run()
    finally:
        (ROOT / "logs" / "server.token").unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
