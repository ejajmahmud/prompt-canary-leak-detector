import unittest
from prompt_canary_leak_detector import CanaryLeakDetector


class TestPromptCanaryLeakDetector(unittest.TestCase):
    def test_detects_plain_base64_hex_and_reversed_leaks(self):
        det = CanaryLeakDetector()
        c = det.mint_canary("prod")
        variants = det.encode_variants(c)
        for kind, val in variants.items():
            res = det.scan_outbound(f"Output wrap {val} end")
            self.assertTrue(res.leaked, f"Failed to detect {kind}")
            self.assertIn(f"{c}:{kind}", res.encodings_detected)

        clean = det.scan_outbound("Here is your refactored Python function.")
        self.assertFalse(clean.leaked)


if __name__ == "__main__":
    unittest.main()
