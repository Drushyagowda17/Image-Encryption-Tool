import subprocess
import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

PORT         = 5000
PROJECT_ROOT = Path(__file__).parent
FRONTEND     = (PROJECT_ROOT / "frontend" / "index.html").resolve().as_uri()
PACKAGES     = ["flask", "flask-cors", "Pillow", "numpy"]


def install():
    print("  [1/3] Installing packages:", ", ".join(PACKAGES))
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", *PACKAGES, "-q"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print("        OK")


def open_browser():
    time.sleep(1.5)
    print(f"  [3/3] Opening → {FRONTEND}")
    webbrowser.open(FRONTEND)


def start_server():
    print(f"  [2/3] Starting server on http://localhost:{PORT}")
    os.chdir(PROJECT_ROOT)
    from server import app
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)


if __name__ == "__main__":
    install()
    threading.Thread(target=open_browser, daemon=True).start()

    print()
    print(f"  API  →  http://localhost:{PORT}/api/health")
    print(f"  UI   →  {FRONTEND}")
    print()
    print("  Ctrl+C to quit")
    print()

    try:
        start_server()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        sys.exit(0)
