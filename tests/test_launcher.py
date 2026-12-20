"""Phase 7 startup checks. Never open a browser or touch the user's history."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import launcher
from car_data import load_data
from predict import load_model
from train import save_model, train_model


class LauncherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cars = load_data()
        cls.bundle = train_model(cls.cars)

    def setUp(self):
        temp = TemporaryDirectory(prefix="CarWise test ")
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "car_model.joblib"
        self.enterContext(redirect_stdout(StringIO()))
        # Redirect both reading and training to a disposable model.
        self.enterContext(patch("predict.load_model", side_effect=lambda cars: load_model(cars, self.path)))
        self.train = self.enterContext(patch("train.main", side_effect=lambda: save_model(self.bundle, self.path)))

    def test_setup_creates_once_then_reuses(self):
        launcher.check_model(self.cars, setup=True)
        before = self.path.stat().st_mtime_ns
        launcher.check_model(self.cars, setup=True)
        launcher.check_model(self.cars, setup=False)
        self.train.assert_called_once()
        self.assertEqual(before, self.path.stat().st_mtime_ns)

    def test_corrupt_and_incompatible_models_need_explicit_setup(self):
        self.path.write_bytes(b"broken")
        with self.assertRaises(ValueError):
            launcher.check_model(self.cars, setup=False)
        self.assertEqual(self.path.read_bytes(), b"broken")
        launcher.check_model(self.cars, setup=True)
        bad_metadata = dict(self.bundle["metadata"], counts={"test": len(self.bundle["test_results"])})
        save_model(dict(self.bundle, metadata=bad_metadata), self.path)
        launcher.check_model(self.cars, setup=True)
        self.assertEqual(self.train.call_count, 2)
        load_model(self.cars, self.path)

    def test_startup_keeps_history_available_without_model(self):
        self.enterContext(patch("launcher.Thread"))
        with patch("streamlit.web.cli.main") as streamlit, patch("launcher.available_port", return_value=8502):
            launcher.run_app()
        self.train.assert_not_called()
        self.assertFalse(self.path.exists())
        args = streamlit.call_args.kwargs["args"]
        self.assertIn("--server.address=127.0.0.1", args)
        self.assertIn("--server.port=8502", args)

    def test_browser_waits_for_healthy_server(self):
        with patch("launcher.HTTPConnection") as connect, patch("launcher.webbrowser.open") as browser:
            server = connect.return_value
            server.request.side_effect = [ConnectionRefusedError(), None]
            server.getresponse.return_value.status = 200
            launcher.open_when_ready(8502)
            self.assertEqual(server.request.call_count, 2)
            browser.assert_called_once_with("http://127.0.0.1:8502")

    def test_busy_port_is_skipped_and_exhaustion_reported(self):
        with patch("launcher.socket.socket") as factory:
            bind = factory.return_value.__enter__.return_value.bind
            bind.side_effect = [OSError("busy"), None]
            self.assertEqual(launcher.available_port(), 8502)
            bind.side_effect = OSError("busy")
            with self.assertRaisesRegex(OSError, "ports"):
                launcher.available_port()
