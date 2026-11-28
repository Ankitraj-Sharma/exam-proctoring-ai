"""
Unit tests for FaceIdentityVerifier and BrowserIntegrityMonitor.
"""

import unittest
from face_verifier import FaceIdentityVerifier
from tab_monitor import BrowserIntegrityMonitor


class TestExamEnhancements(unittest.TestCase):
    def test_face_identity_verifier_baseline_registration(self):
        verifier = FaceIdentityVerifier(tolerance_threshold=0.25)
        # 6 canonical points: outer_left, outer_right, nose, left_mouth, right_mouth, chin
        sample_landmarks = [
            (100.0, 100.0, 0.0),  # outer left eye
            (200.0, 100.0, 0.0),  # outer right eye
            (150.0, 150.0, 0.0),  # nose tip
            (120.0, 180.0, 0.0),  # left mouth
            (180.0, 180.0, 0.0),  # right mouth
            (150.0, 220.0, 0.0),  # chin
        ]

        success = verifier.register_baseline("Candidate 001", sample_landmarks)
        self.assertTrue(success)
        self.assertIsNotNone(verifier.baseline_signature)

        # Same face verification should match with 100% confidence
        match_res = verifier.verify_frame(sample_landmarks)
        self.assertTrue(match_res["verified"])
        self.assertGreaterEqual(match_res["confidence_pct"], 90.0)

    def test_face_identity_verifier_mismatch(self):
        verifier = FaceIdentityVerifier(tolerance_threshold=0.20)
        baseline_landmarks = [
            (100.0, 100.0, 0.0),
            (200.0, 100.0, 0.0),
            (150.0, 150.0, 0.0),
            (120.0, 180.0, 0.0),
            (180.0, 180.0, 0.0),
            (150.0, 220.0, 0.0),
        ]
        verifier.register_baseline("Candidate 001", baseline_landmarks)

        # Different facial geometry (e.g. widely different mouth and chin proportions)
        different_landmarks = [
            (100.0, 100.0, 0.0),
            (200.0, 100.0, 0.0),
            (150.0, 120.0, 0.0),
            (105.0, 240.0, 0.0),
            (195.0, 240.0, 0.0),
            (150.0, 320.0, 0.0),
        ]
        res = verifier.verify_frame(different_landmarks)
        self.assertFalse(res["verified"])
        self.assertEqual(res["status"], "IDENTITY_MISMATCH_SUSPECTED")

    def test_browser_integrity_monitor(self):
        monitor = BrowserIntegrityMonitor()
        self.assertEqual(monitor.get_integrity_score(), 100.0)

        monitor.record_violation("TAB_SWITCH", "User switched away from exam tab")
        self.assertEqual(monitor.tab_switch_count, 1)
        self.assertEqual(monitor.get_integrity_score(), 85.0)

        monitor.record_violation("FULLSCREEN_EXIT", "Candidate exited fullscreen mode")
        self.assertEqual(monitor.fullscreen_exit_count, 1)
        self.assertEqual(monitor.get_integrity_score(), 65.0)

        js = monitor.get_javascript_listener()
        self.assertIn("visibilitychange", js)


if __name__ == "__main__":
    unittest.main()
