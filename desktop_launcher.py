import os
import sys
import time
import socket
import threading
import webbrowser
import uvicorn

# Ensure UTF-8 output on Windows consoles to prevent cp1252 encoding errors
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def find_available_port(start_port: int = 8000) -> int:
    port = start_port
    while port < start_port + 50:
        if not is_port_in_use(port):
            return port
        port += 1
    return start_port

def open_browser(url: str):
    time.sleep(1.8)
    print(f"[*] Launching browser window: {url}")
    webbrowser.open(url)

def main():
    # If running as PyInstaller frozen exe, ensure current working directory is set correctly
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        os.chdir(exe_dir)
        sys.path.insert(0, exe_dir)

    # Import server app
    from server import app

    port = 8000
    if is_port_in_use(port):
        # Check if it's already VideoCraft Studio
        try:
            import urllib.request
            resp = urllib.request.urlopen("http://127.0.0.1:8000/api/state", timeout=1)
            if resp.status == 200:
                print(f"[!] VideoCraft Studio is already running on port {port}!")
                webbrowser.open(f"http://127.0.0.1:{port}")
                time.sleep(3)
                return
        except Exception:
            port = find_available_port(8001)

    url = f"http://127.0.0.1:{port}"

    print("=" * 62)
    print("      VideoCraft Studio -- AI Desktop Edition")
    print("=" * 62)
    print(f"\n[+] Speech-Sync AI Engine loaded successfully.")
    print(f"[+] Local server starting on: {url}")
    print(f"[+] Opening your default web browser...")
    print("\n[i] NOTE: Keep this window open while editing your videos.")
    print("    To exit the application, simply close this window or press Ctrl+C.")
    print("=" * 62 + "\n")

    threading.Thread(target=open_browser, args=(url,), daemon=True).start()

    # Start uvicorn server
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        access_log=False
    )
    server = uvicorn.Server(config)
    server.run()

if __name__ == "__main__":
    main()
