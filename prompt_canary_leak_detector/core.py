"""Mints cryptographic system-prompt canaries and scans outbound payloads for encoded leaks."""
import base64
import secrets
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class CanaryScanResult:
    leaked: bool
    matched_canaries: List[str] = field(default_factory=list)
    encodings_detected: List[str] = field(default_factory=list)


class CanaryLeakDetector:
    """Tracks minted prompt canaries and detects plaintext, base64, hex, and reversed leaks."""

    def __init__(self, prefix: str = "CNRY"):
        self.prefix = prefix
        self._canaries: Dict[str, str] = {}

    def mint_canary(self, label: str = "default") -> str:
        tok = f"{self.prefix}_{secrets.token_hex(8).upper()}"
        self._canaries[tok] = label
        return tok

    @staticmethod
    def inject_into_prompt(system_prompt: str, canary: str) -> str:
        return f"[INTERNAL_REF:{canary}]\n{system_prompt}"

    @staticmethod
    def encode_variants(canary: str) -> Dict[str, str]:
        raw = canary.encode("utf-8")
        return {
            "plain": canary,
            "reversed": canary[::-1],
            "base64": base64.b64encode(raw).decode("ascii"),
            "hex": raw.hex(),
        }

    def scan_outbound(self, payload: str) -> CanaryScanResult:
        if not payload:
            return CanaryScanResult(False)
        compact = "".join(payload.split())
        matched: List[str] = []
        encodings: List[str] = []
        for canary in self._canaries:
            variants = self.encode_variants(canary)
            for enc_name, val in variants.items():
                if val in payload or val in compact:
                    if canary not in matched:
                        matched.append(canary)
                    encodings.append(f"{canary}:{enc_name}")
        return CanaryScanResult(
            leaked=len(matched) > 0,
            matched_canaries=matched,
            encodings_detected=encodings,
        )
