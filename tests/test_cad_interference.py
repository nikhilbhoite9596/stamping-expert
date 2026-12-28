import struct
import tempfile
import unittest
from pathlib import Path

from cad.generate_blanking_die import build_blanking_die_glb, check_die_interference


class TestBlankingDieCAD(unittest.TestCase):
    def test_nominal_clearance_passes_without_interference(self):
        res = check_die_interference({"clearance_pct_per_side": 12.0, "uts_mpa": 980.0})
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["findings"], [])

    def test_perturbed_mating_cavity_catches_critical_interference(self):
        # AI-CAD parametric interference eval: shrink mating die cavity <= punch width
        res = check_die_interference({"punch_width_mm": 120.0, "die_cavity_width_mm": 119.5})
        self.assertEqual(res["status"], "CRITICAL_INTERFERENCE")
        codes = [f["code"] for f in res["findings"]]
        self.assertIn("punch_die_collision", codes)

    def test_over_clearance_flags_review_required(self):
        res = check_die_interference({"clearance_pct_per_side": 18.0, "uts_mpa": 980.0})
        self.assertEqual(res["status"], "REVIEW_REQUIRED")
        self.assertEqual(res["findings"][0]["code"], "over_clearance")

    def test_glb_binary_header_and_part_count(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "die.glb"
            meta = build_blanking_die_glb(out)
            raw = out.read_bytes()
            magic, version, length = struct.unpack("<III", raw[:12])
            self.assertEqual(magic, 0x46546C67)  # 'glTF'
            self.assertEqual(version, 2)
            self.assertEqual(length, len(raw))
            self.assertEqual(meta["part_count"], 12)


if __name__ == "__main__":
    unittest.main()
