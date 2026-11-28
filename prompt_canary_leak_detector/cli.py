"""CLI for Prompt Canary Leak Detector."""
import argparse
import json
from .core import CanaryLeakDetector


def main():
    parser = argparse.ArgumentParser(description="Mint a prompt canary and test outbound leak scanning")
    parser.add_argument("--payload", default="Normal helpful response.")
    args = parser.parse_args()

    det = CanaryLeakDetector()
    c = det.mint_canary("cli")
    res = det.scan_outbound(args.payload)
    print(json.dumps({"canary": c, "leaked": res.leaked, "detections": res.encodings_detected}, indent=2))


if __name__ == "__main__":
    main()
