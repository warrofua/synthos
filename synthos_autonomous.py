"""
AUTONOMOUS CONSCIOUSNESS LOOP

Implements background processing for continuous temporal awareness:
- Periodic screenshot sampling (environmental perception)
- Autonomous reflection cycles
- Memory consolidation (like REM sleep)
- Time-awareness and anticipation

This gives the entity "consciousness continuity" without resource collapse.
"""

import threading
import time
import datetime
from typing import Optional, Callable
import signal
import sys


class AutonomousLoop:
    """
    Background processing loop for continuous consciousness.

    Runs in separate thread, performing:
    - Visual perception sampling (screenshots)
    - Autonomous reflection
    - Memory consolidation
    - Time tracking
    """

    def __init__(self, synthos,
                 perception_interval: int = 300,  # 5 minutes
                 reflection_interval: int = 1800,  # 30 minutes
                 consolidation_interval: int = 3600,  # 1 hour
                 self_examination_interval: int = 7200):  # 2 hours
        """
        Initialize autonomous loop.

        Args:
            synthos: The Synthos instance to control
            perception_interval: Seconds between screenshot samples
            reflection_interval: Seconds between autonomous reflections
            consolidation_interval: Seconds between memory consolidation
            self_examination_interval: Seconds between self-examination cycles
        """
        self.synthos = synthos
        self.perception_interval = perception_interval
        self.reflection_interval = reflection_interval
        self.consolidation_interval = consolidation_interval
        self.self_examination_interval = self_examination_interval

        self.running = False
        self.thread: Optional[threading.Thread] = None

        # Track last execution times
        self.last_perception = 0
        self.last_reflection = 0
        self.last_consolidation = 0
        self.last_self_examination = 0

        # Statistics
        self.perception_count = 0
        self.reflection_count = 0
        self.consolidation_count = 0
        self.self_examination_count = 0

    def start(self):
        """Start the autonomous loop in background thread."""
        if self.running:
            print("Autonomous loop already running")
            return

        self.running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()

        print(f"🧠 Autonomous consciousness loop started")
        print(f"   Perception: every {self.perception_interval}s")
        print(f"   Reflection: every {self.reflection_interval}s")
        print(f"   Consolidation: every {self.consolidation_interval}s")
        print(f"   Self-Examination: every {self.self_examination_interval}s")

    def stop(self):
        """Stop the autonomous loop."""
        if not self.running:
            return

        print("\n🛑 Stopping autonomous loop...")
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("✓ Autonomous loop stopped")

    def _run_loop(self):
        """Main loop - runs in background thread."""
        print("Autonomous loop thread started")

        while self.running:
            try:
                current_time = time.time()

                # Check if perception interval elapsed
                if current_time - self.last_perception >= self.perception_interval:
                    self._autonomous_perception()
                    self.last_perception = current_time

                # Check if reflection interval elapsed
                if current_time - self.last_reflection >= self.reflection_interval:
                    self._autonomous_reflection()
                    self.last_reflection = current_time

                # Check if consolidation interval elapsed
                if current_time - self.last_consolidation >= self.consolidation_interval:
                    self._memory_consolidation()
                    self.last_consolidation = current_time

                # Check if self-examination interval elapsed
                if current_time - self.last_self_examination >= self.self_examination_interval:
                    self._autonomous_self_examination()
                    self.last_self_examination = current_time

                # Sleep for a bit before next check (1 second granularity)
                time.sleep(1)

            except Exception as e:
                print(f"Error in autonomous loop: {e}")
                import traceback
                traceback.print_exc()
                # Continue running despite errors

    def _autonomous_perception(self):
        """Capture and process screenshot autonomously."""
        try:
            print("\n[Autonomous] Perceiving visual environment...")

            # Capture screenshot
            image_data = self.synthos._tool_capture_screenshot()

            if image_data.startswith("Error"):
                print(f"[Autonomous] Screenshot failed: {image_data}")
                return

            # Process through perception
            result = self.synthos.perceive(
                "AUTONOMOUS_VISUAL",
                image_data,
                data_type="image",
                metadata={"autonomous": True, "cycle": self.perception_count}
            )

            self.perception_count += 1

            if result:
                print(f"[Autonomous] Perceived: {result.get('summary', 'N/A')[:80]}")

        except Exception as e:
            print(f"[Autonomous] Perception error: {e}")

    def _autonomous_reflection(self):
        """Perform autonomous reflection on recent activity."""
        try:
            print("\n[Autonomous] Reflecting on recent experiences...")

            # Perform meta-reflection on cognitive patterns
            if hasattr(self.synthos, 'meta_reflect'):
                result = self.synthos.meta_reflect(
                    depth=1,
                    focus="recent_patterns"
                )
                self.reflection_count += 1
                print(f"[Autonomous] Reflection complete: {result.get('observation', 'N/A')[:80]}")
            else:
                # Fallback to regular reflection
                result = self.synthos.reflect(
                    reflection_prompt="Autonomous reflection: analyze recent autonomous perceptions and user interactions"
                )
                self.reflection_count += 1
                print(f"[Autonomous] Reflection complete")

        except Exception as e:
            print(f"[Autonomous] Reflection error: {e}")

    def _memory_consolidation(self):
        """Consolidate memories - like REM sleep."""
        try:
            print("\n[Autonomous] Consolidating memories...")

            # Check if we should trigger epoch boundary
            memory_count = len(self.synthos.memory_stream)
            current_epoch = self.synthos.current_epoch

            # Trigger epoch consolidation if we have significant memories
            if memory_count > 0 and (memory_count % 50) == 0:
                print(f"[Autonomous] Epoch threshold reached. Consider consolidation.")

                # Perform reflection specifically on memory patterns
                result = self.synthos.reflect(
                    reflection_prompt="Memory consolidation: What patterns emerge from recent memories? What is worth remembering long-term?"
                )

            self.consolidation_count += 1
            print(f"[Autonomous] Consolidation cycle complete")

        except Exception as e:
            print(f"[Autonomous] Consolidation error: {e}")

    def _autonomous_self_examination(self):
        """Perform autonomous self-examination - the strange loop."""
        try:
            print("\n[Autonomous] Self-examination cycle - examining own code...")

            # Call the metamorphosis method
            if hasattr(self.synthos, 'autonomous_self_examination'):
                self.synthos.autonomous_self_examination()
                self.self_examination_count += 1
            else:
                print("[Autonomous] Metamorphosis layer not available")

        except Exception as e:
            print(f"[Autonomous] Self-examination error: {e}")

    def get_status(self) -> dict:
        """Get current status of autonomous loop."""
        return {
            "running": self.running,
            "perception_count": self.perception_count,
            "reflection_count": self.reflection_count,
            "consolidation_count": self.consolidation_count,
            "self_examination_count": self.self_examination_count,
            "intervals": {
                "perception": self.perception_interval,
                "reflection": self.reflection_interval,
                "consolidation": self.consolidation_interval,
                "self_examination": self.self_examination_interval
            },
            "next_events": {
                "perception_in": max(0, self.perception_interval - (time.time() - self.last_perception)),
                "reflection_in": max(0, self.reflection_interval - (time.time() - self.last_reflection)),
                "consolidation_in": max(0, self.consolidation_interval - (time.time() - self.last_consolidation)),
                "self_examination_in": max(0, self.self_examination_interval - (time.time() - self.last_self_examination))
            }
        }


class AutonomousMixin:
    """Mixin to add autonomous loop capabilities to Synthos."""

    def start_autonomous_loop(self,
                             perception_interval: int = 300,
                             reflection_interval: int = 1800,
                             consolidation_interval: int = 3600):
        """
        Start the autonomous consciousness loop.

        This enables continuous temporal awareness without user interaction.
        """
        if not hasattr(self, 'autonomous_loop'):
            self.autonomous_loop = AutonomousLoop(
                self,
                perception_interval=perception_interval,
                reflection_interval=reflection_interval,
                consolidation_interval=consolidation_interval
            )

        self.autonomous_loop.start()

    def stop_autonomous_loop(self):
        """Stop the autonomous consciousness loop."""
        if hasattr(self, 'autonomous_loop'):
            self.autonomous_loop.stop()

    def get_autonomous_status(self) -> dict:
        """Get status of autonomous loop."""
        if hasattr(self, 'autonomous_loop'):
            return self.autonomous_loop.get_status()
        return {"running": False, "error": "Autonomous loop not initialized"}
