"""Simulated pre-flight compatibility check run before joining a visit."""
from __future__ import annotations

from dataclasses import dataclass

SUPPORTED_BROWSERS = {"chrome": 110, "edge": 110, "firefox": 115, "safari": 16}
UNSUPPORTED_BROWSERS = {"internet explorer", "opera"}
MIN_OS_VERSION = {"ios": 15, "android": 10}


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def browser_problem(browser: str | None, version: int | None) -> str | None:
    if browser in UNSUPPORTED_BROWSERS:
        return f"{browser.title()} is not supported. Use Chrome 110+, Edge 110+, Firefox 115+ or Safari 16+."
    if browser in SUPPORTED_BROWSERS and version is not None and version < SUPPORTED_BROWSERS[browser]:
        return f"{browser.title()} {version} is too old; version {SUPPORTED_BROWSERS[browser]}+ is required."
    return None


def os_problem(device: str | None, os_version: int | None) -> str | None:
    if device in MIN_OS_VERSION and os_version is not None and os_version < MIN_OS_VERSION[device]:
        name = "iOS" if device == "ios" else "Android"
        return f"{name} {os_version} is not supported; {name} {MIN_OS_VERSION[device]}+ is required."
    return None


def run_preflight(device: str | None, browser: str | None, browser_version: int | None, os_version: int | None,
                  speed_mbps: float | None, completed: list[str], min_speed: float = 1.5) -> list[CheckResult]:
    results = []
    if speed_mbps is not None:
        results.append(CheckResult("network", speed_mbps >= min_speed, f"{speed_mbps} Mbps (minimum {min_speed})"))
    else:
        results.append(CheckResult("network", "network" in completed, "confirmed by user" if "network" in completed else "not checked"))
    problem = browser_problem(browser, browser_version) if device == "desktop" else os_problem(device, os_version)
    results.append(CheckResult("compatibility", problem is None, problem or "supported"))
    for perm in ("camera", "microphone"):
        ok = perm in completed
        results.append(CheckResult(perm, ok, "permission granted" if ok else "permission not confirmed"))
    return results
