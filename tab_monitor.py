"""
Browser Tab & Window Integrity Monitor for Remote Exam Proctoring.
Detects tab switching, window blurring/minimization, and fullscreen violations
using client-side JavaScript hooks and session state telemetry.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List


@dataclass
class BrowserViolationEvent:
    event_type: str  # TAB_SWITCH, WINDOW_BLUR, FULLSCREEN_EXIT
    timestamp_iso: str
    duration_sec: float = 0.0
    details: str = ""


class BrowserIntegrityMonitor:
    """Tracks and evaluates candidate browser tab compliance during examinations."""

    def __init__(self, max_allowed_tab_switches: int = 3):
        self.max_allowed = max_allowed_tab_switches
        self.events: List[BrowserViolationEvent] = []
        self.tab_switch_count: int = 0
        self.fullscreen_exit_count: int = 0

    def record_violation(self, event_type: str, details: str = "") -> BrowserViolationEvent:
        """Register a detected window/tab event."""
        now = datetime.now().isoformat()
        evt = BrowserViolationEvent(
            event_type=event_type,
            timestamp_iso=now,
            details=details,
        )
        self.events.append(evt)
        if event_type == "TAB_SWITCH":
            self.tab_switch_count += 1
        elif event_type == "FULLSCREEN_EXIT":
            self.fullscreen_exit_count += 1
        return evt

    def get_integrity_score(self) -> float:
        """
        Compute environment security score (0-100%).
        Penalizes each tab switch by 15 points and fullscreen exit by 20 points.
        """
        penalty = (self.tab_switch_count * 15.0) + (self.fullscreen_exit_count * 20.0)
        return max(0.0, 100.0 - penalty)

    @staticmethod
    def get_javascript_listener() -> str:
        """
        Generates client-side JavaScript hook detecting window focus loss and visibility change.
        """
        return """
        <script>
        (function() {
            let blurCount = 0;
            document.addEventListener('visibilitychange', function() {
                if (document.hidden) {
                    blurCount++;
                    console.warn('[PROCTOR ALERT] Tab switched or minimized! Total occurrences: ' + blurCount);
                    if (window.parent) {
                        window.parent.postMessage({type: 'PROCTOR_TAB_BLUR', count: blurCount}, '*');
                    }
                }
            });
            window.addEventListener('blur', function() {
                console.warn('[PROCTOR ALERT] Browser window lost active focus.');
            });
        })();
        </script>
        """
