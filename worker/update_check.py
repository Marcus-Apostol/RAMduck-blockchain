"""Lightweight auto-update check for RAMduck apps (Worker / ChatDuck)."""
from __future__ import annotations

import json
import threading
import urllib.request
import webbrowser
from typing import Callable, Optional, Tuple

LOCAL_VERSION = "0.9.10"
DEFAULT_BOOTSTRAP = (
    "https://raw.githubusercontent.com/Marcus-Apostol/RAMduck-blockchain/main/network.json"
)
DEFAULT_DOWNLOAD = "https://github.com/Marcus-Apostol/RAMduck-blockchain/releases"


def _parse(v: str) -> Tuple[int, ...]:
    parts = []
    for p in (v or "0").strip().lstrip("vV").split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    return tuple(parts) if parts else (0,)


def is_newer(remote: str, local: str = LOCAL_VERSION) -> bool:
    return _parse(remote) > _parse(local)


def fetch_remote_info(bootstrap_url: str = DEFAULT_BOOTSTRAP, timeout: float = 6.0) -> dict:
    req = urllib.request.Request(
        bootstrap_url,
        headers={"User-Agent": f"RAMduck-UpdateCheck/{LOCAL_VERSION}"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    if not isinstance(data, dict):
        return {}
    return data


def check_for_update(bootstrap_url: str = DEFAULT_BOOTSTRAP):
    try:
        info = fetch_remote_info(bootstrap_url)
    except Exception:
        return None
    remote = str(info.get("version") or "").strip()
    if not remote or not is_newer(remote, LOCAL_VERSION):
        return None
    return {
        "remote_version": remote,
        "local_version": LOCAL_VERSION,
        "download_url": info.get("download_url") or info.get("download_page") or DEFAULT_DOWNLOAD,
        "notes": info.get("notes") or info.get("release_notes") or "",
        "network_name": info.get("network_name") or "",
    }


def check_async(on_result, bootstrap_url: str = DEFAULT_BOOTSTRAP) -> None:
    def work():
        result = check_for_update(bootstrap_url)
        try:
            on_result(result)
        except Exception:
            pass
    threading.Thread(target=work, daemon=True).start()


def open_download_page(url: str = DEFAULT_DOWNLOAD) -> None:
    try:
        webbrowser.open(url)
    except Exception:
        pass
