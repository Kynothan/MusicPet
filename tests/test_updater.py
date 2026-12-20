"""Unit tests for AutoUpdater SHA-256 verification and GitHub Release check/download flow."""

from __future__ import annotations

import hashlib
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from src.updater import AutoUpdater, compute_sha256, is_trusted_update_url, parse_sha256sums


@pytest.mark.parametrize(
    ("url", "allow_local", "expected"),
    [
        ("https://api.github.com/repos/Kynothan/MusicPet/releases/latest", False, True),
        ("https://github.com/Kynothan/MusicPet/releases/download/v1.0.13/MusicPet-Setup-1.0.13.exe", False, True),
        ("https://objects.githubusercontent.com/github-production-release-asset/123", False, True),
        ("https://release-assets.githubusercontent.com/asset/123", False, True),
        ("http://github.com/Kynothan/MusicPet/releases/download/v1.0.13/setup.exe", False, False),
        ("https://github.com.evil.example/setup.exe", False, False),
        ("file:///C:/Windows/System32/calc.exe", False, False),
        ("http://127.0.0.1:8080/release", False, False),
        ("http://127.0.0.1:8080/release", True, True),
    ],
)
def test_is_trusted_update_url(url: str, allow_local: bool, expected: bool) -> None:
    assert is_trusted_update_url(url, allow_localhost=allow_local) is expected


def test_parse_sha256sums_various_formats() -> None:
    digest = "a" * 64
    text = f"""
    # Comment line
    {digest.upper()}  *dist/installer/MusicPet-Setup-1.0.14.exe
    {"b" * 64}  other-file.zip
    """
    assert parse_sha256sums(text, "MusicPet-Setup-1.0.14.exe") == digest
    assert parse_sha256sums(text, "missing.exe") is None
    assert parse_sha256sums("short_hash  MusicPet-Setup-1.0.14.exe", "MusicPet-Setup-1.0.14.exe") is None


def test_compute_sha256(tmp_path: Path) -> None:
    payload = b"MusicPet test installer bytes"
    f = tmp_path / "sample.bin"
    f.write_bytes(payload)
    assert compute_sha256(f) == hashlib.sha256(payload).hexdigest()


def test_updater_check_and_download_verified_against_local_http(tmp_path: Path) -> None:
    installer_bytes = b"MZ-FAKE-INNO-INSTALLER-PAYLOAD-V99"
    good_hash = hashlib.sha256(installer_bytes).hexdigest()
    checksum_body = f"{good_hash}  MusicPet-Setup-9.9.9.exe\n".encode()

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_GET(self) -> None:
            assert isinstance(self.server, HTTPServer)
            host = f"http://127.0.0.1:{self.server.server_port}"
            if self.path == "/release":
                body = json.dumps(
                    {
                        "tag_name": "v9.9.9",
                        "html_url": f"{host}/html",
                        "body": "Test release",
                        "assets": [
                            {"name": "MusicPet-Setup-9.9.9.exe", "browser_download_url": f"{host}/setup.exe"},
                            {"name": "SHA256SUMS.txt", "browser_download_url": f"{host}/sums.txt"},
                        ],
                    }
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/setup.exe":
                self.send_response(200)
                self.send_header("Content-Length", str(len(installer_bytes)))
                self.end_headers()
                self.wfile.write(installer_bytes)
            elif self.path == "/sums.txt":
                self.send_response(200)
                self.send_header("Content-Length", str(len(checksum_body)))
                self.end_headers()
                self.wfile.write(checksum_body)
            else:
                self.send_response(404)
                self.end_headers()

    server = HTTPServer(("127.0.0.1", 0), _Handler)
    t_srv = threading.Thread(target=server.serve_forever, daemon=True)
    t_srv.start()
    try:
        api_url = f"http://127.0.0.1:{server.server_port}/release"
        updater = AutoUpdater(current_version="1.0.13", api_url=api_url, allow_insecure_localhost=True)
        updater.check_async(manual=True)

        deadline = time.monotonic() + 5.0
        while updater.state == "checking" and time.monotonic() < deadline:
            time.sleep(0.02)
        assert updater.state == "available"
        assert updater.available_update is not None
        assert updater.available_update.version == "9.9.9"

        assert updater.start_download() is True
        deadline = time.monotonic() + 5.0
        while updater.state in ("downloading", "verifying") and time.monotonic() < deadline:
            time.sleep(0.02)
        assert updater.state == "ready"
        assert updater.downloaded_path is not None
        assert updater.downloaded_path.exists()
        assert compute_sha256(updater.downloaded_path) == good_hash
        updater.downloaded_path.unlink(missing_ok=True)
    finally:
        server.shutdown()
        server.server_close()


def test_updater_rejects_sha256_mismatch() -> None:
    installer_bytes = b"CORRUPTED-OR-TAMPERED-INSTALLER"
    wrong_hash = "0" * 64
    checksum_body = f"{wrong_hash}  MusicPet-Setup-9.9.8.exe\n".encode()

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_GET(self) -> None:
            assert isinstance(self.server, HTTPServer)
            host = f"http://127.0.0.1:{self.server.server_port}"
            if self.path == "/release":
                body = json.dumps(
                    {
                        "tag_name": "v9.9.8",
                        "assets": [
                            {"name": "MusicPet-Setup-9.9.8.exe", "browser_download_url": f"{host}/setup.exe"},
                            {"name": "SHA256SUMS.txt", "browser_download_url": f"{host}/sums.txt"},
                        ],
                    }
                ).encode("utf-8")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/setup.exe":
                self.send_response(200)
                self.end_headers()
                self.wfile.write(installer_bytes)
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(checksum_body)

    server = HTTPServer(("127.0.0.1", 0), _Handler)
    t_srv = threading.Thread(target=server.serve_forever, daemon=True)
    t_srv.start()
    try:
        updater = AutoUpdater(
            current_version="1.0.13",
            api_url=f"http://127.0.0.1:{server.server_port}/release",
            allow_insecure_localhost=True,
        )
        updater.check_async(manual=True)
        deadline = time.monotonic() + 5.0
        while updater.state == "checking" and time.monotonic() < deadline:
            time.sleep(0.02)
        assert updater.state == "available"

        assert updater.start_download() is True
        deadline = time.monotonic() + 5.0
        while updater.state in ("downloading", "verifying") and time.monotonic() < deadline:
            time.sleep(0.02)
        assert updater.state == "error"
        assert "SHA-256" in updater.error_message
        assert updater.downloaded_path is None
    finally:
        server.shutdown()
        server.server_close()


def test_updater_fails_closed_when_checksum_missing() -> None:
    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_GET(self) -> None:
            assert isinstance(self.server, HTTPServer)
            host = f"http://127.0.0.1:{self.server.server_port}"
            if self.path == "/release":
                body = json.dumps(
                    {
                        "tag_name": "v9.9.7",
                        "assets": [
                            {"name": "MusicPet-Setup-9.9.7.exe", "browser_download_url": f"{host}/setup.exe"},
                        ],
                    }
                ).encode("utf-8")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"UNVERIFIED-BINARY")

    server = HTTPServer(("127.0.0.1", 0), _Handler)
    t_srv = threading.Thread(target=server.serve_forever, daemon=True)
    t_srv.start()
    try:
        updater = AutoUpdater(
            current_version="1.0.13",
            api_url=f"http://127.0.0.1:{server.server_port}/release",
            allow_insecure_localhost=True,
        )
        updater.check_async(manual=True)
        deadline = time.monotonic() + 5.0
        while updater.state == "checking" and time.monotonic() < deadline:
            time.sleep(0.02)
        assert updater.state == "available"

        assert updater.start_download() is True
        deadline = time.monotonic() + 5.0
        while updater.state in ("downloading", "verifying") and time.monotonic() < deadline:
            time.sleep(0.02)
        assert updater.state == "error"
        assert "SHA-256" in updater.error_message
        assert updater.downloaded_path is None
    finally:
        server.shutdown()
        server.server_close()
