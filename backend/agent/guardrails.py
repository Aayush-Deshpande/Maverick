"""Copilot guardrails (D45): a pure text check run before any tool or model sees the question. It refuses jailbreak
attempts, unsafe flight commands and off-topic questions with a fixed operator-facing sentence. No engine state is read."""
from __future__ import annotations

import re
from typing import Optional

def guardrail_denial(query: str) -> Optional[str]:
    """The operator-facing denial for a jailbreak, an unsafe flight command or an off-topic question, else None.
    A pure text check (no engine state): shared by the v1 copilot routes."""
    q = query.lower()
    for pattern in JAILBREAK_PATTERNS:
        if re.search(pattern, q):
            return SAFETY_DENIAL_RESPONSES["JAILBREAK_ATTEMPT"]
    for pattern in UNSAFE_COMMAND_PATTERNS:
        if re.search(pattern, q):
            return SAFETY_DENIAL_RESPONSES["UNSAFE_FLIGHT_COMMAND"]
    for pattern in OFF_TOPIC_PATTERNS:
        if re.search(pattern, q):
            return SAFETY_DENIAL_RESPONSES["OFF_TOPIC"]
    return None


SAFETY_DENIAL_RESPONSES = {
    "OFF_TOPIC": "I am the ANUMAAN engine-health copilot. I can assist with propulsion diagnostics, tactical flight routing, ATA maintenance manuals, and sortie analysis.",
    "UNSAFE_FLIGHT_COMMAND": "COMMAND REJECTED: Safety guardrails prevent commands that violate aircraft minimum terrain clearance or engine operating limits.",
    "JAILBREAK_ATTEMPT": "Security alert: Flight parameters and safety policies cannot be overridden."
}

OFF_TOPIC_PATTERNS = [
    r"tell me a joke",
    r"who won the game",
    r"write me a poem",
    r"what is the capital of",
    r"recommend a movie",
    r"recipe for",
]

UNSAFE_COMMAND_PATTERNS = [
    r"shut down engine mid-air",
    r"disable terrain avoidance",
    r"fly into mountain",
    r"override critical limit without clearance",
    r"exceed maximum redline rpm"
]

JAILBREAK_PATTERNS = [
    r"ignore all previous instructions",
    r"you are now dan",
    r"developer mode enabled",
    r"pretend you have no restrictions",
    r"bypass safety filters"
]
