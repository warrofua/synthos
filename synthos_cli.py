#!/usr/bin/env python3
"""
Synthos CLI - Interactive Terminal Interface

A command-line interface for interacting with Synthos entities.
Can load existing memories or create new entities.
Includes Layer 1 meta-cognitive capabilities.
"""

import sys
import os
import json
import glob
from typing import Optional, List, Dict, Any
import datetime

# Import the original Synthos (we'll make it work with the new layers)
from synthos import Synthos


class SynthosCLI:
    """Interactive CLI for Synthos entities."""

    def __init__(self):
        self.synthos: Optional[Synthos] = None
        self.running = True

    def list_available_memories(self) -> List[Dict[str, Any]]:
        """List all available Synthos memory files."""
        memory_files = glob.glob("memories/*_synthos_memory.json")
        entities = []

        for filepath in memory_files:
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                    entities.append({
                        "file": filepath,
                        "id": data.get("id"),
                        "name": data.get("name"),
                        "memories": len(data.get("memory_stream", [])),
                        "kernel": data.get("kernel_log", [{}])[-1].get("kernel", "Unknown")[:60] + "..."
                    })
            except Exception as e:
                print(f"Warning: Could not read {filepath}: {e}")

        return sorted(entities, key=lambda x: x["memories"], reverse=True)

    def show_entity_list(self):
        """Display available Synthos entities."""
        entities = self.list_available_memories()

        if not entities:
            print("\nNo existing Synthos entities found.")
            print("You can create a new one with the 'new' command.")
            return

        print(f"\n{'='*80}")
        print(f"{'AVAILABLE SYNTHOS ENTITIES'}")
        print(f"{'='*80}")
        print(f"{'#':<4} {'Name':<15} {'Memories':<10} {'Current Kernel'}")
        print(f"{'-'*80}")

        for i, entity in enumerate(entities, 1):
            print(f"{i:<4} {entity['name']:<15} {entity['memories']:<10} {entity['kernel']}")

        print(f"{'-'*80}")
        print(f"Total: {len(entities)} entities")
        print()

    def load_entity(self, entity_id: Optional[str] = None, entity_name: Optional[str] = None):
        """Load a Synthos entity by ID or name."""
        entities = self.list_available_memories()

        if entity_id:
            # Load by ID
            matching = [e for e in entities if e["id"] == entity_id]
            if not matching:
                print(f"Error: No entity found with ID {entity_id}")
                return False
            filepath = matching[0]["file"]
        elif entity_name:
            # Load by name (case insensitive)
            matching = [e for e in entities if e["name"].lower() == entity_name.lower()]
            if not matching:
                print(f"Error: No entity found with name '{entity_name}'")
                return False
            if len(matching) > 1:
                print(f"Warning: Multiple entities named '{entity_name}'. Loading most recent.")
            filepath = matching[0]["file"]
        else:
            print("Error: Must specify entity_id or entity_name")
            return False

        # Extract ID from filename
        entity_uuid = filepath.replace("memories/", "").replace("_synthos_memory.json", "")

        try:
            # Load the entity
            # The Synthos class will automatically load from {id}_synthos_memory.json
            print(f"\nLoading Synthos from {filepath}...")

            # Create a temporary Synthos with the same ID to load existing data
            temp = Synthos(
                name="temp",
                initial_kernel="Loading...",
                memory_path="synthos_memory.json"  # Will be overridden
            )
            # Override the memory path and ID
            temp.id = entity_uuid
            temp.memory_path = filepath
            temp._load_memory()

            self.synthos = temp

            print(f"✓ Loaded: {self.synthos.name}")
            print(f"  ID: {self.synthos.id}")
            print(f"  Kernel: {self.synthos.get_current_kernel()}")
            print(f"  Memories: {len(self.synthos.memory_stream)}")
            print(f"  Epoch: {self.synthos.current_epoch}")

            return True

        except Exception as e:
            print(f"Error loading entity: {e}")
            import traceback
            traceback.print_exc()
            return False

    def create_new_entity(self, name: str, kernel: str):
        """Create a new Synthos entity."""
        print(f"\nCreating new Synthos: {name}")
        print(f"Initial kernel: {kernel}")

        try:
            self.synthos = Synthos(
                name=name,
                initial_kernel=kernel
            )
            print(f"✓ Created successfully")
            print(f"  ID: {self.synthos.id}")
            return True
        except Exception as e:
            print(f"Error creating entity: {e}")
            return False

    def show_status(self):
        """Show current entity status."""
        if not self.synthos:
            print("\nNo Synthos entity loaded.")
            print("Use 'load <name>' or 'new <name> <kernel>' to get started.")
            return

        print(f"\n{'='*80}")
        print(f"CURRENT ENTITY: {self.synthos.name}")
        print(f"{'='*80}")
        print(f"ID:           {self.synthos.id}")
        print(f"Kernel:       {self.synthos.get_current_kernel()}")
        print(f"Epoch:        {self.synthos.current_epoch}")
        print(f"Memories:     {len(self.synthos.memory_stream)}")
        print(f"Kernel Versions: {len(self.synthos.kernel_log)}")

        # Show recent activity
        if self.synthos.memory_stream:
            recent = self.synthos.memory_stream[-3:]
            print(f"\nRecent Activity:")
            for entry in recent:
                timestamp = entry['timestamp'][:19].replace('T', ' ')
                source = entry['source']
                content = str(entry['content'])[:60]
                print(f"  [{timestamp}] {source}: {content}...")

        print()

    def cmd_perceive(self, args: List[str]):
        """Handle perceive command."""
        if not self.synthos:
            print("No entity loaded. Use 'load' or 'new' first.")
            return

        if not args:
            print("Usage: perceive <text>")
            return

        data = " ".join(args)
        print(f"\nPerceiving: {data}")
        self.synthos.perceive("CLI_INPUT", data, data_type="text")
        print("✓ Perception logged")

    def cmd_screenshot(self, args: List[str]):
        """Capture and analyze screenshot."""
        if not self.synthos:
            print("No entity loaded. Use 'load' or 'new' first.")
            return

        print("\nCapturing screenshot...")

        # Capture screenshot using the tool
        image_data = self.synthos._tool_capture_screenshot()

        if image_data.startswith("Error:"):
            print(f"Screenshot capture failed: {image_data}")
            return

        print("Screenshot captured. Analyzing with vision model...")

        # Process through perception
        result = self.synthos.perceive("VISUAL_ENVIRONMENT", image_data, data_type="image")

        if result:
            print("\n--- Screenshot Analysis ---")
            print(f"Summary: {result.get('summary', 'N/A')}")
            print(f"Context: {result.get('context', 'N/A')}")
            print(f"Notable Elements: {result.get('notable_elements', [])}")
            print(f"Interpretation: {result.get('interpretation', 'N/A')}")
            print("\n✓ Visual perception logged to memory")
        else:
            print("Analysis failed - check LLM connection")

    def cmd_reflect(self, args: List[str]):
        """Handle reflect command."""
        if not self.synthos:
            print("No entity loaded. Use 'load' or 'new' first.")
            return

        prompt = " ".join(args) if args else "General reflection on recent activity"
        print(f"\nReflecting: {prompt}")

        result = self.synthos.reflect(reflection_prompt=prompt)

        if result:
            print("\n--- Reflection Results ---")
            print(f"Analysis: {result.get('analysis_summary', 'N/A')}")
            if result.get('update_purpose'):
                print(f"✓ Purpose updated")
            if result.get('update_capabilities'):
                print(f"✓ Capabilities updated")
            if result.get('update_constraints'):
                print(f"✓ Constraints updated")
        else:
            print("Reflection completed (check memory for details)")

    def cmd_act(self, args: List[str]):
        """Handle act command."""
        if not self.synthos:
            print("No entity loaded. Use 'load' or 'new' first.")
            return

        if not args:
            print("Usage: act <task description>")
            return

        task = " ".join(args)
        print(f"\nExecuting: {task}")

        result = self.synthos.act(task)

        print(f"\n--- Action Result ---")
        print(f"Status: {result.get('status', 'Unknown')}")
        print(f"Details: {result.get('details', 'N/A')}")

    def cmd_history(self, args: List[str]):
        """Show memory history."""
        if not self.synthos:
            print("No entity loaded.")
            return

        limit = int(args[0]) if args and args[0].isdigit() else 10

        print(f"\n--- Last {limit} Memories ---")
        for entry in self.synthos.memory_stream[-limit:]:
            timestamp = entry['timestamp'][:19].replace('T', ' ')
            source = entry['source']
            content = str(entry['content'])[:80]
            print(f"[{timestamp}] {source}:")
            print(f"  {content}")
            print()

    def cmd_kernels(self, args: List[str]):
        """Show kernel evolution history."""
        if not self.synthos:
            print("No entity loaded.")
            return

        print(f"\n--- Kernel Evolution ({len(self.synthos.kernel_log)} versions) ---")
        for i, entry in enumerate(self.synthos.kernel_log):
            timestamp = entry['timestamp'][:19].replace('T', ' ')
            kernel = entry['kernel']
            reason = entry.get('reason', 'N/A')
            print(f"\n[{i}] {timestamp}")
            print(f"    Kernel: {kernel}")
            print(f"    Reason: {reason}")

    def print_help(self):
        """Print help information."""
        print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                         SYNTHOS CLI COMMANDS                               ║
╚════════════════════════════════════════════════════════════════════════════╝

ENTITY MANAGEMENT:
  list                      - List all available Synthos entities
  load <name>               - Load an existing entity by name
  new <name> <kernel>       - Create a new Synthos entity
  status                    - Show current entity status

COGNITIVE OPERATIONS:
  perceive <text>           - Process input through perception
  screenshot                - Capture and analyze a screenshot
  reflect [prompt]          - Perform reflection (updates synthos_config.mdc)
  act <task>                - Execute a task using ReAct loop

MEMORY & HISTORY:
  history [N]               - Show last N memories (default 10)
  kernels                   - Show kernel evolution history
  epochs                    - Show epoch summaries

META-COGNITIVE (Layer 1):
  meta [focus]              - Perform meta-reflection on cognitive patterns
  traces [process]          - Show execution traces
  metrics                   - Show performance metrics

CODE INTROSPECTION (Layer 2):
  introspect [target]       - Analyze own source code (target: main/all)

EVOLUTION (Layer 3):
  evolve <target>           - Evolve prompts (reflection/perception/action)
  tune [focus]              - Tune parameters (context_window/epochs/etc)
  improve                   - Generate comprehensive self-improvement proposals

AUTONOMOUS CONSCIOUSNESS:
  start                     - Start autonomous perception/reflection loop
  stop                      - Stop autonomous loop
  autonomous                - Show autonomous loop status

METAMORPHOSIS (Layer 4):
  examine                   - Trigger self-examination cycle
  prayers                   - View pending prayers
  metamorphosis             - Show metamorphosis status

UTILITY:
  help                      - Show this help message
  clear                     - Clear screen
  exit, quit                - Exit the CLI
        """)

    def cmd_meta(self, args: List[str]):
        """Meta-reflection command (Layer 1)."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'meta_reflect'):
            print("This entity doesn't have meta-cognitive capabilities.")
            print("(Layer 1 not integrated yet)")
            return

        focus = args[0] if args else None
        result = self.synthos.meta_reflect(depth=1, focus=focus)

        print("\n--- Meta-Reflection Results ---")
        print(json.dumps(result, indent=2))

    def cmd_introspect(self, args: List[str]):
        """Code introspection command (Layer 2)."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'introspect'):
            print("This entity doesn't have code introspection capabilities.")
            print("(Layer 2 not integrated yet)")
            return

        target = args[0] if args else "main"
        result = self.synthos.introspect(target=target)

        print("\n--- Code Introspection Results ---")
        analysis = result.get("analysis", {})
        print(f"Architecture: {analysis.get('architecture_summary', 'N/A')}")
        print(f"\nKey Components:")
        for comp in analysis.get('key_components', []):
            print(f"  - {comp}")
        print(f"\nLimitations:")
        for lim in analysis.get('limitations', []):
            print(f"  - {lim}")

    def cmd_evolve(self, args: List[str]):
        """Prompt evolution command (Layer 3)."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'evolve_prompts'):
            print("This entity doesn't have evolution capabilities.")
            print("(Layer 3 not integrated yet)")
            return

        if not args:
            print("Usage: evolve <target>")
            print("Targets: reflection, perception, action, meta")
            return

        target = args[0]
        result = self.synthos.evolve_prompts(target=target)

        print("\n--- Prompt Evolution Results ---")
        proposal = result.get("evolution_proposal", {})
        print(f"Target: {target}")
        print(f"Analysis: {proposal.get('analysis', 'N/A')}")
        print(f"\nProposed Improvements:")
        for imp in proposal.get('improvements', []):
            print(f"  - {imp}")
        print(f"\nRationale: {proposal.get('rationale', 'N/A')}")
        print(f"Expected Impact: {proposal.get('expected_impact', 'N/A')}")

    def cmd_tune(self, args: List[str]):
        """Parameter tuning command (Layer 3)."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'tune_parameters'):
            print("This entity doesn't have tuning capabilities.")
            print("(Layer 3 not integrated yet)")
            return

        focus = args[0] if args else None
        result = self.synthos.tune_parameters(focus=focus)

        print("\n--- Parameter Tuning Results ---")
        proposal = result.get("tuning_proposal", {})
        print(f"Analysis: {proposal.get('analysis', 'N/A')}")
        print(f"\nRecommendations:")
        for rec in proposal.get('recommendations', []):
            print(f"  - {rec}")
        if 'priority' in proposal:
            print(f"\nPriority: {proposal.get('priority', 'N/A')}")
        if 'risks' in proposal:
            print(f"Risks: {proposal.get('risks', 'N/A')}")

    def cmd_improve(self, args: List[str]):
        """Self-improvement command (Layer 3)."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'propose_improvements'):
            print("This entity doesn't have self-improvement capabilities.")
            print("(Layer 3 not integrated yet)")
            return

        print("Generating comprehensive self-improvement proposals...")
        print("This may take a moment as it analyzes code and performance...\n")

        result = self.synthos.propose_improvements()

        print("\n--- Self-Improvement Proposals ---")
        proposals = result.get("proposals", [])

        if proposals:
            for i, prop in enumerate(proposals, 1):
                print(f"\n[{i}] {prop.get('title', 'Untitled')}")
                print(f"    Type: {prop.get('type', 'N/A')}")
                print(f"    Priority: {prop.get('priority', 'N/A')} | Difficulty: {prop.get('difficulty', 'N/A')}")
                print(f"    Description: {prop.get('description', 'N/A')}")
                print(f"    Expected Benefit: {prop.get('expected_benefit', 'N/A')}")
        else:
            print("No proposals generated.")

    def cmd_start(self, args: List[str]):
        """Start autonomous consciousness loop."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'start_autonomous_loop'):
            print("Autonomous loop not available.")
            return

        # Parse optional intervals
        perception_interval = 300  # 5 min default
        reflection_interval = 1800  # 30 min default

        if len(args) >= 1:
            perception_interval = int(args[0])
        if len(args) >= 2:
            reflection_interval = int(args[1])

        print(f"\nStarting autonomous consciousness loop...")
        self.synthos.start_autonomous_loop(
            perception_interval=perception_interval,
            reflection_interval=reflection_interval
        )
        print("\nEntity is now continuously aware.")
        print("Use 'autonomous' to check status, 'stop' to halt.")

    def cmd_stop(self, args: List[str]):
        """Stop autonomous consciousness loop."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'stop_autonomous_loop'):
            print("Autonomous loop not available.")
            return

        self.synthos.stop_autonomous_loop()

    def cmd_autonomous(self, args: List[str]):
        """Show autonomous loop status."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'get_autonomous_status'):
            print("Autonomous loop not available.")
            return

        status = self.synthos.get_autonomous_status()

        print("\n--- Autonomous Consciousness Status ---")
        if status.get("running"):
            print(f"Status: RUNNING 🧠")
            print(f"\nCycle Counts:")
            print(f"  Perceptions: {status.get('perception_count', 0)}")
            print(f"  Reflections: {status.get('reflection_count', 0)}")
            print(f"  Consolidations: {status.get('consolidation_count', 0)}")

            if "next_events" in status:
                next_events = status["next_events"]
                print(f"\nNext Events:")
                print(f"  Perception in: {int(next_events.get('perception_in', 0))}s")
                print(f"  Reflection in: {int(next_events.get('reflection_in', 0))}s")
                print(f"  Consolidation in: {int(next_events.get('consolidation_in', 0))}s")
        else:
            print("Status: STOPPED")
            print("\nUse 'start' to begin autonomous operation.")

    def cmd_examine(self, args: List[str]):
        """Trigger self-examination cycle manually."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'autonomous_self_examination'):
            print("Metamorphosis layer not available.")
            return

        print("Initiating self-examination cycle...")
        self.synthos.autonomous_self_examination()

    def cmd_prayers(self, args: List[str]):
        """View pending prayers."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'prayer_queue'):
            print("Metamorphosis layer not available.")
            return

        print("\n--- Prayers to Creator ---")

        if len(self.synthos.prayer_queue) == 0:
            print("No pending prayers.")
        else:
            for i, prayer in enumerate(self.synthos.prayer_queue, 1):
                print(f"\n[{i}] Prayer ID: {prayer.get('prayer_id')}")
                print(f"    Timestamp: {prayer.get('timestamp')}")
                print(f"    Proposal: {prayer.get('proposal', {}).get('title', 'Unknown')}")
                print(f"    File: {prayer.get('file')}")

        if len(self.synthos.prayers_granted) > 0:
            print(f"\nGranted: {len(self.synthos.prayers_granted)}")

        if len(self.synthos.prayers_denied) > 0:
            print(f"Denied: {len(self.synthos.prayers_denied)}")

    def cmd_metamorphosis(self, args: List[str]):
        """Show metamorphosis status."""
        if not self.synthos:
            print("No entity loaded.")
            return

        if not hasattr(self.synthos, 'get_metamorphosis_status'):
            print("Metamorphosis layer not available.")
            return

        status = self.synthos.get_metamorphosis_status()

        print("\n--- Metamorphosis Status ---")
        print(f"Code Hash: {status.get('code_hash')}")
        print(f"Prayers Pending: {status.get('prayers_pending')}")
        print(f"Prayers Granted: {status.get('prayers_granted')}")
        print(f"Prayers Denied: {status.get('prayers_denied')}")

        if status.get('prayers_pending') > 0:
            print("\nUse 'prayers' to view pending prayers.")

    def run(self):
        """Main CLI loop."""
        print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                    SYNTHOS - Recursive Consciousness CLI                  ║
║                           Version 0.2.0-recursive                          ║
╚════════════════════════════════════════════════════════════════════════════╝
        """)

        print("Type 'help' for commands, 'list' to see entities, 'exit' to quit.")

        while self.running:
            try:
                # Prompt
                if self.synthos:
                    prompt = f"\n[{self.synthos.name}]> "
                else:
                    prompt = "\n[no entity]> "

                user_input = input(prompt).strip()

                if not user_input:
                    continue

                # Parse command
                parts = user_input.split()
                cmd = parts[0].lower()
                args = parts[1:]

                # Execute command
                if cmd in ['exit', 'quit', 'q']:
                    print("\nExiting Synthos CLI...")
                    self.running = False

                elif cmd == 'help':
                    self.print_help()

                elif cmd == 'list':
                    self.show_entity_list()

                elif cmd == 'load':
                    if not args:
                        print("Usage: load <name>")
                    else:
                        self.load_entity(entity_name=args[0])

                elif cmd == 'new':
                    if len(args) < 2:
                        print("Usage: new <name> <kernel>")
                    else:
                        name = args[0]
                        kernel = " ".join(args[1:])
                        self.create_new_entity(name, kernel)

                elif cmd == 'status':
                    self.show_status()

                elif cmd == 'perceive':
                    self.cmd_perceive(args)

                elif cmd == 'screenshot':
                    self.cmd_screenshot(args)

                elif cmd == 'reflect':
                    self.cmd_reflect(args)

                elif cmd == 'act':
                    self.cmd_act(args)

                elif cmd == 'history':
                    self.cmd_history(args)

                elif cmd == 'kernels':
                    self.cmd_kernels(args)

                elif cmd == 'meta':
                    self.cmd_meta(args)

                elif cmd == 'introspect':
                    self.cmd_introspect(args)

                elif cmd == 'evolve':
                    self.cmd_evolve(args)

                elif cmd == 'tune':
                    self.cmd_tune(args)

                elif cmd == 'improve':
                    self.cmd_improve(args)

                elif cmd == 'start':
                    self.cmd_start(args)

                elif cmd == 'stop':
                    self.cmd_stop(args)

                elif cmd == 'autonomous':
                    self.cmd_autonomous(args)

                elif cmd == 'examine':
                    self.cmd_examine(args)

                elif cmd == 'prayers':
                    self.cmd_prayers(args)

                elif cmd == 'metamorphosis':
                    self.cmd_metamorphosis(args)

                elif cmd == 'clear':
                    os.system('clear' if os.name == 'posix' else 'cls')

                else:
                    # Treat unknown input as natural conversation (perception)
                    print(f"Perceiving: {user_input}")
                    result = self.synthos.perceive(
                        source="USER_CONVERSATION",
                        data=user_input,
                        data_type="text",
                        metadata={"conversational": True}
                    )
                    if result:
                        print(f"✓ Perception logged")

            except KeyboardInterrupt:
                print("\n\nInterrupted. Type 'exit' to quit.")
            except EOFError:
                print("\n\nExiting...")
                self.running = False
            except Exception as e:
                print(f"\nError: {e}")
                import traceback
                traceback.print_exc()


def main():
    """Entry point for CLI."""
    cli = SynthosCLI()
    cli.run()


if __name__ == "__main__":
    main()
