"""Starts the Zinstreppe demo: migrate, seed, run the server and open the browser.

Run inside the project's venv (the launchers in 04_executables/ take care of that).
For development with auto-reload use `python manage.py runserver` instead.
"""
import json
import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

HOST = "127.0.0.1"
PORTS = list(range(8000, 8020))  # 5000 is avoided: macOS AirPlay uses it


def is_our_app(port):
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/healthz", timeout=1) as response:
            return json.load(response).get("app") == "zinstreppe"
    except (OSError, ValueError):
        return False


def is_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((HOST, port))
            return True
        except OSError:
            return False


def open_browser_when_ready(port):
    for _ in range(60):
        if is_our_app(port):
            webbrowser.open(f"http://{HOST}:{port}/")
            return
        time.sleep(0.5)
    print("Server did not answer within 30 s; open the address above manually.")


def main():
    for port in PORTS:
        if is_our_app(port):
            print(f"Zinstreppe is already running at http://{HOST}:{port}/ - opening the browser.")
            webbrowser.open(f"http://{HOST}:{port}/")
            return

    import django
    from django.core.management import call_command

    django.setup()
    call_command("migrate", interactive=False, verbosity=0)
    call_command("seed")
    call_command("load_products")  # product snapshot from 03_input/products/ (skipped if unchanged)
    call_command("purge_bank_data")  # bank transactions older than 24 h
    call_command("compile_translations", verbosity=0)  # German texts: locale_src/de.py → locale/

    port = next((p for p in PORTS if is_free(p)), None)
    if port is None:
        sys.exit(f"No free port between {PORTS[0]} and {PORTS[-1]}.")

    print(f"\nZinstreppe runs at http://{HOST}:{port}/  (stop with Ctrl+C or close this window)\n")
    threading.Thread(target=open_browser_when_ready, args=(port,), daemon=True).start()
    try:
        # No auto-reloader: it would run this whole script twice.
        call_command("runserver", f"{HOST}:{port}", use_reloader=False)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
