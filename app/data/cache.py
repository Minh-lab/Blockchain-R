from __future__ import annotations

import json
import os
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_TTL_SECONDS = 1800


@dataclass(frozen=True)
class CacheEntry:
    data: Any
    updated_at: str
    is_stale: bool


class LocalFileCache:
    """Bộ đệm tệp cục bộ theo TTL (mặc định 1.800 giây) để tránh lỗi HTTP 429."""

    def __init__(self, cache_dir: Path | str | None = None, ttl_seconds: int | None = None):
        env_dir = os.getenv("BLOCKCHAIN_R_CACHE_DIR")
        default_dir = Path(tempfile.gettempdir()) / "blockchain-r-cache"
        self.cache_dir = Path(cache_dir or env_dir or default_dir)
        env_ttl = os.getenv("BLOCKCHAIN_R_CACHE_TTL")
        self.ttl_seconds = (
            ttl_seconds
            if ttl_seconds is not None
            else (int(env_ttl) if env_ttl and env_ttl.isdigit() else DEFAULT_TTL_SECONDS)
        )

    def _path(self, key: str) -> Path:
        safe_key = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in key)
        return self.cache_dir / f"{safe_key}.json"

    def get(self, key: str, *, allow_stale: bool = False) -> CacheEntry | None:
        path = self._path(key)
        if not path.is_file():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            cached_ts = float(payload["timestamp"])
            updated_at = str(payload["updated_at"])
            data = payload["data"]
        except (OSError, ValueError, KeyError, TypeError):
            return None

        age = time.time() - cached_ts
        is_stale = age > self.ttl_seconds
        if is_stale and not allow_stale:
            return None
        return CacheEntry(data=data, updated_at=updated_at, is_stale=is_stale)

    def set(self, key: str, data: Any) -> str:
        updated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        payload = {
            "timestamp": time.time(),
            "updated_at": updated_at,
            "data": data,
        }
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            target = self._path(key)
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            tmp.replace(target)
        except OSError:
            pass
        return updated_at
