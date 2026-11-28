"""
Continuous Candidate Identity & Face Biometrics Verifier for Exam Proctoring.
Enforces that the registered student who began the exam remains the sole candidate
throughout the test session, guarding against unauthorized candidate swapping.
"""

from typing import Dict, List, Optional, Tuple
import numpy as np


class FaceIdentityVerifier:
    """
    Computes geometric landmark ratios and normalized face feature signatures
    to verify continuous identity consistency without requiring heavyweight deep networks.
    """

    def __init__(self, tolerance_threshold: float = 0.22):
        self.tolerance_threshold = tolerance_threshold
        self.baseline_signature: Optional[np.ndarray] = None
        self.registered_name: str = "Candidate"
        self.identity_mismatch_count: int = 0
        self.total_comparisons: int = 0

    def register_baseline(self, candidate_name: str, landmarks: List[Tuple[float, float, float]]) -> bool:
        """
        Record initial baseline facial geometry signature from calibrated face mesh landmarks.
        Expected landmarks: list of at least 6 canonical facial points (eyes, nose, mouth corners, chin).
        """
        if len(landmarks) < 6:
            return False

        sig = self._extract_geometric_signature(landmarks)
        if sig is not None:
            self.baseline_signature = sig
            self.registered_name = candidate_name
            self.identity_mismatch_count = 0
            self.total_comparisons = 0
            return True
        return False

    def verify_frame(self, current_landmarks: List[Tuple[float, float, float]]) -> Dict[str, any]:
        """
        Compare current face landmarks against registered baseline.
        Returns match status, confidence percentage, and deviation distance.
        """
        if self.baseline_signature is None or len(current_landmarks) < 6:
            return {
                "verified": True,
                "confidence_pct": 100.0,
                "distance": 0.0,
                "status": "UNREGISTERED_OR_INSUFFICIENT_LANDMARKS",
            }

        curr_sig = self._extract_geometric_signature(current_landmarks)
        if curr_sig is None:
            return {
                "verified": True,
                "confidence_pct": 100.0,
                "distance": 0.0,
                "status": "EXTRACTION_FAILED",
            }

        # Euclidean distance between normalized facial ratios
        dist = float(np.linalg.norm(self.baseline_signature - curr_sig))
        is_match = dist <= self.tolerance_threshold

        self.total_comparisons += 1
        if not is_match:
            self.identity_mismatch_count += 1

        confidence = max(0.0, min(100.0, 100.0 * (1.0 - (dist / (self.tolerance_threshold * 2.0)))))

        return {
            "verified": is_match,
            "confidence_pct": round(confidence, 1),
            "distance": round(dist, 4),
            "status": "VERIFIED_MATCH" if is_match else "IDENTITY_MISMATCH_SUSPECTED",
            "mismatch_rate": round(self.identity_mismatch_count / max(1, self.total_comparisons), 3),
        }

    def _extract_geometric_signature(self, pts: List[Tuple[float, float, float]]) -> Optional[np.ndarray]:
        """
        Extract scale-invariant geometric distance ratios between canonical facial anchors.
        Anchor 0: Left Eye Outer, 1: Right Eye Outer, 2: Nose Tip,
        Anchor 3: Left Mouth, 4: Right Mouth, 5: Chin.
        """
        coords = np.array([[p[0], p[1]] for p in pts[:6]], dtype=np.float32)

        # Reference scale: Inter-ocular distance (outer eye to outer eye)
        interocular = float(np.linalg.norm(coords[0] - coords[1]))
        if interocular < 1e-4:
            return None

        # Normalized pairwise distance vectors relative to scale
        ratios = []
        # Eye-to-nose distances
        ratios.append(np.linalg.norm(coords[0] - coords[2]) / interocular)
        ratios.append(np.linalg.norm(coords[1] - coords[2]) / interocular)
        # Nose-to-mouth distances
        ratios.append(np.linalg.norm(coords[2] - coords[3]) / interocular)
        ratios.append(np.linalg.norm(coords[2] - coords[4]) / interocular)
        # Mouth-to-chin distance
        ratios.append(np.linalg.norm(coords[3] - coords[5]) / interocular)
        ratios.append(np.linalg.norm(coords[4] - coords[5]) / interocular)
        # Mouth width ratio
        ratios.append(np.linalg.norm(coords[3] - coords[4]) / interocular)

        return np.array(ratios, dtype=np.float32)
