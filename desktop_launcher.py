import os
import sys
import time
import socket
import threading
import uvicorn
import webview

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

def run_server(server):
    try:
        server.run()
    except Exception as e:
        print("Server error:", e)

def main():
    # If running as PyInstaller frozen exe, ensure current working directory is set correctly
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        os.chdir(exe_dir)
        sys.path.insert(0, exe_dir)

    # Import FastAPI server app
    from server import app

    port = 8000
    if is_port_in_use(port):
        port = find_available_port(8001)

    url = f"http://127.0.0.1:{port}"

    # Configure uvicorn
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="critical",
        access_log=False
    )
    server = uvicorn.Server(config)

    # Run uvicorn in a daemon background thread
    server_thread = threading.Thread(target=run_server, args=(server,), daemon=True)
    server_thread.start()

    # Wait for server to bind port
    for _ in range(50):
        if is_port_in_use(port):
            break
        time.sleep(0.08)

    # Locate application icon
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app_icon.ico')
    if getattr(sys, 'frozen', False):
        if hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, 'app_icon.ico')
        else:
            icon_path = os.path.join(os.path.dirname(sys.executable), 'app_icon.ico')

    has_icon = os.path.exists(icon_path)

    # Launch native desktop application window
    try:
        window = webview.create_window(
            title='VideoCraft Studio — AI Speech-Synced Video Editor',
            url=url,
            width=1320,
            height=850,
            min_size=(960, 620),
            resizable=True,
            text_select=True
        )
        webview.start(icon=icon_path if has_icon else None, debug=False)
    except Exception as e:
        # Fallback to browser if webview fails
        import webbrowser
        webbrowser.open(url)
        while not server.should_exit:
            time.sleep(1)

    # Clean shutdown when window is closed
    server.should_exit = True
    sys.exit(0)

if __name__ == "__main__":
    main()
