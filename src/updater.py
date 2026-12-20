"""Non-blocking GitHub Releases auto-updater with SHA-256 verification and Inno Setup handoff."""

from __future__ import annotations

import hashlib
import json
import ssl
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import FrozenSet, Optional

from .logging_setup import get_logger
from .version import APP_NAME, APP_VERSION, GITHUB_REPO, is_newer_version

logger = get_logger("updater")

TRUSTED_UPDATE_HOSTS: FrozenSet[str] = frozenset(
    {
        "github.com",
        "api.github.com",
        "objects.githubusercontent.com",
        "release-assets.githubusercontent.com",
    }
)


def is_trusted_update_url(url: str, *, allow_localhost: bool = False) -> bool:
    """Validate that an update URL uses HTTPS on an official GitHub release host."""
    if not url:
        return False
    try:
        parsed = urllib.parse.urlparse(url.strip())
    except ValueError:
        return False
    host = (parsed.hostname or "").lower()
    if not host:
        return False
    if allow_localhost and parsed.scheme in ("http", "https") and host in ("127.0.0.1", "localhost"):
        return True
    return parsed.scheme == "https" and host in TRUSTED_UPDATE_HOSTS


@dataclass
class UpdateInfo:
    """Metadata describing an available GitHub Release update."""

    version: str
    tag_name: str
    download_url: str
    asset_name: str
    checksum_url: str = ""
    release_url: str = ""
    notes: str = ""


def parse_sha256sums(text: str, filename: str) -> Optional[str]:
    """Extract expected lowercase SHA-256 hex digest for `filename` from a SHA256SUMS.txt body."""
    target = filename.strip().lower()
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        digest = parts[0].strip().lower()
        name = parts[-1].strip().lstrip("*").replace("\\", "/").split("/")[-1].lower()
        if name == target and len(digest) == 64:
            return digest
    return None


def compute_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with file_path.open("rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


class AutoUpdater:
    """Checks GitHub Releases in a background thread, downloads & verifies the installer, and launches it."""

    def __init__(
        self,
        current_version: str = APP_VERSION,
        repo: str = GITHUB_REPO,
        api_url: Optional[str] = None,
        *,
        allow_insecure_localhost: bool = False,
    ) -> None:
        self.current_version = current_version
        self.repo = repo
        self.api_url = api_url or f"https://api.github.com/repos/{repo}/releases/latest"
        self._allow_localhost = bool(allow_insecure_localhost)

        self._lock = threading.Lock()
        # state: "idle" | "checking" | "up_to_date" | "available" | "downloading" | "verifying" | "ready" | "error"
        self._state: str = "idle"
        self._available: Optional[UpdateInfo] = None
        self._progress: float = 0.0
        self._error: str = ""
        self._downloaded_path: Optional[Path] = None
        self._pending_notice: Optional[tuple[str, str]] = None  # (kind, detail)
        self._last_check_manual: bool = False

    @property
    def state(self) -> str:
        with self._lock:
            return self._state

    @property
    def available_update(self) -> Optional[UpdateInfo]:
        with self._lock:
            return self._available

    @property
    def progress(self) -> float:
        with self._lock:
            return self._progress

    @property
    def error_message(self) -> str:
        with self._lock:
            return self._error

    @property
    def downloaded_path(self) -> Optional[Path]:
        with self._lock:
            return self._downloaded_path

    def pop_notice(self) -> Optional[tuple[str, str]]:
        """Consume a one-shot UI notification event produced by background threads."""
        with self._lock:
            notice = self._pending_notice
            self._pending_notice = None
            return notice

    def _make_request(self, url: str, accept: str = "application/vnd.github+json") -> urllib.request.Request:
        return urllib.request.Request(
            url,
            headers={
                "User-Agent": f"{APP_NAME}/{self.current_version}",
                "Accept": accept,
            },
        )

    def _ssl_context(self) -> Optional[ssl.SSLContext]:
        try:
            return ssl.create_default_context()
        except Exception:
            return None

    def check_async(self, manual: bool = False) -> None:
        with self._lock:
            if self._state in ("checking", "downloading", "verifying"):
                return
            self._state = "checking"
            self._error = ""
            self._last_check_manual = manual

        t_worker = threading.Thread(target=self._check_worker, args=(manual,), daemon=True)
        t_worker.start()

    def _check_worker(self, manual: bool) -> None:
        try:
            if not is_trusted_update_url(self.api_url, allow_localhost=self._allow_localhost):
                raise ValueError(f"Untrusted update API URL: {self.api_url}")
            req = self._make_request(self.api_url)
            ctx = self._ssl_context()
            with urllib.request.urlopen(req, timeout=8.0, context=ctx) as resp:
                if not is_trusted_update_url(resp.geturl(), allow_localhost=self._allow_localhost):
                    raise ValueError(f"Untrusted redirect target: {resp.geturl()}")
                data = json.loads(resp.read().decode("utf-8"))

            tag = str(data.get("tag_name") or "").strip()
            version = tag.lstrip("vV")
            release_url = str(data.get("html_url") or f"https://github.com/{self.repo}/releases")
            notes = str(data.get("body") or "")
            assets = data.get("assets") or []

            installer_asset = None
            checksum_url = ""
            for a in assets:
                name = str(a.get("name") or "")
                dl = str(a.get("browser_download_url") or "")
                low = name.lower()
                if low == "sha256sums.txt":
                    checksum_url = dl
                elif (low.endswith(".exe") and "setup" in low) or (installer_asset is None and low.endswith(".exe")):
                    installer_asset = (name, dl)

            if tag and is_newer_version(version, self.current_version):
                info = UpdateInfo(
                    version=version,
                    tag_name=tag,
                    download_url=installer_asset[1] if installer_asset else "",
                    asset_name=installer_asset[0] if installer_asset else "",
                    checksum_url=checksum_url,
                    release_url=release_url,
                    notes=notes,
                )
                with self._lock:
                    self._available = info
                    self._state = "available"
                    self._pending_notice = ("available", info.version)
            else:
                with self._lock:
                    self._available = None
                    self._state = "up_to_date"
                    if manual:
                        self._pending_notice = ("up_to_date", self.current_version)

        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                # No GitHub Release published yet
                with self._lock:
                    self._state = "up_to_date"
                    if manual:
                        self._pending_notice = ("up_to_date", self.current_version)
                return
            with self._lock:
                self._state = "error"
                self._error = f"HTTP {exc.code}"
                if manual:
                    self._pending_notice = ("error", self._error)
        except Exception as exc:
            with self._lock:
                self._state = "error"
                self._error = str(exc)
                if manual:
                    self._pending_notice = ("error", self._error)

    def start_download(self) -> bool:
        """Download and verify the available update installer in a background thread."""
        with self._lock:
            if self._state in ("downloading", "verifying"):
                return False
            info = self._available
            if info is None or not info.download_url:
                return False
            self._state = "downloading"
            self._progress = 0.0
            self._error = ""
            self._downloaded_path = None

        t_worker = threading.Thread(target=self._download_worker, args=(info,), daemon=True)
        t_worker.start()
        return True

    def _download_worker(self, info: UpdateInfo) -> None:
        update_dir = Path(tempfile.gettempdir()) / f"{APP_NAME}-Update"
        update_dir.mkdir(parents=True, exist_ok=True)
        safe_name = Path(info.asset_name or f"{APP_NAME}-Setup-{info.version}.exe").name
        part_path = update_dir / f"{safe_name}.part"
        final_path = update_dir / safe_name

        try:
            if not is_trusted_update_url(info.download_url, allow_localhost=self._allow_localhost):
                raise ValueError("Untrusted installer download URL")
            if not info.checksum_url:
                raise ValueError("Missing SHA-256 checksum asset (SHA256SUMS.txt)")
            if not is_trusted_update_url(info.checksum_url, allow_localhost=self._allow_localhost):
                raise ValueError("Untrusted SHA-256 checksum URL")

            ctx = self._ssl_context()
            req = self._make_request(info.download_url, accept="application/octet-stream")
            with urllib.request.urlopen(req, timeout=30.0, context=ctx) as resp:
                if not is_trusted_update_url(resp.geturl(), allow_localhost=self._allow_localhost):
                    raise ValueError("Untrusted installer redirect target")
                total_hdr = resp.headers.get("Content-Length")
                total_bytes = int(total_hdr) if total_hdr and total_hdr.isdigit() else 0
                downloaded = 0

                with part_path.open("wb") as out_f:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        out_f.write(chunk)
                        downloaded += len(chunk)
                        if total_bytes > 0:
                            with self._lock:
                                self._progress = min(0.99, downloaded / float(total_bytes))

            # Mandatory SHA-256 integrity verification (fail-closed)
            with self._lock:
                self._state = "verifying"
            c_req = self._make_request(info.checksum_url, accept="text/plain")
            with urllib.request.urlopen(c_req, timeout=10.0, context=ctx) as c_resp:
                if not is_trusted_update_url(c_resp.geturl(), allow_localhost=self._allow_localhost):
                    raise ValueError("Untrusted checksum redirect target")
                sums_text = c_resp.read().decode("utf-8", errors="replace")
            expected = parse_sha256sums(sums_text, safe_name)
            if not expected:
                logger.warning("SHA-256 entry missing for %s in SHA256SUMS.txt", safe_name)
                try:
                    part_path.unlink(missing_ok=True)
                except OSError:
                    logger.debug("Failed to remove unverified temp installer %s", part_path, exc_info=True)
                with self._lock:
                    self._state = "error"
                    self._error = "Missing SHA-256 entry for installer"
                    self._pending_notice = ("error", self._error)
                return

            actual = compute_sha256(part_path)
            if actual != expected:
                logger.warning(
                    "Installer SHA-256 mismatch for %s (expected=%s, actual=%s)", safe_name, expected, actual
                )
                try:
                    part_path.unlink(missing_ok=True)
                except OSError:
                    logger.debug("Failed to remove mismatched temp installer %s", part_path, exc_info=True)
                with self._lock:
                    self._state = "error"
                    self._error = "SHA-256 mismatch"
                    self._pending_notice = ("error", self._error)
                return

            if final_path.exists():
                try:
                    final_path.unlink()
                except OSError:
                    logger.debug("Could not unlink previous installer %s before replace", final_path, exc_info=True)
            part_path.replace(final_path)

            with self._lock:
                self._progress = 1.0
                self._downloaded_path = final_path
                self._state = "ready"
                self._pending_notice = ("ready", info.version)

        except Exception as exc:
            logger.warning("Update download failed: %s", exc, exc_info=True)
            try:
                part_path.unlink(missing_ok=True)
            except OSError:
                logger.debug("Failed to clean up partial update %s", part_path, exc_info=True)
            with self._lock:
                self._state = "error"
                self._error = str(exc)
                self._pending_notice = ("error", self._error)

    def open_release_page(self) -> None:
        info = self.available_update
        url = info.release_url if info and info.release_url else f"https://github.com/{self.repo}/releases"
        try:
            webbrowser.open(url)
        except Exception:
            logger.warning("Failed to open release URL %s", url, exc_info=True)

    def launch_installer(self) -> bool:
        """Spawn the downloaded Inno Setup installer in silent auto-update mode."""
        path = self.downloaded_path
        if path is None or not path.exists() or path.suffix.lower() != ".exe":
            return False
        cmd = [
            str(path),
            "/VERYSILENT",
            "/SP-",
            "/CLOSEAPPLICATIONS",
            "/RESTARTAPPLICATIONS",
            "/NORESTART",
            "/AUTOUPDATE",
        ]
        try:
            kwargs: dict = {"close_fds": True}
            if sys.platform == "win32":
                DETACHED_PROCESS = 0x00000008
                CREATE_NEW_PROCESS_GROUP = 0x00000200
                kwargs["creationflags"] = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
            subprocess.Popen(cmd, **kwargs)
            return True
        except Exception as exc:
            with self._lock:
                self._state = "error"
                self._error = str(exc)
            return False
