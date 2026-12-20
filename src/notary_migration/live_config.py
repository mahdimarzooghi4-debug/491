"""Strict local configuration for authorized, manual-login Edge operation.

Selectors are site-specific: no selector in this module is asserted to match
the government system. Credentials, cookies and login automation are forbidden.
"""
import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from .adapter import Selectors
from .grid_adapter import GridSelectors


@dataclass(frozen=True)
class LiveConfig:
    allowed_origin: str
    selectors: Selectors | GridSelectors
    page_marker: str
    next_page: str
    challenge: str
    loading_indicator: str
    max_pages: int
    delay_seconds: float
    adapter_mode: str = "separate_roles"

    @classmethod
    def from_file(cls, path: str | Path) -> "LiveConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise TypeError("Config must be a JSON object")
        required = {
            "allowed_origin", "selectors", "page_marker", "next_page",
            "challenge", "loading_indicator", "max_pages", "delay_seconds",
        }
        if set(data) not in (required, required | {"adapter_mode"}):
            raise ValueError("Config keys are missing or unexpected")
        mode = data.get("adapter_mode", "separate_roles")
        if mode not in ("separate_roles", "combined_grid"):
            raise ValueError("adapter_mode must be separate_roles or combined_grid")
        if not isinstance(data["selectors"], dict):
            raise TypeError("selectors must be an object")
        if mode == "combined_grid":
            selectors = GridSelectors(**data["selectors"])
        else:
            selectors = Selectors(**data["selectors"])
        selectors.validate()
        origin = data["allowed_origin"]
        if not isinstance(origin, str):
            raise TypeError("allowed_origin must be a string")
        parsed = urlparse(origin)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in ("", "/")
            or parsed.params or parsed.query or parsed.fragment
            or parsed.hostname in {"localhost", "127.0.0.1"}
        ):
            raise ValueError("allowed_origin must be a plain external HTTPS origin")
        for key in ("page_marker", "next_page", "challenge", "loading_indicator"):
            if not isinstance(data[key], str) or not data[key].strip():
                raise ValueError(f"{key} must be a non-empty selector")
        limit = data["max_pages"]
        delay = data["delay_seconds"]
        if type(limit) is not int or not 1 <= limit <= 10000:
            raise ValueError("max_pages must be between 1 and 10000")
        if type(delay) not in (int, float) or not 1 <= delay <= 60:
            raise ValueError("delay_seconds must be between 1 and 60")
        return cls(
            allowed_origin=origin.rstrip("/"),
            selectors=selectors,
            page_marker=data["page_marker"],
            next_page=data["next_page"],
            challenge=data["challenge"],
            loading_indicator=data["loading_indicator"],
            max_pages=limit,
            delay_seconds=float(delay),
            adapter_mode=mode,
        )

    def assert_page_allowed(self, url: str) -> None:
        parsed = urlparse(url)
        if (
            parsed.scheme != "https"
            or not parsed.netloc
            or f"{parsed.scheme}://{parsed.netloc}" != self.allowed_origin
        ):
            raise RuntimeError("Browser left configured authorized HTTPS origin")
