"""Polite HTTP client: identifies itself, obeys robots.txt (incl. * and $ wildcards) and rate-limits itself.

It never rotates IPs / user agents, never solves captchas and stops on 403/429 instead of retrying harder.
"""
from __future__ import annotations

import asyncio
import re
import time
from urllib.parse import urlsplit

import httpx

from app.config import get_settings
from app.integrations.base import SourceError


class Robots:
    def __init__(self, text: str, agent: str = "qonysbot"):
        groups: dict[str, list[tuple[bool, str]]] = {}
        cur: list[str] = []
        seen_rule = False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            k, v = (p.strip() for p in line.split(":", 1))
            k = k.lower()
            if k == "user-agent":
                if seen_rule:
                    cur, seen_rule = [], False
                cur.append(v.lower())
                groups.setdefault(v.lower(), [])
            elif k in ("allow", "disallow"):
                seen_rule = True
                for a in cur:
                    groups[a].append((k == "allow", v))
        rules = groups.get(agent) or groups.get("*") or []
        self.rules = [(allow, self._rx(p)) for allow, p in rules if p]
        self.sizes = [len(p) for _, p in rules if p]

    @staticmethod
    def _rx(pattern: str) -> re.Pattern:
        end = pattern.endswith("$")
        body = re.escape(pattern.rstrip("$")).replace(r"\*", ".*")
        return re.compile("^" + body + ("$" if end else ""))

    def allowed(self, path: str) -> bool:
        best_len, verdict = -1, True
        for (allow, rx), size in zip(self.rules, self.sizes):
            if rx.match(path) and (size > best_len or (size == best_len and allow)):
                best_len, verdict = size, allow
        return verdict


class PoliteClient:
    def __init__(self, base: str, delay_s: float = 1.5, timeout: float = 30):
        s = get_settings()
        self.base, self.delay, self._last = base.rstrip("/"), delay_s, 0.0
        self._robots: Robots | None = None
        self.client = httpx.AsyncClient(headers={"User-Agent": s.user_agent, "Accept-Language": "ru"},
                                        timeout=timeout, follow_redirects=True)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await self.client.aclose()

    async def _load_robots(self) -> Robots:
        if self._robots is None:
            try:
                r = await self.client.get(f"{self.base}/robots.txt")
                self._robots = Robots(r.text if r.status_code == 200 else "")
            except httpx.HTTPError as e:
                raise SourceError(f"robots.txt unreachable: {e}") from e
        return self._robots

    async def get(self, url: str, allow_404: bool = False) -> httpx.Response | None:
        robots = await self._load_robots()
        parts = urlsplit(url)
        path = parts.path + (f"?{parts.query}" if parts.query else "")
        if not robots.allowed(path):
            raise SourceError(f"robots.txt disallows {path}")
        wait = self.delay - (time.monotonic() - self._last)
        if wait > 0:
            await asyncio.sleep(wait)
        self._last = time.monotonic()
        try:
            r = await self.client.get(url)
        except httpx.HTTPError as e:
            raise SourceError(f"request failed: {e}") from e
        if r.status_code in (404, 410) and allow_404:
            return None
        if r.status_code in (403, 429, 503):      # blocked / throttled: back off, do not push harder
            raise SourceError(f"source answered HTTP {r.status_code}; stopping this run")
        if r.status_code >= 400:
            raise SourceError(f"HTTP {r.status_code} for {url}")
        return r
