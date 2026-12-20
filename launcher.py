"""Windows setup and startup. Only setup may build a missing or outdated model."""

from importlib import import_module
from importlib.metadata import version
from http.client import HTTPConnection, HTTPException
from pathlib import Path
import socket
import sys
from threading import Thread
from time import sleep
import webbrowser

ROOT = Path(__file__).resolve().parent


def check_installation():
    if (sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix
            or Path(sys.prefix).resolve() != (ROOT / ".venv").resolve()):
        raise RuntimeError("Use the project's Python 3.12 environment. Run setup.bat.")

    for name in ("app.py", "assets/style.css", "assets/car.svg", "assets/logo.svg",
                 ".streamlit/config.toml", "car_data.py", "history.py", "predict.py", "rules.py"):
        if not (ROOT / name).is_file():
            raise FileNotFoundError(f"Restore {name} from your CarWise project.")

    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.partition("#")[0].strip()
        if line:
            package, required = line.split("==")
            if version(package) != required:
                raise RuntimeError(f"CarWise needs {line}. Run setup.bat.")
            import_module("sklearn" if package == "scikit-learn" else package)
    import_module("history")  # Also checks the built-in SQLite module.


def check_model(cars, *, setup):
    from predict import load_model

    try:
        bundle = load_model(cars)
    except (FileNotFoundError, ValueError) as error:
        if not setup:
            raise
        print(error)
        print("Training the local model now...")
        from train import main as train
        train()
        bundle = load_model(cars)
    print(f"Ready: {len(cars):,} listings. Model {bundle['metadata']['model_version']}")


def setup_project():
    from car_data import load_data
    from history import database

    check_model(load_data(), setup=True)
    with database() as db:
        count = len(db.execute("PRAGMA table_info(predictions)").fetchall())
        print(f"SQLite history ready ({count} columns).")


def available_port():
    for port in range(8501, 8601):
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise OSError("Local ports 8501 to 8600 are busy. Close an unused server and retry.")


def open_when_ready(port):
    """Open the default browser only after the local server responds."""
    url = f"http://127.0.0.1:{port}"
    for _ in range(120):
        connection = HTTPConnection("127.0.0.1", port, timeout=1)
        try:
            connection.request("GET", "/_stcore/health")
            if connection.getresponse().status == 200:
                if not webbrowser.open(url):
                    print(f"Open this link in your browser: {url}")
                return
        except (OSError, HTTPException):
            pass
        finally:
            connection.close()
        sleep(0.25)
    print(f"Startup took longer than expected. Check the messages above and try {url}.")


def run_app():
    from streamlit.web import cli
    from car_data import load_data

    try:
        check_model(load_data(), setup=False)
    except (OSError, ValueError) as error:
        # History can still open, and search works without a model.
        print(f"Limited mode: {error} Restore cars.csv if needed, then run setup.bat.")

    port = available_port()
    if port != 8501:
        print(f"Port 8501 is busy. Using {port}.")
    print(f"CarWise AI: http://127.0.0.1:{port}")
    print("Keep this window open. Press Ctrl+C here to stop the app.")
    Thread(target=open_when_ready, args=(port,), daemon=True).start()
    # Run in this process so the app reuses the already checked pipeline.
    cli.main(args=["run", "app.py", "--server.address=127.0.0.1", f"--server.port={port}",
                   "--browser.serverAddress=127.0.0.1", "--server.headless=true",
                   "--server.fileWatcherType=none"])


if __name__ == "__main__":
    try:
        check_installation()
        if sys.argv[1:] == ["setup"]:
            setup_project()
        elif sys.argv[1:] == ["run"]:
            run_app()
        else:
            raise SystemExit("Use setup.bat or run.bat.")
    except Exception as error:
        raise SystemExit(f"CarWise could not continue. {error}") from error
