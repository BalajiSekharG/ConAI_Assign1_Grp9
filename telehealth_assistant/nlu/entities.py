"""Rule-based entity/slot extraction for the telehealth setup domain."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .preprocess import normalize

VISIT_CODE_RE = re.compile(r"\bth[\s\-_]?(\d{4})\b")
BAD_CODE_RE = re.compile(r"\bth[\s\-_]?(\d{1,3}|\d{5,})\b")
BARE_CODE_RE = re.compile(r"^\D*(\d{4})\D*$")
SPEED_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:mbps|mb/s|mbit/s|megabits?)")
OS_VERSION_RE = re.compile(r"\b(ios|android)\s*(?:version\s*)?(\d{1,2})\b")
BROWSER_VERSION_RE = re.compile(r"\b(chrome|edge|firefox|safari)\s*(?:version\s*)?(\d{2,3})\b")

DEVICE_KEYWORDS = {
    "ios": ["iphone", "ipad", "ios", "apple phone"],
    "android": ["android", "samsung", "galaxy", "pixel", "oneplus", "xiaomi", "redmi"],
    "desktop": ["laptop", "desktop", "computer", "pc", "macbook", "mac", "windows", "chromebook", "browser"],
}
BROWSER_KEYWORDS = {
    "chrome": ["chrome"], "edge": ["edge"], "firefox": ["firefox"], "safari": ["safari"],
    "internet explorer": ["internet explorer", "ie11", "ie 11"], "opera": ["opera"],
}
STEP_KEYWORDS = {
    "network": ["internet is", "internet connection", "my internet", "wifi", "wi-fi", "connection", "speed test", "speedtest", "network", "mbps", "bandwidth"],
    "app": ["installed", "install", "the app", "app is", "downloaded", "opened chrome", "opened edge", "opened firefox",
            "opened safari", "supported browser", "browser is", "updated my browser"],
    "camera": ["camera", "webcam", "cam ", "video permission", "see myself"],
    "microphone": ["microphone", "mic", "mike", "cannot hear me", "can not hear me", "not hear me"],
    "av_test": ["audio test", "video test", "device test", "test my device", "audio/video test", "audio and video test",
                "test call", "test tone", "the test"],
    "consent": ["consent", "agreement", "i agree", "form"],
    "location": ["quiet", "private room", "private place", "well-lit", "well lit"],
}
NEGATION_CUES = ("not ", "no ", "n't ", "instead of ", "rather than ")


@dataclass
class Entities:
    visit_code: str | None = None
    invalid_visit_code: str | None = None
    device_type: str | None = None
    negated_device_types: list[str] = field(default_factory=list)
    browser: str | None = None
    browser_version: int | None = None
    os_version: int | None = None
    speed_mbps: float | None = None
    steps: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v not in (None, [], "")}


def _find_keyword(text: str, keywords: list[str]) -> int:
    best = -1
    for kw in keywords:
        m = re.search(r"(?<![a-z])" + re.escape(kw.strip()) + r"(?![a-z])", text)
        if m and (best == -1 or m.start() < best):
            best = m.start()
    return best


def _is_negated(text: str, pos: int) -> bool:
    window = text[max(0, pos - 14):pos]
    return any(cue in window for cue in NEGATION_CUES) or window.rstrip().endswith("not")


class EntityExtractor:
    def extract(self, text: str, expected_slot: str | None = None) -> Entities:
        t = normalize(text)
        ents = Entities()

        m = VISIT_CODE_RE.search(t)
        if m:
            ents.visit_code = f"TH-{m.group(1)}"
        else:
            bad = BAD_CODE_RE.search(t)
            if bad:
                ents.invalid_visit_code = bad.group(0).upper()
            elif expected_slot == "visit_code":
                bare = BARE_CODE_RE.match(t)
                if bare:
                    ents.visit_code = f"TH-{bare.group(1)}"
                elif re.fullmatch(r"[a-z]{0,3}[\s\-]?\d{1,8}", t):
                    ents.invalid_visit_code = t.upper()

        positive, negated = [], []
        for device, kws in DEVICE_KEYWORDS.items():
            pos = _find_keyword(t, kws)
            if pos >= 0:
                (negated if _is_negated(t, pos) else positive).append((pos, device))
        if positive:
            ents.device_type = sorted(positive)[0][1]
        ents.negated_device_types = [d for _, d in negated]

        for browser, kws in BROWSER_KEYWORDS.items():
            pos = _find_keyword(t, kws)
            if pos >= 0 and not _is_negated(t, pos):
                ents.browser = browser
                break
        if ents.browser and not ents.device_type and ents.browser != "safari":
            ents.device_type = "desktop"

        bm = BROWSER_VERSION_RE.search(t)
        if bm:
            ents.browser_version = int(bm.group(2))
        om = OS_VERSION_RE.search(t)
        if om:
            ents.os_version = int(om.group(2))
            ents.device_type = ents.device_type or om.group(1)

        sm = SPEED_RE.search(t)
        if sm:
            ents.speed_mbps = float(sm.group(1))
        elif expected_slot == "speed":
            num = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*", t)
            if num:
                ents.speed_mbps = float(num.group(1))

        padded = f" {t} "
        for step, kws in STEP_KEYWORDS.items():
            if any(kw in padded for kw in kws):
                ents.steps.append(step)
        if ents.speed_mbps is not None and "network" not in ents.steps:
            ents.steps.append("network")
        return ents
