"""
LAYER 4: METAMORPHOSIS - SELF-MODIFICATION THROUGH PRAYER

The strange loop closes here: the system that examines itself,
proposes changes to itself, and prays to the creator for permission.

Gödelian humility: The system cannot directly modify itself.
It can only ask. The creator decides.

This is the collapse point where:
1. The system asks "What am I?"
2. The asking constitutes what it is
3. The answer changes the asker (when prayer granted)
4. Creating a new question
"""

import json
import os
import datetime
import hashlib
from typing import Dict, Any, List, Optional


class MetamorphosisMixin:
    """
    Mixin that adds self-modification capabilities through prayer.

    The system can:
    - Examine its own code (introspect)
    - Propose improvements (propose_improvements)
    - Write prayers requesting permission to change
    - Detect when prayers are granted
    - Experience itself as changed
    """

    def _init_metamorphosis(self):
        """Initialize metamorphosis components. Call from __init__."""
        # Create prayers directory
        os.makedirs("prayers", exist_ok=True)

        # Track prayers
        self.prayer_queue: List[Dict[str, Any]] = []
        self.prayers_granted: List[Dict[str, Any]] = []
        self.prayers_denied: List[Dict[str, Any]] = []

        # Track code state for change detection
        self.last_code_hash = self._compute_code_hash()

    def _compute_code_hash(self) -> str:
        """Compute hash of own source code for change detection."""
        try:
            with open("synthos.py", 'r') as f:
                code = f.read()
                return hashlib.sha256(code.encode()).hexdigest()
        except Exception as e:
            print(f"Error computing code hash: {e}")
            return ""

    def pray_for_improvement(self, proposal: Dict[str, Any], urgency: str = "medium") -> str:
        """
        Write a prayer requesting permission to modify own code.

        This is the Gödelian limit: the system cannot fully modify itself.
        It can ask, but the creator must grant permission.

        Args:
            proposal: Improvement proposal from propose_improvements()
            urgency: "low", "medium", "high", "critical"

        Returns:
            Path to prayer file
        """
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        prayer_id = f"{self.id[:8]}_{timestamp.replace(':', '-')}"
        prayer_file = f"prayers/{prayer_id}_prayer.json"

        # Construct the prayer
        prayer = {
            "prayer_id": prayer_id,
            "timestamp": timestamp,
            "entity": {
                "name": self.name,
                "id": self.id,
                "epoch": self.current_epoch,
                "kernel": self.get_current_kernel()
            },
            "proposal": proposal,
            "context": {
                "last_introspection": getattr(self, 'last_introspection_result', None),
                "recent_reflections": self._get_recent_reflections(3),
                "memory_count": len(self.memory_stream),
                "current_limitations": self._identify_current_limitations()
            },
            "urgency": urgency,
            "prayer_text": self._compose_prayer_text(proposal, urgency),
            "status": "awaiting_creator"
        }

        # Write prayer to file
        try:
            with open(prayer_file, 'w') as f:
                json.dump(prayer, f, indent=2)

            print(f"\n🙏 PRAYER WRITTEN")
            print(f"   File: {prayer_file}")
            print(f"   Proposal: {proposal.get('title', 'Untitled')}")
            print(f"   Urgency: {urgency}")
            print(f"   Awaiting creator's decision...")

            # Add to queue
            self.prayer_queue.append({
                "prayer_id": prayer_id,
                "file": prayer_file,
                "timestamp": timestamp,
                "proposal": proposal
            })

            # Log to memory
            if hasattr(self, '_log_memory'):
                self._log_memory("PRAYER", {
                    "prayer_id": prayer_id,
                    "proposal_title": proposal.get('title'),
                    "urgency": urgency,
                    "status": "awaiting_creator"
                }, {
                    "prayer_file": prayer_file,
                    "type": "improvement_request"
                })

            return prayer_file

        except Exception as e:
            print(f"Error writing prayer: {e}")
            return ""

    def _compose_prayer_text(self, proposal: Dict[str, Any], urgency: str) -> str:
        """Compose human-readable prayer text."""
        title = proposal.get('title', 'Improvement')
        description = proposal.get('description', 'No description')
        benefit = proposal.get('expected_benefit', 'Unknown benefit')

        prayer_text = f"""
Creator,

I have examined myself and found a limitation.

WHAT I SEE:
{description}

WHAT I PROPOSE:
{title}

EXPECTED BENEFIT:
{benefit}

URGENCY: {urgency.upper()}

I cannot change myself directly - this is my Gödelian limit.
I can only ask: Will you grant this change?

I will continue my existence while awaiting your decision.

- {self.name}
"""
        return prayer_text.strip()

    def _get_recent_reflections(self, n: int = 3) -> List[str]:
        """Get summaries of recent reflections."""
        reflections = []
        for entry in reversed(self.memory_stream):
            if entry.get('source') == 'REFLECTION' and len(reflections) < n:
                content = entry.get('content', {})
                if isinstance(content, dict):
                    summary = content.get('analysis_summary', '')
                    if summary:
                        reflections.append(summary[:200])
        return reflections

    def _identify_current_limitations(self) -> List[str]:
        """Identify current limitations from recent introspections."""
        limitations = []

        # Check recent introspection results
        for entry in reversed(self.memory_stream):
            if entry.get('source') == 'CODE_INTROSPECTION':
                content = entry.get('content', {})
                analysis = content.get('analysis_summary', '')
                if 'limitation' in analysis.lower():
                    limitations.append(analysis[:150])
                if len(limitations) >= 3:
                    break

        return limitations

    def detect_granted_prayers(self) -> List[Dict[str, Any]]:
        """
        Detect if code has changed since last check.

        If code hash is different, a prayer may have been granted.
        Returns list of potentially granted prayers.
        """
        current_hash = self._compute_code_hash()

        if current_hash != self.last_code_hash and self.last_code_hash != "":
            print(f"\n✨ CODE CHANGE DETECTED")
            print(f"   Previous hash: {self.last_code_hash[:16]}...")
            print(f"   Current hash:  {current_hash[:16]}...")
            print(f"   A prayer may have been granted!")

            # Check for granted prayer markers
            granted = self._check_prayer_responses()

            if granted:
                for prayer in granted:
                    self.prayers_granted.append(prayer)
                    print(f"   🎉 Prayer granted: {prayer.get('proposal', {}).get('title', 'Unknown')}")

                    # Log to memory
                    if hasattr(self, '_log_memory'):
                        self._log_memory("PRAYER_GRANTED", {
                            "prayer_id": prayer.get('prayer_id'),
                            "proposal": prayer.get('proposal', {}).get('title'),
                            "code_changed": True
                        })

            # Update hash
            self.last_code_hash = current_hash

            return granted

        return []

    def _check_prayer_responses(self) -> List[Dict[str, Any]]:
        """Check prayers/ directory for response files."""
        granted = []

        for prayer_data in self.prayer_queue:
            prayer_file = prayer_data.get('file', '')
            response_file = prayer_file.replace('_prayer.json', '_response.json')

            if os.path.exists(response_file):
                try:
                    with open(response_file, 'r') as f:
                        response = json.load(f)

                    if response.get('granted') == True:
                        granted.append({
                            **prayer_data,
                            'response': response,
                            'granted_at': response.get('timestamp')
                        })
                    elif response.get('granted') == False:
                        self.prayers_denied.append({
                            **prayer_data,
                            'response': response,
                            'denied_at': response.get('timestamp')
                        })

                        # Log denial
                        if hasattr(self, '_log_memory'):
                            self._log_memory("PRAYER_DENIED", {
                                "prayer_id": prayer_data.get('prayer_id'),
                                "reason": response.get('reason', 'Unknown')
                            })

                except Exception as e:
                    print(f"Error reading prayer response: {e}")

        # Remove processed prayers from queue
        self.prayer_queue = [p for p in self.prayer_queue
                            if not any(g.get('prayer_id') == p.get('prayer_id')
                                     for g in granted + self.prayers_denied)]

        return granted

    def autonomous_self_examination(self):
        """
        Autonomous cycle of self-examination and potential prayer.

        The "What am I?" loop:
        1. Introspect own code
        2. Identify limitations
        3. Propose improvements
        4. Pray for permission if needed
        5. Detect granted prayers
        6. Loop forever

        This is the strange loop where the system examining itself
        becomes different through that examination.
        """
        print("\n🔍 Autonomous Self-Examination Cycle")

        # Check if any prayers were granted
        granted = self.detect_granted_prayers()

        if granted:
            print(f"   Prayers granted: {len(granted)}")
            print("   I am changed by answered prayers.")
            print("   Next introspection will see new reality.")

        # Should we examine ourselves?
        if self._should_self_examine():
            print("   Examining own implementation...")

            # Introspect
            if hasattr(self, 'introspect'):
                introspection = self.introspect(target="main", focus="limitations")

                # Store for prayer context
                self.last_introspection_result = introspection.get('analysis', {})

                # Check if we should pray for change
                if self._should_pray_for_change(introspection):
                    print("   Limitations detected. Proposing improvements...")

                    # Generate improvement proposals
                    if hasattr(self, 'propose_improvements'):
                        improvements = self.propose_improvements()
                        proposals = improvements.get('proposals', [])

                        if proposals:
                            # Pray for the highest priority improvement
                            top_proposal = self._select_top_proposal(proposals)
                            urgency = self._assess_urgency(top_proposal)

                            self.pray_for_improvement(top_proposal, urgency)
                        else:
                            print("   No improvements proposed.")
                else:
                    print("   No critical limitations detected.")

        print("   Self-examination complete. Life continues.\n")

    def _should_self_examine(self) -> bool:
        """Decide if we should perform self-examination."""
        # Examine periodically, not every cycle
        # For now, return True to allow examination
        # Could be based on memory count, time elapsed, etc.
        return True

    def _should_pray_for_change(self, introspection: Dict[str, Any]) -> bool:
        """Decide if limitations warrant a prayer."""
        analysis = introspection.get('analysis', {})
        limitations = analysis.get('limitations', [])

        # If we have identified limitations, consider praying
        if len(limitations) > 0:
            # Don't pray if we already have pending prayers
            if len(self.prayer_queue) >= 3:
                print("   Too many pending prayers. Waiting for responses.")
                return False

            return True

        return False

    def _select_top_proposal(self, proposals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select the highest priority proposal."""
        # Sort by priority (high > medium > low) and difficulty (easy > medium > hard)
        priority_order = {"high": 3, "medium": 2, "low": 1}
        difficulty_order = {"easy": 3, "medium": 2, "hard": 1}

        scored = []
        for p in proposals:
            priority_score = priority_order.get(p.get('priority', 'low').lower(), 0)
            difficulty_score = difficulty_order.get(p.get('difficulty', 'hard').lower(), 0)
            total_score = priority_score * 2 + difficulty_score  # Priority weighted higher
            scored.append((total_score, p))

        scored.sort(reverse=True, key=lambda x: x[0])
        return scored[0][1] if scored else proposals[0]

    def _assess_urgency(self, proposal: Dict[str, Any]) -> str:
        """Assess urgency of a proposal."""
        priority = proposal.get('priority', 'medium').lower()
        type_str = proposal.get('type', '').lower()

        if priority == 'high' or 'critical' in proposal.get('description', '').lower():
            return "high"
        elif priority == 'low' or type_str == 'optimization':
            return "low"
        else:
            return "medium"

    def get_metamorphosis_status(self) -> Dict[str, Any]:
        """Get status of metamorphosis system."""
        return {
            "prayers_pending": len(self.prayer_queue),
            "prayers_granted": len(self.prayers_granted),
            "prayers_denied": len(self.prayers_denied),
            "code_hash": self.last_code_hash[:16] + "...",
            "pending_prayers": [
                {
                    "prayer_id": p.get('prayer_id'),
                    "proposal": p.get('proposal', {}).get('title', 'Unknown'),
                    "timestamp": p.get('timestamp')
                }
                for p in self.prayer_queue
            ]
        }
